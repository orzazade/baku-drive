#include "BakuMetroWays.h"
#include "BakuDrive.h"
#include "BakuDrivePawn.h"
#include "BakuMetro.h"
#include "BakuMetroApart.h"
#include "BakuMetroRide.h"
#include "BakuWalker.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/OverlapResult.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"

namespace
{
	constexpr double Cell = 25.0, Narrow = 5.0, Lift = 45.0;	// cm; he steps over what is lower than `Lift`
	FString NameOf(const UPrimitiveComponent* What)
	{
		const UStaticMeshComponent* Part = Cast<UStaticMeshComponent>(What);
		return Part && Part->GetStaticMesh() ? Part->GetStaticMesh()->GetName() : GetNameSafe(What);
	}
	FString List(const TMap<FString, int32>& Of)
	{
		TArray<FString> Out;
		for (const auto& One : Of) { if (Out.Num() < 8) { Out.Add(FString::Printf(TEXT("%s %d"), *One.Key, One.Value)); } }
		return FString::Join(Out, TEXT(", ")) + (Of.Num() > 8 ? FString::Printf(TEXT(" and %d more"), Of.Num() - 8) : FString());
	}
}

bool UBakuMetroWays::ShouldCreateSubsystem(UObject* Outer) const { return Super::ShouldCreateSubsystem(Outer) && FParse::Param(FCommandLine::Get(), TEXT("BakuMetroWays")); }
void UBakuMetroWays::Check(bool bFine, const FString& What) { Notes.Add((bFine ? TEXT("ok     ") : TEXT("WRONG  ")) + What); Bad += !bFine; UE_LOG(LogBakuDrive, Display, TEXT("METRO WAYS %s"), *Notes.Last()); }
FVector UBakuMetroWays::Feet() const { return He->GetActorLocation() - FVector(0.0, 0.0, He->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()); }

void UBakuMetroWays::Flood(int32 Station, const FVector& From)
{
	const FVector Start = UBakuMetro::Of(this)->Data()->Stations[Station].Frame.InverseTransformPosition(From);
	// Every gate has to lead to the platform by itself: a hall one only reaches from below would not be noticed else. The first one goes everywhere, the others as far as the platform.
	const bool bFirst = Seen.IsEmpty();
	const TSet<FIntVector> Before = MoveTemp(Seen);
	const int32 PlatformBefore = Platform;
	Spread(Station, { Start }, Cell, bFirst);
	if (!Platform)
	{
		// Between two ticket posts he has a hand's breadth to spare, and wide steps can miss that.
		Spread(Station, { Start }, Narrow, false);
		if (!Platform)
		{
			TMap<FString, int32> Stops;
			for (const auto& One : Ends) { if (FVector::Dist(One.Key, Best) < 250.0) { Stops.FindOrAdd(One.Value)++; } }
			Check(false, FString::Printf(TEXT("%s: from gate %d he does not reach the platform, only as near as %s in the measure of the station; there stop him: %s"), *UBakuMetro::Of(this)->Data()->Stations[Station].Name, Gate, *(Best / 100.0).ToCompactString(), *List(Stops)));
			Spread(Station, { Start }, Cell, bFirst);
		}
		else
		{
			Notes.Add(FString::Printf(TEXT("       %s: from gate %d there is a narrow place on the way, he fits through"), *UBakuMetro::Of(this)->Data()->Stations[Station].Name, Gate));
			Spread(Station, { Start, FVector(Reached) }, Cell, bFirst);
		}
	}
	Seen.Append(Before);
	Platform = FMath::Max(Platform, PlatformBefore);
}

