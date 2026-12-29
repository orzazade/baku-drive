#include "BakuMetroRide.h"
#include "BakuDrive.h"
#include "BakuDrivePawn.h"
#include "BakuHelp.h"
#include "BakuMetro.h"
#include "BakuMetroApart.h"
#include "BakuMetroTrain.h"
#include "BakuWalker.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"

namespace
{
	constexpr float Fade = 0.35f;
	constexpr double Reach = 260.0;		// cm to a gate
	constexpr double Before = 130.0;	// cm in front of a door, on either side of it
	constexpr double Around = 600.0;	// cm from there he may be put, when it is not free
	constexpr double Away = 600.0;		// cm he has to get away from such a place
	constexpr float Wide = 32.0f, Tall = 92.0f;	// a little more than his body
}

FVector UBakuMetroRide::FeetOf(const ACharacter* Who) { return Who->GetActorLocation() - FVector(0.0, 0.0, Who->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()); }

void UBakuMetroRide::Dark(const ACharacter* Who, bool bOn) const
{
	const APlayerController* Hand = Cast<APlayerController>(Who->GetController());
	if (Hand && Hand->PlayerCameraManager) { Hand->PlayerCameraManager->StartCameraFade(bOn ? 0.0f : 1.0f, bOn ? 1.0f : 0.0f, Fade, FLinearColor::Black, false, bOn); }
}

UBakuMetroRide::FNear UBakuMetroRide::Find(const FVector& Feet) const
{
	FNear Out;
	const UBakuMetro* Metro = UBakuMetro::Of(this);
	if (!Metro || !Metro->Data() || Step != None) { return Out; }
	const FBakuMetroData& All = *Metro->Data();
	double Best = Reach;
	if (!Metro->IsUnder())
	{
		for (int32 i = 0; i < All.Gates.Num(); i++)
		{
			const auto& Gate = All.Gates[i];
			// A row of doors is as good at its ends as in its middle.
			FVector To = Feet - Gate.At;
			if (Gate.Wide > 0.0) { const FVector Along = FRotator(0.0, Gate.Yaw + 90.0, 0.0).Vector(); To -= Along * FMath::Clamp(FVector::DotProduct(To, Along), -Gate.Wide, Gate.Wide); }
			const double Far = To.Size2D();
			if (Far < Best && FMath::Abs(Gate.At.Z - Feet.Z) < 250.0 && Opens(i)) { Best = Far; Out.Gate = i; Out.Station = Gate.Station; Out.Door = Gate.Door; }
		}
		return Out;
	}
	for (int32 k = 0; k < All.Stations.Num(); k++)
	{
		const auto& S = All.Stations[k];
		if (S.bOpen || FVector::DistSquared(S.Middle(), Feet) > FMath::Square(30000.0)) { continue; }
		for (int32 i = 0; i < S.Doors.Num(); i++)
		{
			if (!S.Doors[i].Name.StartsWith(TEXT("street"))) { continue; }
			const FVector At = S.Frame.TransformPosition(S.Doors[i].Where.GetLocation());
			const double Far = FVector::Dist2D(At, Feet);
			if (Far < Best && FMath::Abs(At.Z - Feet.Z) < 200.0) { Best = Far; Out = { INDEX_NONE, k, i, true }; }
		}
	}
	return Out;
}

bool UBakuMetroRide::Go(ACharacter* Who, const FVector& To, double Yaw, int32 Station, bool bUnder)
{
	if (Step != None || !Who) { return false; }
	Walker = Who;
	Home = FeetOf(Who);
	bReturns = false;
	Aim = To;
	AimYaw = Yaw;
	AimStation = Station;
	bAimUnder = bUnder;
	Step = Darkens;
	Clock = 0.0f;
	Dark(Who, true);
	return true;
}

