#include "BakuMetroTester.h"
#include "BakuDrive.h"
#include "Algo/Reverse.h"
#include "BakuDrivePawn.h"
#include "BakuMetro.h"
#include "BakuMetroApart.h"
#include "BakuMetroCrowd.h"
#include "BakuMetroRide.h"
#include "BakuMetroTrain.h"
#include "BakuWalker.h"
#include "Components/CapsuleComponent.h"
#include "Engine/StaticMesh.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "TimerManager.h"
#include "UnrealClient.h"

bool UBakuMetroTester::ShouldCreateSubsystem(UObject* Outer) const { return Super::ShouldCreateSubsystem(Outer) && FParse::Param(FCommandLine::Get(), TEXT("BakuMetroTest")); }

void UBakuMetroTester::Check(bool bFine, const FString& What) { Notes.Add((bFine ? TEXT("ok     ") : TEXT("WRONG  ")) + What); Bad += !bFine; UE_LOG(LogTemp, Display, TEXT("METRO TEST %s"), *Notes.Last()); }
void UBakuMetroTester::Picture(const TCHAR* What)
{
	FString Folder;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuShots="), Folder)) { FScreenshotRequest::RequestScreenshot(Folder / FString::Printf(TEXT("%02d_%s.png"), Shot++, What), true, false); }
}
void UBakuMetroTester::Next(const TCHAR* What) { UE_LOG(LogTemp, Display, TEXT("METRO TEST part %d done after %.0f s: %s"), Part, Clock, What); Part++; Clock = 0.0f; Point = 0; Best = 1.0e12; Stuck = Aside = 0.0f; }
FVector UBakuMetroTester::Feet() const { return He->GetActorLocation() - FVector(0.0, 0.0, He->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()); }
FVector UBakuMetroTester::InHall(int32 Station, const FVector& Local) const { return UBakuMetro::Of(this)->Data()->Stations[Station].Frame.TransformPosition(Local); }
int32 UBakuMetroTester::Named(const FString& Name) const { return UBakuMetro::Of(this)->Data()->Stations.IndexOfByPredicate([&](const auto& S) { return S.Name == Name; }); }

void UBakuMetroTester::Stand()
{
	if (ABakuWalker* Walker = Cast<ABakuWalker>(He.Get())) { Walker->Walk(FVector::ZeroVector, false); }
}

bool UBakuMetroTester::Go(const FVector& Where, bool bFast, double Room)
{
	constexpr float Side_ = 1.5f;
	ABakuWalker* Walker = Cast<ABakuWalker>(He.Get());
	const FVector Left = Where - Feet();
	const double Far = Left.Size2D();
	if (Far < Room) { Best = 1.0e12; Stuck = Aside = 0.0f; return true; }
	const float Delta = GetWorld()->GetDeltaSeconds();
	Stuck += Delta;
	if (Far < Best - 15.0) { Best = Far; Stuck = 0.0f; }
	FVector Head = Left.GetSafeNormal2D();
	// Something stands in the way: a step back, for he may stand on a bench between its arms, then a second and a half to the side, as wide as three seats, then on.
	if (Stuck > 1.2f && Aside <= 0.0f)
	{
		FHitResult Hit;
		FCollisionQueryParams Not(SCENE_QUERY_STAT(BakuMetroRobot), false, He.Get());
		const FVector Chest = He->GetActorLocation();
		const bool bHit = GetWorld()->SweepSingleByChannel(Hit, Chest, Chest + Head * 80.0, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(29.0f, 80.0f), Not, UBakuMetroApart::Meets(this));
		// Nothing there: he ran past the place and turns round. A step to the side would take him off the platform.
		if (bHit)
		{
			Aside = Side_ + 0.8f;
			// By turns to the left and to the right, but never where the floor ends: on a platform that is the track.
			const auto Floor = [&](double Side)
			{
				FHitResult Under;
				const FVector Beside = Chest + (Head * 0.4 + FVector(-Head.Y, Head.X, 0.0) * Side).GetSafeNormal2D() * 170.0;
				return GetWorld()->SweepSingleByChannel(Under, Beside, Beside - FVector(0.0, 0.0, 130.0), FQuat::Identity, ECC_Pawn, FCollisionShape::MakeSphere(20.0f), Not, UBakuMetroApart::Meets(this));
			};
			Turn = (static_cast<int32>(Stuck / 3.0f) & 1) ? 1.0 : -1.0;
			if (!Floor(Turn) && Floor(-Turn)) { Turn = -Turn; }
		}
		const UStaticMeshComponent* What = Cast<UStaticMeshComponent>(Hit.GetComponent());
		if (bHit) { Notes.Add(FString::Printf(TEXT("       part %d, point %d: %s is in his way at %s, he goes %.0f cm/s"), Part, Point, What && What->GetStaticMesh() ? *What->GetStaticMesh()->GetName() : *GetNameSafe(Hit.GetComponent()), *(Feet() / 100.0).ToCompactString(), He->GetVelocity().Size())); }
	}
	if (Aside > 0.0f) { Aside -= Delta; Head = Aside > Side_ ? -Head : (Head * 0.4 + FVector(-Head.Y, Head.X, 0.0) * Turn).GetSafeNormal2D(); }
	if (Walker) { Walker->Walk(Head, bFast && Far > 700.0 && Aside <= 0.0f); }
	if (Stuck > 12.0f) { Check(false, FString::Printf(TEXT("he gets no nearer than %.1f m to %s, stands at %s"), Best / 100.0, *(Where / 100.0).ToCompactString(), *(Feet() / 100.0).ToCompactString())); Picture(TEXT("stuck")); Finish(); }
	return false;
}