/** Everywhere he gets from these places, in steps of this size; not `bAll`: only until he is on the platform. */
void UBakuMetroWays::Spread(int32 Station, const TArray<FVector>& From, double Pace, bool bAll)
{
	const UWorld* World = GetWorld();
	const auto& S = UBakuMetro::Of(this)->Data()->Stations[Station];
	const UCapsuleComponent* Capsule = He->GetCapsuleComponent();
	const double High = Capsule->GetScaledCapsuleHalfHeight();
	const FCollisionShape Shape = FCollisionShape::MakeCapsule(Capsule->GetScaledCapsuleRadius() - 1.0f, High - 1.0);
	const FCollisionQueryParams Not(SCENE_QUERY_STAT(BakuMetroWays), false, He.Get());
	// As he is at this moment, so a mistake in what he touches is seen here.
	const FCollisionResponseParams As(Capsule->GetCollisionResponseToChannels());
	const auto Key = [Pace](const FVector& In) { return FIntVector(FMath::RoundToInt32(In.X / Pace), FMath::RoundToInt32(In.Y / Pace), FMath::RoundToInt32(In.Z / 100.0)); };
	const auto City = [](const FHitResult& Hit) { return Hit.GetComponent() && !UBakuMetroApart::IsOurs(Hit.GetComponent()->GetOwner()); };
	const auto Meets = [&](const FHitResult& Hit) { if (City(Hit)) { const FString Name = NameOf(Hit.GetComponent()); InWay.FindOrAdd(Name)++; if (!WayAt.Contains(Name)) { WayAt.Add(Name, Hit.ImpactPoint / 100.0); } } };
	TArray<FVector> Open = From;
	Seen.Reset();
	Platform = 0;
	Ends.Reset();
	Nearest = 1.0e12;
	for (const FVector& One : From) { Seen.Add(Key(One)); }
	const FVector Raised(0.0, 0.0, High + Lift);
	for (int32 i = 0; i < Open.Num() && Seen.Num() < 400000 && (bAll || !Platform); i++)
	{
		const FVector Here = Open[i];
		if (const double Left = FVector::Dist(Here, FVector(S.Length / 2.0, 0.0, 0.0)); Left < Nearest) { Nearest = Left; Best = Here; }
		if (FMath::Abs(Here.Z) < 30.0 && Here.X > 0.0 && Here.X < S.Length) { Platform++; Reached = Here; }
		if (i % 7 == 0)
		{
			// What of the city stands here; it is no fault as long as he does not meet it.
			TArray<FOverlapResult> Stand;
			World->OverlapMultiByObjectType(Stand, S.Frame.TransformPosition(Here) + Raised, FQuat::Identity, FCollisionObjectQueryParams(FCollisionObjectQueryParams::AllObjects), Shape, Not);
			for (const auto& One : Stand) { if (One.GetComponent() && !UBakuMetroApart::IsOurs(One.GetActor())) { Crosses.FindOrAdd(NameOf(One.GetComponent()))++; } }
		}
		if (i % 101 == 0)
		{
			// The camera behind him, all around, with the channel it has below.
			for (int32 k = 0; k < 8; k++)
			{
				const FVector Head = S.Frame.TransformPosition(Here) + FVector(0.0, 0.0, 152.0);
				FHitResult Hit;
				Eyes++;
				if (World->SweepSingleByChannel(Hit, Head, Head + FRotator(12.0, 45.0 * k, 0.0).Vector() * 330.0, FQuat::Identity, UBakuMetroApart::Looks(), FCollisionShape::MakeSphere(14.0f), Not) && City(Hit)) { InSight.FindOrAdd(NameOf(Hit.GetComponent()))++; }
			}
		}
		for (const FVector2D Way : { FVector2D(Pace, 0.0), FVector2D(-Pace, 0.0), FVector2D(0.0, Pace), FVector2D(0.0, -Pace) })
		{
			const FVector There = Here + FVector(Way, 0.0);
			bool bKnown = false;
			for (const double Z : { -Lift, 0.0, Lift }) { bKnown |= Seen.Contains(Key(There + FVector(0.0, 0.0, Z))); }
			if (bKnown) { continue; }
			FHitResult Hit;
			const FVector A = S.Frame.TransformPosition(Here) + Raised, B = S.Frame.TransformPosition(There) + Raised;
			if (World->SweepSingleByChannel(Hit, A, B, FQuat::Identity, ECC_Pawn, Shape, Not, As)) { Meets(Hit); Ends.Add({ There, NameOf(Hit.GetComponent()) }); continue; }
			if (!World->SweepSingleByChannel(Hit, B, B - FVector(0.0, 0.0, 2.0 * Lift + 3.0), FQuat::Identity, ECC_Pawn, Shape, Not, As)) { Ends.Add({ There, TEXT("no floor") }); continue; }
			if (City(Hit)) { Meets(Hit); }
			if (Hit.bStartPenetrating || Hit.ImpactNormal.Z < 0.6) { Ends.Add({ There, (Hit.bStartPenetrating ? TEXT("inside of ") : TEXT("too steep on ")) + NameOf(Hit.GetComponent()) }); continue; }
			const FVector Floor = S.Frame.InverseTransformPosition(Hit.Location - FVector(0.0, 0.0, High - 1.0));
			Seen.Add(Key(Floor));
			Open.Add(Floor);
		}
	}
}