bool UBakuMetroRide::Enter(ACharacter* Who, int32 Gate)
{
	const UBakuMetro* Metro = UBakuMetro::Of(this);
	if (!Metro || !Metro->Data() || !Metro->Data()->Gates.IsValidIndex(Gate)) { return false; }
	const auto& G = Metro->Data()->Gates[Gate];
	const auto& S = Metro->Data()->Stations[G.Station];
	const FTransform Door = S.Doors[G.Door].Where * S.Frame;
	if (!Go(Who, Door.TransformPosition(FVector(Before, 0.0, 0.0)), Door.Rotator().Yaw, G.Station, true)) { return false; }
	CameBy = Gate;
	return true;
}

bool UBakuMetroRide::Leave(ACharacter* Who, int32 Station, int32 Door)
{
	const UBakuMetro* Metro = UBakuMetro::Of(this);
	if (!Metro || !Metro->Data()) { return false; }
	const FBakuMetroData& All = *Metro->Data();
	// The gate he came in by, when it leads to this door; else the nearest that does, else the nearest of the station.
	const FVector At = All.Stations[Station].Frame.TransformPosition(All.Stations[Station].Doors[Door].Where.GetLocation());
	int32 Best = INDEX_NONE;
	double Least = 1.0e12;
	for (int32 i = 0; i < All.Gates.Num(); i++)
	{
		const auto& G = All.Gates[i];
		if (G.Station != Station) { continue; }
		const double Far = i == CameBy && G.Door == Door ? -1.0 : FVector::Dist2D(G.At, At) + (G.Door == Door ? 0.0 : 1.0e6);
		if (Far < Least && Opens(i)) { Least = Far; Best = i; }
	}
	if (Best == INDEX_NONE) { return false; }
	// Where nothing that moves stands just now, if there is such a place.
	const FCollisionQueryParams Not(SCENE_QUERY_STAT(BakuMetroStreet), false, Who);
	FCollisionResponseContainer Rule(ECR_Block);
	Rule.SetResponse(UBakuMetroApart::Piece, ECR_Ignore);
	const FVector* Spot = Street(Best).FindByPredicate([&](const FVector& One) { return !GetWorld()->OverlapBlockingTestByChannel(One + FVector(0.0, 0.0, Tall + 5.0), FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(Wide, Tall), Not, FCollisionResponseParams(Rule)); });
	WentBy = Best;
	return Go(Who, Spot ? *Spot : Street(Best)[0], All.Gates[Best].Yaw + 180.0, Station, false);
}