/** Which side of the track the platform of a station in the open lies on. */
static double Across(const FBakuMetroData::FStation& S)
{
	const auto* Street = S.Doors.FindByPredicate([](const auto& One) { return One.Name.StartsWith(TEXT("street")); });
	return Street && Street->Where.GetLocation().Y < 0.0 ? -1.0 : 1.0;
}
/** The middle of the moving stairs that run up or down near this place; 0 where the stairs stand still. */
static double LaneOf(const FBakuMetroData::FStation& S, const FVector& Near, bool bUp)
{
	double Lane = 0.0, Least = 1500.0;
	for (const auto& F : S.Stairs)
	{
		if (bUp ? F.Runs <= 0 : F.Runs >= 0) { continue; }
		for (const FVector& At : F.Path) { if (const double Far = FMath::Abs(At.X - Near.X) + FMath::Abs(At.Z - Near.Z); Far < Least) { Least = Far; Lane = F.Path[0].Y; } }
	}
	return Lane;
}
/** Street door, turnstiles, head of the stairs, foot, platform. */
void UBakuMetroTester::Down(int32 Station, const FVector& At)
{
	const auto& S = UBakuMetro::Of(this)->Data()->Stations[Station];
	Way.Reset();
	// A station may have a hall at each end: he takes the stairs of the one he is in.
	const FString Head = TEXT("escalators top");
	FString Hall;
	double Least = 1.0e12;
	for (const auto& D : S.Doors)
	{
		const double Far = FVector::Dist2D(D.Where.GetLocation(), At);
		if (D.Name.StartsWith(Head) && Far < Least) { Least = Far; Hall = D.Name.Mid(Head.Len()); }
	}
	const auto Door = [&](const TCHAR* Name) { const auto* D = S.Doors.FindByPredicate([&](const auto& One) { return One.Name == Name + Hall; }); return D ? D->Where.GetLocation() : FVector::ZeroVector; };
	const FVector Top = Door(TEXT("escalators top")), Foot = Door(TEXT("escalators foot"));
	const double Lane = LaneOf(S, Top, false);
	const double Ahead = FMath::Sign(Foot.X - Top.X);
	Way.Add(FVector(Top.X - Ahead * 250.0, Lane, Top.Z));
	Way.Add(FVector(Top.X + Ahead * 200.0, Lane, Top.Z));
	Way.Add(FVector(Foot.X + Ahead * 150.0, Lane, Foot.Z));
	Way.Add(FVector(Door(TEXT("platform")).X + Ahead * 250.0, 0.0, 0.0));
}
void UBakuMetroTester::Up(int32 Station)
{
	const auto& S = UBakuMetro::Of(this)->Data()->Stations[Station];
	if (S.bOpen)
	{
		// Bakmil, the one in the open: over the platform, between two ticket posts, out at the front and down the outer stairs into the street. No street on the empty map: there he stays at the head of the stairs.
		Way = { FVector(6300.0, 460.0, 0.0), FVector(6300.0, 967.0, 0.0), FVector(5850.0, 967.0, 0.0), FVector(5500.0, 967.0, 0.0), FVector(5100.0, 1200.0, 0.0), FVector(5100.0, 1565.0, 0.0) };
		if (bCity) { Way.Append({ FVector(4400.0, 1565.0, -200.0), FVector(3740.0, 1565.0, -350.0), FVector(3740.0, 2000.0, -350.0), FVector(5100.0, 2800.0, -350.0) }); }
		for (FVector& At : Way) { At.Y *= Across(S); }
		return;
	}
	const auto* Street = S.Doors.FindByPredicate([](const auto& One) { return One.Name.StartsWith(TEXT("street")); });
	Down(Station, Street->Where.GetLocation());
	const double Lane = LaneOf(S, Way[1], true);
	for (int32 i = 0; i < 3; i++) { Way[i].Y = Lane; }
	Algo::Reverse(Way);
	Way.Add(Street->Where.TransformPosition(FVector(140.0, 0.0, 0.0)));
}