/** On the empty map: a piece of street at every gate, with a block just where he would stand. Every fifth gate that lies alone gets none, it has to stay shut. */
void UBakuMetroWays::Pave()
{
	FString File;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuMetroStreet="), File))
	{
		// The real ways under the street, as boxes: tools/metro_passages.py.
		TArray<FString> Lines;
		FFileHelper::LoadFileToStringArray(Lines, *File);
		TArray<FTransform> Boxes;
		for (const FString& Line : Lines)
		{
			TArray<FString> W;
			if (Line.ParseIntoArrayWS(W) != 8) { continue; }
			const auto N = [&W](int32 i) { return FCString::Atod(*W[i]); };
			Boxes.Add(FTransform(FRotator(N(4), -N(3), 0.0), FVector(N(0), -N(1), N(2)) * 100.0, FVector(N(5), N(6), N(7))));
		}
		UBakuMetroApart::Of(this)->Blocks(Boxes);
		UE_LOG(LogBakuDrive, Display, TEXT("Metro: %d boxes of the ways under the street"), Boxes.Num());
		return;
	}
	const auto& Gates_ = UBakuMetro::Of(this)->Data()->Gates;
	int32 Alone = 0;
	for (int32 i = 0; i < Gates_.Num(); i++)
	{
		const auto& G = Gates_[i];
		// Not the only one of its station, which would be cut off.
		int32 Sisters = 0;
		for (const auto& One : Gates_) { Sisters += One.Station == G.Station; }
		bool bAlone = !G.bShut && Sisters > 1;
		for (int32 k = 0; k < Gates_.Num(); k++) { bAlone &= k == i || FVector::Dist2D(Gates_[k].At, G.At) > 3000.0; }
		// And Koroğlu has none of its ways under the street, so its spare gates have to open.
		const bool bLost = UBakuMetro::Of(this)->Data()->Stations[G.Station].Name == TEXT("Koroğlu") && !G.bSpare;
		if (bLost || (bAlone && Alone++ % 5 == 4)) { NoStreet.Add(i); continue; }
		const FVector Aims = G.At - (G.bSide ? FRotator(0.0, G.Yaw, 0.0).Vector() * 130.0 : FVector::ZeroVector);
		UBakuMetroApart::Of(this)->Block(FTransform(FRotator::ZeroRotator, Aims - FVector(0.0, 0.0, 15.0), FVector(20.0, 20.0, 0.3)));
		UBakuMetroApart::Of(this)->Block(FTransform(FRotator(0.0, G.Yaw, 0.0), Aims + FVector(0.0, 0.0, 100.0), FVector(1.5, 1.5, 2.0)));
	}
}

void UBakuMetroWays::Tell(int32 Station)
{
	const auto& S = UBakuMetro::Of(this)->Data()->Stations[Station];
	Stations++;
	const double Square = Cell * Cell / 10000.0;
	Check(Platform * Square > 60.0, FString::Printf(TEXT("%s: his ways are %.0f square metres, %.0f of them on the platform"), *S.Name, Seen.Num() * Square, Platform * Square));
	if (InWay.Num()) { const FString First = InWay.CreateConstIterator().Key(); Check(false, FString::Printf(TEXT("%s: things of the city are in his way: %s; the first at %s"), *S.Name, *List(InWay), *WayAt[First].ToCompactString())); }
	if (InSight.Num()) { Check(false, FString::Printf(TEXT("%s: the camera bumps into the city: %s"), *S.Name, *List(InSight))); }
	Crossed += Crosses.Num() > 0;
	if (Crosses.Num()) { Notes.Add(FString::Printf(TEXT("       %s: in the same place stand, not met: %s"), *S.Name, *List(Crosses))); }
	Seen.Reset(); Platform = 0; InWay.Reset(); InSight.Reset(); Crosses.Reset(); WayAt.Reset();
}