/** The nearest places around a gate where a body has a floor and room, and from where one gets away. The world is asked, once for each gate; none means the gate stays shut. */
const TArray<FVector>& UBakuMetroRide::Street(int32 Gate) const
{
	if (const TArray<FVector>* Known = Streets.Find(Gate)) { return *Known; }
	TArray<FVector>& Out = Streets.Add(Gate);
	const FBakuMetroData& All = *UBakuMetro::Of(this)->Data();
	const auto& G = All.Gates[Gate];
	const UWorld* World = GetWorld();
	const FCollisionQueryParams Not(SCENE_QUERY_STAT(BakuMetroStreet), false, GetWorld()->GetFirstPlayerController() ? GetWorld()->GetFirstPlayerController()->GetPawn() : nullptr);
	// Only what always stands there: no cars, nobody, and not the halls below.
	FCollisionResponseContainer Rule(ECR_Ignore);
	Rule.SetResponse(ECC_WorldStatic, ECR_Block);
	const FCollisionResponseParams City(Rule);
	const FCollisionShape Body = FCollisionShape::MakeCapsule(Wide, Tall);
	// What each place failed on, for whoever makes the map.
	int32 NoFloor = 0, NoRoom = 0, NoWay = 0;
	double Farthest = 0.0;
	TMap<FString, int32> Blocks;
	const auto Name = [](const FHitResult& Hit)
	{
		const UStaticMeshComponent* Part = Cast<UStaticMeshComponent>(Hit.GetComponent());
		return Part && Part->GetStaticMesh() ? Part->GetStaticMesh()->GetName() : GetNameSafe(Hit.GetComponent());
	};
	/** One pace as he walks: over what is lower than a step, then down on the floor there, a slope or stairs as well. */
	const auto Pace = [&](const FVector& From, const FVector& Way, FVector& Next)
	{
		constexpr double Lift = 45.0;
		const FVector Over(0.0, 0.0, Tall + Lift);
		FHitResult Hit;
		if (World->SweepSingleByChannel(Hit, From + Over, From + Way + Over, FQuat::Identity, ECC_Pawn, Body, Not, City)) { Blocks.FindOrAdd(Name(Hit))++; return false; }
		if (!World->SweepSingleByChannel(Hit, From + Way + Over, From + Way + Over - FVector(0.0, 0.0, 2.0 * Lift + 5.0), FQuat::Identity, ECC_Pawn, Body, Not, City) || Hit.bStartPenetrating || Hit.ImpactNormal.Z < 0.6) { return false; }
		Next = Hit.Location - FVector(0.0, 0.0, Tall);
		return true;
	};
	// A place between four walls is none. He goes wherever it leads, along a passage and up its stairs, and tries outwards first.
	const auto Leads = [&](const FVector& From)
	{
		constexpr double Step_ = 50.0;
		const auto Key = [&](const FVector& P) { return FIntPoint(FMath::RoundToInt32((P.X - From.X) / Step_), FMath::RoundToInt32((P.Y - From.Y) / Step_)); };
		TSet<FIntPoint> Seen = { FIntPoint::ZeroValue };
		TArray<FVector> Open = { From };
		while (Open.Num())
		{
			int32 Far = 0;
			for (int32 i = 1; i < Open.Num(); i++) { if (FVector::DistSquared2D(Open[i], From) > FVector::DistSquared2D(Open[Far], From)) { Far = i; } }
			const FVector Here = Open[Far];
			Farthest = FMath::Max(Farthest, FVector::Dist2D(Here, From));
			if (FVector::Dist2D(Here, From) > Away) { return true; }
			Open.RemoveAtSwap(Far);
			for (const FVector& Way : { FVector(Step_, 0.0, 0.0), FVector(-Step_, 0.0, 0.0), FVector(0.0, Step_, 0.0), FVector(0.0, -Step_, 0.0) })
			{
				FVector Next;
				if (!Seen.Contains(Key(Here + Way)) && Pace(Here, Way, Next)) { Seen.Add(Key(Here + Way)); Open.Add(Next); }
			}
		}
		return false;
	};
	const FVector Aims = G.At - (G.bSide ? FRotator(0.0, G.Yaw, 0.0).Vector() * Before : FVector::ZeroVector);
	for (double Round = 0.0; Round <= Around && Out.Num() < 6; Round += 50.0)
	{
		const int32 Parts = Round > 0.0 ? FMath::CeilToInt32(Round * UE_TWO_PI / 80.0) : 1;
		for (int32 k = 0; k < Parts && Out.Num() < 6; k++)
		{
			const FVector Near = Aims + FRotator(0.0, G.Yaw + 180.0 + 360.0 * k / Parts, 0.0).Vector() * Round;
			FHitResult Hit;
			if (!World->LineTraceSingleByChannel(Hit, Near + FVector(0.0, 0.0, 130.0), Near - FVector(0.0, 0.0, 170.0), ECC_Pawn, Not, City) || Hit.bStartPenetrating || Hit.ImpactNormal.Z < 0.75) { NoFloor++; continue; }
			// On a slope his round end stands a little higher.
			const FVector Feet = Hit.ImpactPoint + FVector(0.0, 0.0, 4.0 + Wide * (1.0 / Hit.ImpactNormal.Z - 1.0));
			FHitResult In;
			if (World->SweepSingleByChannel(In, Feet + FVector(0.0, 0.0, Tall + 1.0), Feet + FVector(0.0, 0.0, Tall), FQuat::Identity, ECC_Pawn, Body, Not, City)) { NoRoom++; Blocks.FindOrAdd(Name(In))++; continue; }
			if (!Leads(Feet)) { NoWay++; continue; }
			Out.Add(Hit.ImpactPoint);
		}
	}
	const FString What = FString::Printf(TEXT("gate %d of %s near %s"), Gate, *All.Stations[G.Station].Name, *(G.At / 100.0).ToCompactString());
	if (Out.IsEmpty())
	{
		Blocks.ValueSort([](int32 A, int32 B) { return A > B; });
		FString Names;
		int32 Told_ = 0;
		for (const auto& One : Blocks) { if (Told_++ < 5) { Names += FString::Printf(TEXT(" %s %d"), *One.Key, One.Value); } }
		Why.Add(Gate, FString::Printf(TEXT("%d places without a floor, %d without room for him, %d from where he gets no farther than %.1f m; in the way:%s"), NoFloor, NoRoom, NoWay, Farthest / 100.0, Names.IsEmpty() ? TEXT(" nothing") : *Names));
		UE_LOG(LogBakuDrive, Warning, TEXT("Metro: %s stays shut, no free place in the street: %s"), *What, *Why[Gate]);
	}
	else if (const double Far = FVector::Dist2D(Out[0], Aims); Far > 1.0) { UE_LOG(LogBakuDrive, Log, TEXT("Metro: out of %s he is put %.1f m beside it"), *What, Far / 100.0); }
	return Out;
}