/** Every picture: does he fall, how fast is the game, does he slide in the car. */
void UBakuMetroTester::Watch(float Delta)
{
	Frames++;
	Sum += Delta;
	if (Whole > 12.0f && Delta > 0.03f && FApp::UseFixedTimeStep() == false) { UE_LOG(LogBakuDrive, Log, TEXT("Robot: %.0f ms, part %d, %.1f s"), Delta * 1000.0f, Part, Clock); }
	if (Whole > 12.0f && Delta > Worst) { Worst = Delta; WorstAt = FString::Printf(TEXT("part %d, %.1f s"), Part, Clock); }
	if (!He.IsValid() || !Train.IsValid() || Part != 5) { return; }
	const FVector In = Train->CarPlace(Car).InverseTransformPositionNoScale(Feet());
	// Not while he still takes his last steps.
	if (!InCar.IsZero() && Clock > 2.0f) { Slip = FMath::Max(Slip, FVector::Dist(In, InCar)); }
	InCar = In;
}

void UBakuMetroTester::Tick(float Delta)
{
	Super::Tick(Delta);
	if (bDone) { return; }
	UBakuMetro* Metro = UBakuMetro::Of(this);
	UBakuMetroRide* Ride = GetWorld()->GetSubsystem<UBakuMetroRide>();
	Whole += Delta;
	Clock += Delta;
	if (Whole > 900.0f) { Check(false, TEXT("not done after fifteen minutes")); Finish(); return; }
	if (!Metro || !Metro->Data()) { if (Whole > 60.0f) { Check(false, TEXT("the metro is not in this game")); Finish(); } return; }
	const FBakuMetroData& All = *Metro->Data();
	APlayerController* Hand = GetWorld()->GetFirstPlayerController();
	if (!Hand) { return; }
	Watch(Delta);
	if (Part > 1 && !He.IsValid()) { Check(false, TEXT("he is gone")); Finish(); return; }
	FString Spoil;
	FParse::Value(FCommandLine::Get(), TEXT("BakuMetroSpoil="), Spoil);

	switch (Part)
	{
	case 0:
	{
		// In the city he gets out of his car beside the gate, on an empty map he is made behind it.
		if (Clock < 8.0f) { return; }
		FString A = TEXT("Sahil"), B = TEXT("28 May");
		FParse::Value(FCommandLine::Get(), TEXT("BakuMetroFrom="), A);
		FParse::Value(FCommandLine::Get(), TEXT("BakuMetroTo="), B);
		From = Named(A);
		To = Named(B);
		if (From < 0 || To < 0) { Check(false, TEXT("no such station")); Finish(); return; }
		const int32 Gate = All.Gates.IndexOfByPredicate([&](const auto& G) { return G.Station == From && (Hand->GetPawn() == nullptr || !Hand->GetPawn()->IsA<ABakuDrivePawn>() || Ride->Opens(static_cast<int32>(&G - All.Gates.GetData()))); });
		if (Gate < 0) { Check(false, TEXT("no gate of this station leads into the street")); Finish(); return; }
		ABakuDrivePawn* Mine = Cast<ABakuDrivePawn>(Hand->GetPawn());
		bCity = Mine != nullptr;
		if (bCity)
		{
			const auto& G = All.Gates[Gate];
			const FVector At = G.At - (G.bSide ? FRotator(0.0, G.Yaw, 0.0).Vector() * 170.0 : FVector::ZeroVector);
			He = Mine->PutOut(Hand, At + FVector(0.0, 0.0, 110.0), G.Yaw, G.Yaw);
		}
		else
		{
			FActorSpawnParameters How;
			How.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
			He = GetWorld()->SpawnActor<ABakuWalker>(ABakuWalker::Best(), InHall(From, FVector(0.0, 0.0, 300.0)), FRotator::ZeroRotator, How);
			if (He.IsValid()) { Hand->Possess(He.Get()); }
		}
		Check(He.IsValid(), bCity ? TEXT("he stands in the street before the gate") : TEXT("no city: he begins behind the gate"));
		if (!He.IsValid()) { Finish(); return; }
		if (FParse::Param(FCommandLine::Get(), TEXT("BakuMetroWalls"))) { UBakuMetroApart::Of(this)->Walls(From); UBakuMetroApart::Of(this)->Walls(To); }
		// Through the gate as the player does it, with F; on the empty map the same gate from the other side of the world.
		Next(TEXT("he is there"));
		return;
	}
	case 1:
	{
		if (Point == 0)
		{
			if (Clock < (bCity ? 2.5f : 0.1f)) { return; }
			if (bCity) { Picture(TEXT("street_before")); }
			const bool bWent = bCity ? UBakuMetroRide::Use(Cast<ABakuWalker>(He.Get())) : Ride->Enter(He.Get(), All.Gates.IndexOfByPredicate([&](const auto& G) { return G.Station == From; }));
			Check(bWent, TEXT("F opens the gate"));
			if (!bWent) { Finish(); return; }
			Point = 1;
			if (ABakuWalker* Man = bCity ? Cast<ABakuWalker>(He.Get()) : nullptr)
			{
				// Somebody presses F a second time, and R, while it gets dark: neither may take him to his car.
				const FVector Was = Man->GetActorLocation();
				const bool bHeld = Man->GetIn();
				Man->Back();
				Check(bHeld && Hand->GetPawn() == Man && FVector::Dist(Was, Man->GetActorLocation()) < 1.0, TEXT("F and R on the way through the gate do nothing"));
			}
		}
		if (Ride->IsBusy()) { return; }
		if (Clock < 5.0f) { return; }
		Check(Metro->IsUnder() && He->GetCharacterMovement()->IsMovingOnGround(), FString::Printf(TEXT("he stands in the hall of %s"), *All.Stations[From].Name));
		Picture(TEXT("hall"));
		const FVector In = All.Stations[From].Frame.InverseTransformPosition(Feet());
		Down(From, In);
		if (All.Stations[From].Name == TEXT("Sahil") && In.Y * Way[0].Y < 0.0) { Round = FVector(Way[0].X + FMath::Sign(Way[1].X - Way[0].X) * 120.0, FMath::Sign(In.Y) * 150.0, Way[0].Z); }
		Next(TEXT("in the hall"));
		return;
	}
	case 2:
	{
		// In Sahil a railing runs from the ticket gates to the stairs, open only at its end: he goes round it, as everybody does.
		if (Point == 0 && !Round.IsZero()) { if (Go(InHall(From, Round), true, 70.0)) { Round = FVector::ZeroVector; Clock = 0.0f; } return; }
		if (!Way.IsValidIndex(Point)) { Stand(); Picture(TEXT("platform")); Next(TEXT("down on the platform")); return; }
		if (Go(InHall(From, Way[Point]), Point != 2, 70.0)) { if (Point == 1) { Picture(TEXT("stairs_top")); } if (Point == 2) { Picture(TEXT("stairs_foot")); } Point++; Clock = 0.0f; }
		return;
	}
	case 3:
	{
		// The next train that goes on to the other station, not one that is about to leave.
		if (Point == 0)
		{
			double Least = 1.0e9;
			int32 Service = -1, Number = -1, StopAt = -1;
			for (int32 s = 0; s < All.Services.Num(); s++) { for (int32 k = 0; k < All.Services[s].Trains; k++)
			{
				const auto& Of = All.Services[s];
				const double Time = Of.When(k, Metro->Clock()).Time;
				for (int32 i = 0; i + 1 < Of.Stops.Num(); i++)
				{
					if (Of.Stops[i].Station != From || Of.Stops[i + 1].Station != To) { continue; }
					const double Wait = Of.Stops[i].Arrive - Time;
					if (Wait > 25.0 && Wait < Least) { Least = Wait; Service = s; Number = k; StopAt = i; }
				}
			} }
			if (Service < 0) { if (Clock > 300.0f) { Check(false, TEXT("no train goes that way")); Finish(); } return; }
			// Where the second car will have its doors, and a gap between the pillars to get there.
			const auto& Of = All.Services[Service];
			const auto& Stop = Of.Stops[StopAt];
			Car = 2;
			const FTransform At = All.CarPlace(Of, Stop.Way, Of.Places[FMath::CeilToInt32((Stop.Arrive + 0.5) / Of.Tick)], Car);
			const double Side = -FBakuMetroData::Side(Stop.bLeft, Stop.Way, Car);
			const FVector Wait = At.TransformPosition(FVector(All.CarKind(Car).Leaves[0].Shut.GetLocation().X, Side * 230.0, 110.0));
			const auto& S = All.Stations[From];
			const FVector In = S.Frame.InverseTransformPosition(Wait);
			Way.Reset();
			for (double Try = 0.0; Try < 1500.0 && Way.IsEmpty(); Try += 40.0) { for (const double X : { In.X + Try, In.X - Try })
			{
				FHitResult Hit;
				FCollisionQueryParams Not(SCENE_QUERY_STAT(BakuMetroRobot), false, He.Get());
				if (!GetWorld()->SweepSingleByChannel(Hit, InHall(From, FVector(X, 0.0, 95.0)), InHall(From, FVector(X, In.Y, 95.0)), FQuat::Identity, ECC_Pawn, FCollisionShape::MakeSphere(42.0f), Not, UBakuMetroApart::Meets(this))) { Way = { FVector(X, 0.0, 0.0), FVector(X, In.Y, 0.0), FVector(In.X, In.Y, 0.0) }; break; }
			} }
			Check(Way.Num() == 3, FString::Printf(TEXT("a train to %s comes in %.0f s, and there is a way to its doors"), *All.Stations[To].Name, Least));
			if (Way.IsEmpty()) { Finish(); return; }
			Aside = 0.0f;
			Off = Service * 1000 + Number;
			Point = 1;
		}
		if (Point <= 3) { if (Go(InHall(From, Way[Point - 1]), true, 45.0)) { Point++; } return; }
		Stand();
		for (const auto& One : Metro->GetTrains()) { if (One && One->GetService() == static_cast<int32>(Off) / 1000 && One->GetNumber() == static_cast<int32>(Off) % 1000) { Train = One; } }
		if (Train.IsValid() && Shot < 6 && FVector::Dist(Train->GetActorLocation(), Feet()) < 9000.0) { Picture(TEXT("train_comes")); Shot = 6; }
		// At the end of a line the same train opens on the other side first, where it arrives: the doors have to be the ones he waits at.
		const bool bHere = Train.IsValid() && FVector::Dist2D(Train->CarPlace(Car).TransformPosition(FVector(All.CarKind(Car).Leaves[0].Shut.GetLocation().X, 0.0, 0.0)), InHall(From, Way[2])) < 500.0;
		if (!bHere || Train->Open() < 1.0) { if (Clock > 330.0f) { Check(false, TEXT("no train opened its doors for him")); Finish(); } return; }
		// It stands: how far from the mark? In every station the middle of the train belongs to the middle of the platform.
		const auto& S = All.Stations[From];
		const double Miss = FMath::Abs(S.Frame.InverseTransformPosition(Train->CarPlace(2).GetLocation()).X - S.Length / 2.0) / 100.0 + (Spoil == TEXT("stop") ? 0.5 : 0.0);
		Check(Miss < 0.2, FString::Printf(TEXT("the train stands %.3f m from its mark, five cars, doors open"), Miss));
		Picture(TEXT("doors_open"));
		Opened++;
		Next(TEXT("the train is there"));
		return;
	}
	case 4:
	{
		// In through the door, to the middle of the car.
		const FTransform At = Train->CarPlace(Car);
		const double X = All.CarKind(Car).Leaves[0].Shut.GetLocation().X;
		if (Go(At.TransformPosition(FVector(X, 0.0, 116.0)), false, 35.0) || Clock > 20.0f)
		{
			Stand();
			const bool bIn = Metro->TrainAt(Feet() + FVector(0.0, 0.0, 100.0)) == Train.Get();
			Check(bIn, FString::Printf(TEXT("he is in the car after %.1f s"), Clock));
			if (!bIn) { Picture(TEXT("not_in")); Finish(); return; }
			Slip = 0.0;
			InCar = FVector::ZeroVector;
			Rode = 0.0;
			Next(TEXT("in the car"));
		}
		return;
	}
	case 5:
	{
		const auto& Of = All.Services[Train->GetService()];
		const auto& Stop = Of.Stops[Of.Next(Train->Now().Time)];
		Fastest = FMath::Max(Fastest, Train->Now().Speed);
		Rode += Train->Now().Speed * Delta;
		if (Metro->TrainAt(Feet() + FVector(0.0, 0.0, 100.0)) != Train.Get()) { Check(false, FString::Printf(TEXT("he fell out of the train after %.0f m at %.0f km/h"), Rode, Train->Now().Speed * 3.6)); Picture(TEXT("fell_out")); Finish(); return; }
		if (Point == 0 && Rode > 60.0) { Picture(TEXT("rides")); Check(Ride->Sign().Contains(All.Stations[To].Name), FString::Printf(TEXT("the sign says: %s"), *Ride->Sign())); Point = 1; }
		if (Point == 1 && Rode > 500.0) { Picture(TEXT("rides_fast")); Point = 2; }
		if (All.Stations[To].bOpen && Point >= 2 && Point < 4 && FVector::Dist(Feet(), All.Stations[To].Middle()) < (Point == 2 ? 20000.0 : 4000.0)) { Picture(Point == 2 ? TEXT("rides_in_the_open") : TEXT("comes_in")); Point++; }
		if (Stop.Station != To || Train->Open() < 1.0) { if (Clock > 240.0f) { Check(false, TEXT("the train never opened at the other station")); Finish(); } return; }
		const auto& S = All.Stations[To];
		const double Miss = FMath::Abs(S.Frame.InverseTransformPosition(Train->CarPlace(2).GetLocation()).X - S.Length / 2.0) / 100.0;
		Check(Miss < 0.2, FString::Printf(TEXT("%.0f m to %s in %.0f s, up to %.0f km/h; it stands %.3f m from its mark"), Rode, *S.Name, Clock, Fastest * 3.6, Miss));
		Check(Slip < 0.5, FString::Printf(TEXT("standing in the car he moved at most %.2f cm against it from picture to picture"), Slip));
		Check(Ride->Sign() == S.Name, FString::Printf(TEXT("the sign says: %s"), *Ride->Sign()));
		Opened++;
		bRode = true;
		Next(TEXT("at the other station"));
		return;
	}
	case 6:
	{
		// Out, and through the nearest gap between the pillars into the middle of the hall.
		const auto& S = All.Stations[To];
		if (Point == 0)
		{
			const double Side = -Train->OpenSide(Car);
			const FVector Out = S.Frame.InverseTransformPosition(Train->CarPlace(Car).TransformPosition(FVector(All.CarKind(Car).Leaves[0].Shut.GetLocation().X, Side * 240.0, 110.0)));
			Up(To);
			if (S.bOpen) { Way.Insert(FVector(Out.X, 460.0 * Across(S), 0.0), 0); }
			for (double Try = 0.0; !S.bOpen && Try < 1500.0; Try += 40.0)
			{
				bool bFound = false;
				for (const double X : { Out.X + Try, Out.X - Try })
				{
					FHitResult Hit;
					FCollisionQueryParams Not(SCENE_QUERY_STAT(BakuMetroRobot), false, He.Get());
					if (!GetWorld()->SweepSingleByChannel(Hit, InHall(To, FVector(X, 0.0, 95.0)), InHall(To, FVector(X, Out.Y, 95.0)), FQuat::Identity, ECC_Pawn, FCollisionShape::MakeSphere(42.0f), Not, UBakuMetroApart::Meets(this))) { Way.Insert({ FVector(Out.X, Out.Y, 0.0), FVector(X, Out.Y, 0.0), FVector(X, 0.0, 0.0) }, 0); bFound = true; break; }
				}
				if (bFound) { break; }
			}
			Point = 1;
		}
		if (Way.IsValidIndex(Point - 1))
		{
			// How the platform looks once his eyes have got used to the daylight.
			if (S.bOpen && Point == 2 && Rest < 4.0f) { Stand(); if ((Rest += GetWorld()->GetDeltaSeconds()) >= 4.0f) { Picture(TEXT("platform_open")); } return; }
			if (Go(InHall(To, Way[Point - 1]), true, 60.0)) { if (Point == 1) { Check(!Metro->TrainAt(Feet() + FVector(0.0, 0.0, 100.0)), TEXT("he is out of the train")); Picture(TEXT("got_out")); } Point++; }
			return;
		}
		Stand();
		Picture(TEXT("hall_other"));
		Next(TEXT("up in the hall of the other station"));
		return;
	}
	case 7:
	{
		if (Point == 0)
		{
			const auto& S = All.Stations[To];
			const bool bWent = bCity && !S.bOpen ? UBakuMetroRide::Use(Cast<ABakuWalker>(He.Get())) : FVector::Dist2D(Feet(), InHall(To, Way.Last())) < 300.0;
			Check(bWent, FString::Printf(TEXT("he is at the door of %s"), *S.Name));
			if (!bWent) { Finish(); return; }
			Point = 1;
		}
		if (Ride->IsBusy() || Clock < 5.0f) { return; }
		if (Point == 2)
		{
			ABakuWalker* Man = Cast<ABakuWalker>(He.Get());
			const bool bBelow = Metro->IsUnder();
			if (Man) { Man->Back(); }
			Check(Man && bBelow && Ride->IsBusy(), TEXT("R in the hall takes him up"));
			Point = 3;
			Clock = 0.0f;
			return;
		}
		if (bCity)
		{
			double Least = 1.0e12;
			if (All.Stations[To].bOpen) { Least = FVector::Dist(InHall(To, Way.Last()), Feet()); }
			for (const auto& G : All.Gates) { if (G.Station == To) { Least = FMath::Min(Least, FVector::Dist(G.At, Feet())); } }
			Check(!Metro->IsUnder() && He->GetCharacterMovement()->IsMovingOnGround() && Least < 800.0, FString::Printf(TEXT("he stands in the street at %s, %.1f m from the gate"), *All.Stations[To].Name, Least / 100.0));
			if (Point == 1) { Picture(TEXT("street_after")); }
			// Once more below, and up again with R: into the street of this station, not to his car.
			if (Point == 1 && !All.Stations[To].bOpen && Ride->Enter(He.Get(), Ride->WentBy)) { Point = 2; Clock = 0.0f; return; }
			Next(TEXT("in the street"));
			Part = 9;
			return;
		}
		Next(TEXT("no city"));
		return;
	}
	case 8:
	{
		// On the track: he has to stand on the platform again, soon.
		const auto& S = All.Stations[To];
		if (Point == 0)
		{
			if (Clock < 0.5f) { return; }
			He->SetActorLocation(InHall(To, FVector(S.Length * 0.5, S.bOpen ? 300.0 * Across(S) : S.Half - 260.0, 96.0)), false, nullptr, ETeleportType::TeleportPhysics);
			Point = 1;
			FallsWanted = Ride->Falls;
		}
		if (Point == 1)
		{
			// Not onto the roof of a train: the track has to be free, and stay so for a while.
			bool bFree = true;
			for (const auto& Other : Metro->GetTrains()) { for (int32 k = 0; Other && k < ABakuMetroTrain::Cars; k++) { bFree &= FVector::Dist(Other->CarPlace(k).GetLocation(), InHall(To, FVector(S.Length * 0.5, S.Half, 0.0))) > 15000.0; } }
			if (!bFree && Clock > 1.5f) { Clock = 1.5f; if ((Stuck += GetWorld()->GetDeltaSeconds()) < 200.0f) { return; } }
		}
		if (Point == 1 && Clock > 1.5f) { He->SetActorLocation(InHall(To, FVector(S.Length * 0.5, S.Half, 60.0)), false, nullptr, ETeleportType::TeleportPhysics); Point = 2; }
		if (Point == 2 && Clock > 7.0f)
		{
			const FVector In = S.Frame.InverseTransformPosition(Feet());
			// One track in the open has its platform on one side only.
			const double Safe = S.bOpen ? In.Y * Across(S) - 145.0 : S.Half - 145.0 - FMath::Abs(In.Y);
			Check(Ride->Falls == FallsWanted + 1 && FMath::Abs(In.Z) < 20.0 && Safe > 0.0, FString::Printf(TEXT("from the track he is put back on the platform, %.2f m from its edge, %.2f m above it, %d time"), Safe / 100.0, In.Z / 100.0, Ride->Falls - FallsWanted));
			Next(TEXT("off the track"));
		}
		return;
	}
	default:
		Finish();
	}
}