void UBakuMetroWays::Finish()
{
	bDone = true;
	// Else nothing was in the way, and all the rest says nothing.
	if (FParse::Param(FCommandLine::Get(), TEXT("BakuMetroWalls"))) { Check(Crossed == Stations, FString::Printf(TEXT("walls stand in %d of %d stations"), Crossed, Stations)); }
	else if (bCity) { Check(Crossed > 0, FString::Printf(TEXT("something of the city stands in %d of %d stations"), Crossed, Stations)); }
	Check(Stations > 0 && Gates > 0, FString::Printf(TEXT("%d stations and %d gates tried, %d looks of the camera, %d of Epic's camera parts look below with our channel"), Stations, Gates, Eyes, Cameras));
	if (bStreet) { Notes.Add(FString::Printf(TEXT("       %d of the gates are spare ones in the street, where the way under it is missing"), Spares)); }
	if (bStreet && !bCity && NoStreet.Num())
	{
		int32 Right = 0, Tried = 0;
		FString One;
		const bool bOne = FParse::Value(FCommandLine::Get(), TEXT("BakuMetroFrom="), One, false);
		for (const int32 Which : Shut) { Right += NoStreet.Contains(Which); }
		for (const int32 Which : NoStreet) { const auto& S = UBakuMetro::Of(this)->Data()->Stations[UBakuMetro::Of(this)->Data()->Gates[Which].Station]; Tried += S.bBuilt && (!S.bOpen || FBakuMetroData::OpenAir()) && (!bOne || (TEXT(",") + One + TEXT(",")).Contains(TEXT(",") + S.Name + TEXT(","))); }
		Check(Right == Tried && Shut.Num() == Tried, FString::Printf(TEXT("%d gates have no street, %d of them stay shut, %d are shut in all"), Tried, Right, Shut.Num()));
	}
	Notes.Add(Bad ? FString::Printf(TEXT("METRO WAYS FAILED: %d wrong"), Bad) : FString(TEXT("METRO WAYS OK")));
	FString File;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuReport="), File)) { FFileHelper::SaveStringArrayToFile(Notes, *File, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM); }
	FPlatformMisc::RequestExit(false);
}