bool UBakuMetroRide::Opens(int32 Gate) const
{
	const auto& Gates = UBakuMetro::Of(this)->Data()->Gates;
	const auto& G = Gates[Gate];
	if (G.bShut || Street(Gate).IsEmpty()) { return false; }
	// The spare ones only where no way under the street leads in.
	if (G.bSpare) { for (int32 i = 0; i < Gates.Num(); i++) { if (Gates[i].Station == G.Station && !Gates[i].bSpare && Opens(i)) { return false; } } }
	return true;
}

bool UBakuMetroRide::Shut(int32 Station) const
{
	const auto& Gates = UBakuMetro::Of(this)->Data()->Gates;
	for (int32 i = 0; i < Gates.Num(); i++) { if (Gates[i].Station == Station && Opens(i)) { return false; } }
	return true;
}

bool UBakuMetroRide::Use(ABakuWalker* Who)
{
	UBakuMetroRide* Ride = Who && Who->GetWorld() ? Who->GetWorld()->GetSubsystem<UBakuMetroRide>() : nullptr;
	if (!Ride) { return false; }
	const FNear Near = Ride->Find(FeetOf(Who));
	return Near.bOut ? Ride->Leave(Who, Near.Station, Near.Door) : Near.Gate != INDEX_NONE && Ride->Enter(Who, Near.Gate);
}

bool UBakuMetroRide::Busy(const ABakuWalker* Who)
{
	const UBakuMetroRide* Ride = Who && Who->GetWorld() ? Who->GetWorld()->GetSubsystem<UBakuMetroRide>() : nullptr;
	return Ride && Ride->IsBusy();
}