void UBakuMetroTester::Finish()
{
	if (bDone) { return; }
	bDone = true;
	const UBakuMetroRide* Ride = GetWorld()->GetSubsystem<UBakuMetroRide>();
	const UBakuMetroCrowd* Crowd = GetWorld()->GetSubsystem<UBakuMetroCrowd>();
	for (const FString& One : Ride->Fell) { Notes.Add(TEXT("       put back: ") + One); }
	Check(Ride->Falls == (Part == 9 && !bCity ? 1 : 0), FString::Printf(TEXT("he fell %d times that nobody asked for"), Ride->Falls - (Part == 9 && !bCity ? 1 : 0)));
	Check(Opened == 2, FString::Printf(TEXT("doors opened for him at %d of 2 stations"), Opened));
	Check(Crowd && Crowd->MostSeen > 10 && Crowd->MostInDoors > 0 && Crowd->Caught == 0, FString::Printf(TEXT("up to %d passengers seen, up to %d in the doors at once, %d in a shut door"), Crowd ? Crowd->MostSeen : 0, Crowd ? Crowd->MostInDoors : 0, Crowd ? Crowd->Caught : 0));
	Notes.Add(FString::Printf(TEXT("       a picture took %.1f ms on average, the longest %.0f ms (%s)"), Sum / FMath::Max(Frames, 1.0) * 1000.0, Worst * 1000.0, *WorstAt));
	const bool bAll = Part == 9 && bRode;
	const FString Last = !bAll ? TEXT("METRO RIDE STOPPED") : Bad ? FString::Printf(TEXT("METRO RIDE WRONG: %d"), Bad) : bCity ? TEXT("METRO RIDE OK") : TEXT("METRO RIDE OK, without the city");
	Notes.Add(Last);
	UE_LOG(LogTemp, Display, TEXT("METRO TEST %s"), *Last);
	FString File;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuReport="), File)) { FFileHelper::SaveStringArrayToFile(Notes, *File, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM); }
	FTimerHandle Later;
	GetWorld()->GetTimerManager().SetTimer(Later, [] { FPlatformMisc::RequestExit(false); }, 2.0f, false);
}