void UBakuMetroWays::Tick(float Delta)
{
	Super::Tick(Delta);
	if (bDone) { return; }
	UBakuMetro* Metro = UBakuMetro::Of(this);
	UBakuMetroRide* Ride = GetWorld()->GetSubsystem<UBakuMetroRide>();
	Clock += Delta;
	Whole += Delta;
	if (!Metro || !Metro->Data()) { if (Whole > 60.0f) { Check(false, TEXT("the metro is not in this game")); Finish(); } return; }
	const FBakuMetroData& All = *Metro->Data();
	APlayerController* Hand = GetWorld()->GetFirstPlayerController();
	if (!Hand || !Ride || Whole < 8.0f) { return; }
	if (Step != Begins && !He.IsValid()) { Check(false, TEXT("he is gone")); Finish(); return; }
	FString One;
	FParse::Value(FCommandLine::Get(), TEXT("BakuMetroFrom="), One, false);
	const auto Wanted = [&](const FBakuMetroData::FGate& G) { const auto& S = All.Stations[G.Station]; return S.bBuilt && (!S.bOpen || FBakuMetroData::OpenAir()) && !G.bShut && (!G.bSpare || bStreet) && (One.IsEmpty() || (TEXT(",") + One + TEXT(",")).Contains(TEXT(",") + S.Name + TEXT(","))); };

	switch (Step)
	{
	case Begins:
	{
		const int32 First = All.Gates.IndexOfByPredicate(Wanted);
		if (First == INDEX_NONE) { Check(false, TEXT("no such station")); Finish(); return; }
		ABakuDrivePawn* Mine = Cast<ABakuDrivePawn>(Hand->GetPawn());
		bCity = Mine != nullptr;
		if (bCity) { He = Mine->PutOut(Hand, All.Gates[First].At + FVector(0.0, 0.0, 110.0), 0.0, 0.0); }
		else
		{
			FActorSpawnParameters How;
			How.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
			He = GetWorld()->SpawnActor<ABakuWalker>(ABakuWalker::Best(), All.Gates[First].At + FVector(0.0, 0.0, 300.0), FRotator::ZeroRotator, How);
			if (He.IsValid()) { Hand->Possess(He.Get()); }
		}
		if (!He.IsValid()) { Check(false, TEXT("nobody to walk")); Finish(); return; }
		if (FParse::Param(FCommandLine::Get(), TEXT("BakuMetroWalls"))) { for (int32 i = 0; i < All.Stations.Num(); i++) { if (All.Stations[i].bBuilt && (One.IsEmpty() || (TEXT(",") + One + TEXT(",")).Contains(TEXT(",") + All.Stations[i].Name + TEXT(",")))) { UBakuMetroApart::Of(this)->Walls(i); } } }
		bStreet = bCity;
		if (!bCity && (FParse::Param(FCommandLine::Get(), TEXT("BakuMetroStreet")) || FCString::Strifind(FCommandLine::Get(), TEXT("-BakuMetroStreet=")))) { bStreet = true; Pave(); }
		// Station by station.
		Step = GoesIn;
		Gate = -1;
		Clock = 0.0f;
		return;
	}
	case GoesIn:
	{
		if (Ride->IsBusy()) { return; }
		do { Gate++; } while (All.Gates.IsValidIndex(Gate) && !Wanted(All.Gates[Gate]));
		const bool bEnd = !All.Gates.IsValidIndex(Gate);
		if (Last >= 0 && Seen.Num() && (bEnd || All.Gates[Gate].Station != Last)) { Tell(Last); }
		if (bEnd) { Finish(); return; }
		Last = All.Gates[Gate].Station;
		// A spare one is not needed where the others are open.
		if (bStreet && All.Gates[Gate].bSpare && Ride->Street(Gate).Num() && !Ride->Opens(Gate)) { return; }
		if (bStreet && All.Gates[Gate].bSpare && Ride->Opens(Gate)) { Spares++; }
		if (bStreet && Ride->Street(Gate).IsEmpty())
		{
			Shut.Add(Gate);
			Notes.Add(FString::Printf(TEXT("shut   %s: %sgate %d at %s, %s"), *All.Stations[Last].Name, All.Gates[Gate].bSpare ? TEXT("spare ") : TEXT(""), Gate, *(All.Gates[Gate].At / 100.0).ToCompactString(), *Ride->Why.FindRef(Gate)));
			if (Ride->Shut(Last) && !Dead.Contains(Last)) { Dead.Add(Last); Check(false, FString::Printf(TEXT("%s: no gate leads into the street"), *All.Stations[Last].Name)); }
			return;
		}
		if (!Ride->Enter(He.Get(), Gate)) { Check(false, FString::Printf(TEXT("%s: gate %d does not open"), *All.Stations[Last].Name, Gate)); return; }
		Step = IsIn;
		Clock = 0.0f;
		return;
	}
	case IsIn:
	{
		if (Ride->IsBusy()) { Clock = 0.0f; return; }
		if (Clock < 0.5f) { return; }
		Gates++;
		const FVector Mine = Feet();
		if (!Metro->IsUnder() || !He->GetCharacterMovement()->IsMovingOnGround()) { Check(false, FString::Printf(TEXT("%s: behind gate %d he does not stand, at %s"), *All.Stations[Last].Name, Gate, *(Mine / 100.0).ToCompactString())); }
		else { Flood(Last, Mine); }
		Cameras = FMath::Max(Cameras, UBakuMetroApart::Of(this)->Cameras());
		if (!bStreet) { Step = GoesIn; return; }
		if (!Ride->Leave(He.Get(), Last, All.Gates[Gate].Door)) { Check(false, FString::Printf(TEXT("%s: no way out at gate %d"), *All.Stations[Last].Name, Gate)); Step = GoesIn; return; }
		Step = GoesOut;
		return;
	}
	case GoesOut:
	{
		if (Ride->IsBusy()) { Clock = 0.0f; return; }
		if (Clock < 1.0f) { return; }
		// In the street the city holds him again, and he is not inside of anything.
		const UCapsuleComponent* Capsule = He->GetCapsuleComponent();
		const FCollisionQueryParams Not(SCENE_QUERY_STAT(BakuMetroWays), false, He.Get());
		const bool bStands = !Metro->IsUnder() && He->GetCharacterMovement()->IsMovingOnGround() && Capsule->GetCollisionResponseToChannel(ECC_WorldStatic) == ECR_Block;
		TArray<FOverlapResult> Stand;
		GetWorld()->OverlapMultiByChannel(Stand, He->GetActorLocation() + FVector(0.0, 0.0, 4.0), FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(Capsule->GetScaledCapsuleRadius() - 3.0f, Capsule->GetScaledCapsuleHalfHeight() - 4.0f), Not);
		const FOverlapResult* In = Stand.FindByPredicate([](const FOverlapResult& One) { return One.bBlockingHit; });
		const bool bIn = In != nullptr;
		if (!bStands || bIn || Ride->WentBy != Gate || FVector::Dist2D(Feet(), All.Gates[Gate].At) > 900.0) { Check(false, FString::Printf(TEXT("%s: out of gate %d he %s, at %s"), *All.Stations[Last].Name, Gate, !bStands ? TEXT("does not stand in the street") : bIn ? *(TEXT("stands in ") + NameOf(In->GetComponent())) : TEXT("is at another gate"), *(Feet() / 100.0).ToCompactString())); }
		Step = GoesIn;
		return;
	}
	default: return;
	}
}