bool UBakuMetroRide::Rescue(ABakuWalker* Who)
{
	if (Busy(Who)) { return true; }
	const UBakuMetro* Metro = UBakuMetro::Of(Who);
	if (!Metro || !Metro->Data() || !Metro->IsUnder()) { return false; }
	UBakuMetroRide* Ride = Who->GetWorld()->GetSubsystem<UBakuMetroRide>();
	const auto Says_ = [Who](const TCHAR* What) { if (Who->Car.IsValid()) { Who->Car->GetHelp()->Tell(What); } };
	const FVector Chest = FeetOf(Who) + FVector(0.0, 0.0, 100.0);
	if (Metro->TrainAt(Chest)) { Says_(TEXT("Get out at the next station, then  R  takes you up to the street")); return true; }
	const auto& All = Metro->Data()->Stations;
	int32 Here = All.IsValidIndex(Ride->Ground) ? Ride->Ground : 0;
	if (!All.IsValidIndex(Ride->Ground)) { for (int32 i = 1; i < All.Num(); i++) { if (All[i].Far(Chest) < All[Here].Far(Chest)) { Here = i; } } }
	int32 Door = INDEX_NONE;
	double Least = 1.0e12;
	for (int32 i = 0; i < All[Here].Doors.Num(); i++)
	{
		const double Far = FVector::Dist(All[Here].Frame.TransformPosition(All[Here].Doors[i].Where.GetLocation()), Chest);
		if (All[Here].Doors[i].Name.StartsWith(TEXT("street")) && Far < Least) { Least = Far; Door = i; }
	}
	if (Door == INDEX_NONE || !Ride->Leave(Who, Here, Door)) { Says_(TEXT("This station is still shut: take the train to the next one")); }
	return true;
}

void UBakuMetroRide::Offer(const ABakuWalker* Who)
{
	const UBakuMetroRide* Ride = Who && Who->GetWorld() ? Who->GetWorld()->GetSubsystem<UBakuMetroRide>() : nullptr;
	if (!Ride || !Who->Car.IsValid()) { return; }
	const FNear Near = Ride->Find(FeetOf(Who));
	if (Near.Station == INDEX_NONE)
	{
		if (const FString Line = Hint(Who, false); !Line.IsEmpty()) { Who->Car->GetHelp()->Offer(Line); }
		return;
	}
	Who->Car->GetHelp()->Offer(Near.bOut ? FString(Ride->Shut(Near.Station) ? TEXT("This way out is still shut") : TEXT("F  out to the street")) : FString::Printf(TEXT("F  into the metro: %s"), *UBakuMetro::Of(Who)->Data()->Stations[Near.Station].Name));
}

FString UBakuMetroRide::Hint(const AActor* Who, bool bDrives)
{
	const UBakuMetro* Metro = UBakuMetro::Of(Who);
	if (!Metro || !Metro->Data() || Metro->IsUnder()) { return FString(); }
	const FBakuMetroData& All = *Metro->Data();
	const FVector At = Who->GetActorLocation();
	const FBakuMetroData::FWayIn* Best = nullptr;
	double Least = bDrives ? 2500.0 : 1500.0;	// from the car the stairs lie behind the pavement
	for (const auto& Way : All.WaysIn)
	{
		// Not in the passage below the stairs, nor on a bridge over them.
		const double Far = FVector::Dist2D(Way.At, At);
		if (Far < Least && FMath::Abs(Way.At.Z - At.Z) < 300.0) { Least = Far; Best = &Way; }
	}
	if (!Best) { return FString(); }
	const FString Name = All.Stations[Best->Station].Name + TEXT(" metrosu");
	if (bDrives) { return Name + TEXT("   stop and get out:  F"); }
	return Name + (Best->Kind == FBakuMetroData::FWayIn::Stairs ? TEXT("   down the stairs") : Best->Kind == FBakuMetroData::FWayIn::Doors ? TEXT("   through the glass doors") : TEXT("   up the steps"));
}

/** Through a gate: dark, there, light again as soon as there is a floor. */
void UBakuMetroRide::Pass(float Delta)
{
	ACharacter* Who = Walker.Get();
	UBakuMetro* Metro = UBakuMetro::Of(this);
	if (!Who || !Metro)
	{
		// He is gone on the way: whoever plays now gets the light back, and the street when he does not walk.
		Step = None;
		const APlayerController* Hand = GetWorld()->GetFirstPlayerController();
		if (Hand && Hand->PlayerCameraManager) { Hand->PlayerCameraManager->StartCameraFade(1.0f, 0.0f, Fade, FLinearColor::Black, false, false); }
		if (Metro && Metro->IsUnder() && !(Hand && Cast<ACharacter>(Hand->GetPawn()))) { Metro->Under(false); }
		return;
	}
	Clock += Delta;
	const float High = Who->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
	if (Step == Darkens && Clock > Fade)
	{
		Who->GetCharacterMovement()->StopMovementImmediately();
		Who->GetCharacterMovement()->DisableMovement();
		Metro->Under(bAimUnder);
		Who->SetActorLocation(Aim + FVector(0.0, 0.0, High + 4.0), false, nullptr, ETeleportType::TeleportPhysics);
		if (AController* Hand = Who->GetController()) { Hand->SetControlRotation(FRotator(-4.0, AimYaw, 0.0)); }
		Who->SetActorRotation(FRotator(0.0, AimYaw, 0.0));
		Step = Waits;
		Clock = 0.0f;
	}
	else if (Step == Waits)
	{
		// The hall comes from the disk. After ten seconds he goes back rather than into nothing.
		const ABakuMetroPlace* Hall = bAimUnder ? Metro->Station(AimStation) : nullptr;
		FHitResult Hit;
		FCollisionQueryParams Not(SCENE_QUERY_STAT(BakuMetroGate), false, Who);
		const bool bFloor = (!bAimUnder || (Hall && Hall->IsThere())) && Clock > 0.25f && GetWorld()->LineTraceSingleByChannel(Hit, Aim + FVector(0.0, 0.0, 150.0), Aim - FVector(0.0, 0.0, 400.0), ECC_WorldStatic, Not, UBakuMetroApart::Meets(this));
		if (!bFloor && Clock > 10.0f && !bReturns)
		{
			UE_LOG(LogTemp, Error, TEXT("Metro: no floor behind the gate at %s"), *Aim.ToString());
			bReturns = true;
			bAimUnder = !bAimUnder;
			Aim = Home;
			AimYaw += 180.0;
			Step = Darkens;
			Clock = Fade;
		}
		else if (bFloor || Clock > 10.0f)
		{
			if (bFloor) { Who->SetActorLocation(Hit.ImpactPoint + FVector(0.0, 0.0, High + 3.0), false, nullptr, ETeleportType::TeleportPhysics); }
			Who->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
			Safe = Who->GetActorLocation();
			SafeYaw = AimYaw;
			Dark(Who, false);
			Step = Lightens;
			Clock = 0.0f;
		}
	}
	else if (Step == Lightens && Clock > Fade) { Step = None; }
}

/** Moving stairs take along who stands on them. */
void UBakuMetroRide::Carry(ACharacter* Who, float Delta)
{
	const UBakuMetro* Metro = UBakuMetro::Of(this);
	const FVector Feet = FeetOf(Who);
	if (!Who->GetCharacterMovement()->IsMovingOnGround()) { return; }
	for (const auto& S : Metro->Data()->Stations)
	{
		if (S.Stairs.IsEmpty() || FVector::DistSquared(S.Middle(), Feet) > FMath::Square(25000.0)) { continue; }
		const FVector In = S.Frame.InverseTransformPosition(Feet);
		for (const auto& Flight : S.Stairs)
		{
			if (!Flight.Runs) { continue; }
			for (int32 i = 1; i < Flight.Path.Num(); i++)
			{
				const FVector A = Flight.Path[i - 1], B = Flight.Path[i];
				const double T = (In.X - A.X) / FMath::Max(FMath::Abs(B.X - A.X), 0.01) * FMath::Sign(B.X - A.X);
				if (T < 0.0 || T > 1.0 || FMath::Abs(In.Y - A.Y) > 55.0 || FMath::Abs(In.Z - FMath::Lerp(A.Z, B.Z, T)) > 45.0) { continue; }
				// Along the slope he stands on, so nothing is in the way but what really is.
				const FVector Way = S.Frame.TransformVectorNoScale((B - A).GetSafeNormal()) * Flight.Runs;
				FHitResult Hit;
				Who->AddActorWorldOffset(Way * Flight.Speed * Delta, true, &Hit);
				return;
			}
		}
	}
}

/** Nobody is caught in a door, nobody stays on the track. */
void UBakuMetroRide::Guard(ACharacter* Who, float Delta)
{
	UBakuMetro* Metro = UBakuMetro::Of(this);
	const FVector Feet = FeetOf(Who), Chest = Feet + FVector(0.0, 0.0, 100.0);
	for (const ABakuMetroTrain* Train : Metro->GetTrains())
	{
		if (!Train || FVector::DistSquared(Train->GetActorLocation(), Chest) > FMath::Square(6000.0)) { continue; }
		const auto& Service = Metro->Data()->Services[Train->GetService()];
		const auto& Stop = Service.Stops[Service.Next(Train->Now().Time)];
		const double Left = Stop.Shut + Stop.Move - Train->Now().Time;
		if (Train->Open() <= 0.0 || Left > Stop.Move + 0.4) { continue; }
		for (int32 k = 0; k < ABakuMetroTrain::Cars; k++)
		{
			const FTransform Car = Train->CarPlace(k);
			const FVector In = Car.InverseTransformPositionNoScale(Chest);
			const double Side = -Train->OpenSide(k), Out = In.Y * Side;
			if (FMath::Abs(In.X) > 1000.0 || Out < 88.0 || Out > 182.0) { continue; }
			// Whoever is more in than out goes in, else out: a push of a metre and a half a second, before the leaves meet.
			const double Way = Out < 140.0 ? -1.0 : 1.0;
			FHitResult Hit;
			Who->AddActorWorldOffset(Car.TransformVectorNoScale(FVector(0.0, Side * Way * 150.0 * Delta, 0.0)), true, &Hit);
			Freed++;
		}
	}
	// On the track: half a second to jump back, then he stands on the platform again.
	const bool bRides = Metro->TrainAt(Chest) != nullptr;
	const ABakuMetroPlace* Floor = Who->GetCharacterMovement()->IsMovingOnGround() ? Cast<ABakuMetroPlace>(Who->GetCharacterMovement()->CurrentFloor.HitResult.GetActor()) : nullptr;
	if (bRides) { Ground = CameBy = -1; }
	else if (Floor && Floor->Station >= 0) { Ground = Floor->Station; }
	const FBakuMetroData::FStation* Here = nullptr;
	for (const auto& S : Metro->Data()->Stations)
	{
		if (Ground >= 0 && &S != &Metro->Data()->Stations[Ground]) { continue; }
		const FVector In = S.Frame.InverseTransformPosition(Feet);
		if (In.X > -2500.0 && In.X < S.Length + 2500.0 && FMath::Abs(In.Y) < S.Half + 400.0 && FMath::Abs(In.Z) < 700.0) { Here = &S; break; }
	}
	const FVector In = Here ? Here->Frame.InverseTransformPosition(Feet) : FVector::ZeroVector;
	const bool bPlatform = Here && In.Z > -25.0 && !bRides && Who->GetCharacterMovement()->IsMovingOnGround();
	if (bPlatform && In.X > 0.0 && In.X < Here->Length && FMath::Abs(In.Z) < 25.0 && (Here->Half < 1.0 || FMath::Abs(In.Y) < Here->Half - 145.0 - 60.0)) { Safe = Who->GetActorLocation(); SafeYaw = Who->GetActorRotation().Yaw; }
	const bool bDeep = !bRides && ((Here && In.Z < -45.0 && FMath::Abs(FMath::Abs(In.Y) - Here->Half) < 200.0) || (!Here && Metro->IsUnder() && Who->GetCharacterMovement()->IsFalling() && Who->GetVelocity().Z < -900.0));
	Low = bDeep ? Low + Delta : 0.0f;
	if (Low > 0.5f && !Safe.IsZero())
	{
		Falls++;
		Fell.Add(FString::Printf(TEXT("%s, %s in its measure, %s, %.0f cm/s down, back to %s"), Here ? *Here->Name : TEXT("no station"), *(In / 100.0).ToCompactString(), *(Feet / 100.0).ToCompactString(), -Who->GetVelocity().Z, *(Safe / 100.0).ToCompactString()));
		UE_LOG(LogTemp, Log, TEXT("Metro: put back on the platform: %s"), *Fell.Last());
		Low = 0.0f;
		Go(Who, Safe - FVector(0.0, 0.0, Who->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()), SafeYaw, Here ? static_cast<int32>(Here - Metro->Data()->Stations.GetData()) : AimStation, Metro->IsUnder());
	}
}

/** The name of the station when it stands, the next one when it goes. */
FString UBakuMetroRide::Place() const
{
	const UBakuMetro* Metro = UBakuMetro::Of(this);
	if (!Metro || !Metro->Data() || !Metro->IsUnder()) { return FString(); }
	if (!Says.IsEmpty()) { return Says; }
	const auto& All = Metro->Data()->Stations;
	if (All.IsValidIndex(Ground)) { return All[Ground].Name; }
	int32 Best = 0;
	for (int32 i = 1; i < All.Num(); i++) { if (All[i].Far(Metro->Eye()) < All[Best].Far(Metro->Eye())) { Best = i; } }
	return All[Best].Name;
}

void UBakuMetroRide::Tell(ACharacter* Who)
{
	const UBakuMetro* Metro = UBakuMetro::Of(this);
	const ABakuMetroTrain* Train = Metro->TrainAt(FeetOf(Who) + FVector(0.0, 0.0, 100.0));
	if (!Train) { Told = -1; Says.Reset(); return; }
	const auto& Service = Metro->Data()->Services[Train->GetService()];
	const int32 Next = Service.Next(Train->Now().Time);
	const bool bStands = Train->Now().Time >= Service.Stops[Next].Arrive;
	if (Next == Told && bStands == bToldStands) { return; }
	Told = Next;
	bToldStands = bStands;
	const auto& S = Metro->Data()->Stations[Service.Stops[Next].Station];
	// Between the last stop and the first of the way back the train turns.
	const bool bTurns = !bStands && Service.Stops[Next].Station == Service.Stops[(Next + Service.Stops.Num() - 1) % Service.Stops.Num()].Station;
	Says = bStands ? S.Name : bTurns ? FString::Printf(TEXT("The train turns back. Next station: %s"), *S.Name) : FString::Printf(TEXT("Next station: %s"), *S.Name);
	const ABakuWalker* Mine = Cast<ABakuWalker>(Who);
	if (Mine && Mine->Car.IsValid()) { Mine->Car->GetHelp()->Tell(Says); }
}

void UBakuMetroRide::Tick(float Delta)
{
	Super::Tick(Delta);
	UBakuMetro* Metro = UBakuMetro::Of(this);
	if (!Metro || !Metro->Data()) { return; }
	if (Step != None) { Pass(Delta); return; }
	const APlayerController* Hand = GetWorld()->GetFirstPlayerController();
	ACharacter* Who = Hand ? Cast<ACharacter>(Hand->GetPawn()) : nullptr;
	if (!Who) { return; }
	const FVector Chest = FeetOf(Who) + FVector(0.0, 0.0, 100.0);
	const ABakuMetroTrain* Train = Metro->TrainAt(Chest);
	bool bOpen = false;
	for (const auto& S : Metro->Data()->Stations) { bOpen |= S.bOpen && S.Far(Chest) < 9000.0; }
	// Who gets into a train in the open goes below with it, and who gets out there is in the street again.
	if (Train && !Metro->IsUnder()) { Metro->Under(true); }
	else if (!Train && bOpen && Metro->IsUnder()) { Metro->Under(false); }
	if (Metro->IsUnder()) { Carry(Who, Delta); }
	if (Metro->IsUnder() || bOpen) { Guard(Who, Delta); }
	Tell(Who);
}
