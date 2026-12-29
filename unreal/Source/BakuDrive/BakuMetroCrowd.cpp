#include "BakuMetroCrowd.h"
#include "BakuDrivePawn.h"
#include "BakuMetro.h"
#include "BakuWalker.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

namespace
{
	constexpr double Near = 7000.0;			// cm: so far one sees them
	constexpr double Pace = 125.0;			// cm/s
	constexpr double Early = 80.0;			// seconds before the train the first ones stand there
	constexpr int32 Full = 42;				// of a hundred places, how many are taken
	uint32 Mix(uint32 A, uint32 B, uint32 C = 0, uint32 D = 0) { return HashCombineFast(HashCombineFast(GetTypeHash(A * 2654435761u + 17u), GetTypeHash(B * 40503u + 5u)), HashCombineFast(GetTypeHash(C * 69069u + 3u), GetTypeHash(D * 7919u + 11u))); }
	double Part(uint32 Of, int32 Shift) { return ((Of >> Shift) & 255u) / 255.0; }
	/** Who is on place `Spot` between stop `Leg` and the next, 0 for nobody. He keeps it for two to five stops. */
	uint32 Rider(uint32 Train, int32 Spot, int32 Leg) { const uint32 Own = Mix(Train, Spot); const uint32 Who = Mix(Train, Spot, (Leg + Own % 60) / (2 + (Own >> 8) % 4), 1); return static_cast<int32>(Who % 100) < Full ? Who | 1u : 0u; }
}

bool UBakuMetroCrowd::Along(const FTrip& Trip, double Time, FVector& At, double& Yaw, double& Gone)
{
	Gone = FMath::Max(Time - Trip.Starts, 0.0) * Trip.Pace;
	double Left = Gone;
	for (int32 i = 1; i < Trip.Way.Num(); i++)
	{
		const FVector Leg = Trip.Way[i] - Trip.Way[i - 1];
		const double Long = Leg.Size();
		Yaw = Leg.Rotation().Yaw;
		if (Left < Long) { At = Trip.Way[i - 1] + Leg * (Left / Long); return true; }
		Left -= Long;
	}
	At = Trip.Way.Last();
	return false;
}

void UBakuMetroCrowd::Show(uint32 Who, const FVector& At, double Yaw, bool bWalks, double Gone)
{
	const auto& Figures = People->All();
	const int32 Which = (Who >> 4) % Figures.Num();
	const UBakuPeople::FFigure& Figure = Figures[Which];
	UBakuPeople::FGait Gait;
	const int32 Rests[] = { UBakuPeople::Stands, UBakuPeople::Waits, UBakuPeople::Stands, UBakuPeople::Chats, UBakuPeople::Waits };
	Gait.Now = Gait.Was = bWalks ? UBakuPeople::WalksOn : Rests[(Who >> 12) % 5];
	const float Made = Figure.Clips[UBakuPeople::WalksOn].Speed;
	Gait.At = bWalks ? Gone / FMath::Max(Made, 60.0f) : FMath::Fmod(UBakuMetro::Of(this)->Clock(), 3600.0) + Who % 97;
	FShown One;
	// The shapes look along +y.
	One.At = FTransform(FRotator(0.0, Yaw - 90.0, 0.0), At);
	Gait.Write(Figure, Part(Who, 20), One.Numbers);
	if (Room > 0.0f && FVector::Dist2D(At, UBakuMetro::Of(this)->Eye()) < Room && FMath::Abs(UBakuMetro::Of(this)->Eye().Z - At.Z) < 350.0) { return; }
	Seen++;
	// Who stands at the camera, or between it and him, would fill the picture with his back: he is not drawn.
	if (Him.IsSet())
	{
		const FVector2D Eye(UBakuMetro::Of(this)->Eye()), His(Him.GetValue()), Mine(At);
		if (FMath::Abs(UBakuMetro::Of(this)->Eye().Z - At.Z) < 350.0 && (FVector2D::Distance(Mine, Eye) < 110.0 || (FVector2D::Distance(Mine, His) > 45.0 && FVector2D::Distance(FMath::ClosestPointOnSegment2D(Mine, Eye, His), Mine) < 42.0))) { Hidden++; return; }
	}
	Now[Which].Add(One);
}

void UBakuMetroCrowd::Train(int32 Which, int32 Number)
{
	const UBakuMetro* Metro = UBakuMetro::Of(this);
	const FBakuMetroData& All = *Metro->Data();
	const FVector Eye = Metro->Eye();
	const auto& Service = All.Services[Which];
	const auto When = Service.When(Number, Metro->Clock());
	const double Time = When.Time;
	const int32 Next = Service.Next(Time);
	const auto& Stop = Service.Stops[Next];
	const auto& Hall = All.Stations[Stop.Station];
	const uint32 Train = Mix(Which, Number, FMath::FloorToInt32((Metro->Clock() - Service.First - Number * Service.Every) / Service.Loop));
	// The doors of the stop: the lists say left or right, the car knows which wall that is.
	const bool bStands = Time >= Stop.Arrive;
	// The ones who wait for it are there a while before, so the places of the cars at the mark count, not where the train is now.
	const bool bSoon = !bStands && Stop.Arrive - Time < Early + 10.0;
	double Mark = When.Nose;
	if (bSoon) { Mark = Service.Places[FMath::Min(FMath::CeilToInt32((Stop.Arrive + 0.5) / Service.Tick), Service.Places.Num() - 1)]; }
	const double Open = bStands ? FMath::Clamp(FMath::Min((Time - Stop.Open) / Stop.Move, (Stop.Shut + Stop.Move - Time) / Stop.Move), 0.0, 1.0) : 0.0;
	int32 Spot = 0;
	// From the platform: who gets in comes from the stairs of the hall and waits near his door.
	FVector In = Hall.Frame.TransformPosition(FVector(0.0, 0.0, 0.0));
	for (const auto& D : Hall.Doors) { if (D.Name == TEXT("platform") || Hall.bOpen) { In = Hall.Frame.TransformPosition(D.Where.GetLocation() * FVector(1.0, 1.0, Hall.bOpen ? 0.0 : 1.0)); break; } }
	for (int32 k = 0; k < FBakuMetroData::Cars; k++)
	{
		const FBakuMetroData::FCar& Kind = All.CarKind(k);
		const FTransform Real = All.CarPlace(Service, When.Way, When.Nose, k), Car = bSoon ? All.CarPlace(Service, Stop.Way, Mark, k) : Real;
		if (FMath::Min(FVector::DistSquared(Car.GetLocation(), Eye), FVector::DistSquared(Real.GetLocation(), Eye)) > FMath::Square(Near)) { Spot += Kind.Stand.Num(); continue; }
		const double Side = -FBakuMetroData::Side(Stop.bLeft == (Stop.Way == When.Way), When.Way, k);
		for (const auto& Place : Kind.Stand)
		{
			const int32 Mine = Spot++;
			const uint32 Was = Rider(Train, Mine, Next), Will = Rider(Train, Mine, Next + 1);
			const FVector Seat = Real.TransformPosition(Place.At);
			const double Looks = (Real.GetRotation() * FRotator(0.0, Place.Yaw, 0.0).Quaternion()).Rotator().Yaw;
			// The nearest of the four doorways, on the side of the platform.
			double Door = 0.0, Least = 1.0e9;
			for (const auto& L : Kind.Leaves) { const double X = L.Shut.GetLocation().X; if (FMath::Abs(X - Place.At.X) < Least) { Least = FMath::Abs(X - Place.At.X); Door = X; } }
			const double Off = (Part(Was | Will, 16) - 0.5) * 50.0;
			const FVector Aisle = Car.TransformPosition(FVector(Door + Off, 0.0, Kind.Floor)), Sill = Car.TransformPosition(FVector(Door + Off, Side * 118.0, Kind.Floor)), Out = Car.TransformPosition(FVector(Door + Off, Side * 205.0, 110.0));
			if (Was == Will || !bStands)
			{
				if (Was) { Show(Was, Seat, Looks, false, 0.0); }
			}
			else if (Was)
			{
				// He gets out in the first seconds and goes to the stairs.
				FTrip Trip;
				Trip.Way = { Seat, Aisle, Sill, Out, FVector(In.X, In.Y, Out.Z) };
				Trip.Starts = Stop.Open + Stop.Move * 0.8 + Part(Was, 8) * 3.0;
				Trip.Pace = Pace * (0.95 + 0.25 * Part(Was, 18));
				FVector At;
				double Yaw = Looks, Gone = 0.0;
				if (Along(Trip, Time, At, Yaw, Gone)) { Show(Was, At, Gone > 0.0 ? Yaw : Looks, Gone > 0.0, Gone); if (FVector::DistSquared2D(At, Sill) < 3600.0) { InDoors++; Caught += Open < 0.3; } }
			}
			if (Will && Will != Was)
			{
				// Where he waits: one of the places of the station near his door, on his side of the platform, or beside the door when it has none.
				FVector Waits = Car.TransformPosition(FVector(Door + (Part(Will, 5) - 0.5) * 300.0, Side * (250.0 + 60.0 * Part(Will, 13)), 110.0));
				FTrip Trip;
				Trip.Way = { Waits, Out, Sill, Aisle, bSoon ? Car.TransformPosition(Place.At) : Seat };
				double Long = 0.0;
				for (int32 i = 1; i < Trip.Way.Num(); i++) { Long += FVector::Dist(Trip.Way[i], Trip.Way[i - 1]); }
				Trip.Pace = Pace;
				Trip.Starts = FMath::Min(Stop.Open + Stop.Move + 4.0 + Part(Will, 8) * 7.0, Stop.Shut - 2.0 - Long / Pace);
				FVector At = Waits;
				double Yaw = (Out - Waits).Rotation().Yaw, Gone = 0.0;
				const FVector Straight = Sill - Out;
				if (bSoon)
				{
					// First he comes from the stairs of the hall.
					FTrip Comes;
					Comes.Way = { FVector(In.X, In.Y, Waits.Z), Waits };
					Comes.Pace = Pace;
					Comes.Starts = Stop.Arrive - Early + Part(Will, 3) * (Early - 25.0) - FVector::Dist(Comes.Way[0], Waits) / Pace;
					if (Time < Comes.Starts) { continue; }
					const bool bWalks = Along(Comes, Time, At, Yaw, Gone);
					Show(Will, At, bWalks ? Yaw : Straight.Rotation().Yaw, bWalks, Gone);
				}
				else if (bStands)
				{
					const bool bGoes = Along(Trip, Time, At, Yaw, Gone);
					Show(Will, At, bGoes ? (Gone > 0.0 ? Yaw : Straight.Rotation().Yaw) : Looks, bGoes && Gone > 0.0, Gone);
					if (bGoes && FVector::DistSquared2D(At, Sill) < 3600.0) { InDoors++; Caught += Open < 0.3; }
				}
			}
		}
	}
}

void UBakuMetroCrowd::Tick(float Delta)
{
	Super::Tick(Delta);
	const UBakuMetro* Metro = UBakuMetro::Of(this);
	if (!Metro || !Metro->Data()) { return; }
	if (!People.IsValid())
	{
		const APlayerController* Hand = GetWorld()->GetFirstPlayerController();
		const ABakuWalker* Who = Hand ? Cast<ABakuWalker>(Hand->GetPawn()) : nullptr;
		const ABakuDrivePawn* Car = Hand ? Cast<ABakuDrivePawn>(Hand->GetPawn()) : nullptr;
		if (Car) { People = Car->GetPeople(); }
		else if (Who && Who->Car.IsValid()) { People = Who->Car->GetPeople(); }
		else if (Who && !Own) { Own = NewObject<UBakuPeople>(this); Own->Read(); People = Own; }
	}
	static const bool bNobody = FParse::Param(FCommandLine::Get(), TEXT("BakuMetroNobody"));	// for tests
	if (bNobody || !People.IsValid() || People->All().IsEmpty()) { return; }
	const auto& Figures = People->All();
	Now.SetNum(Figures.Num());
	for (auto& List : Now) { List.Reset(); }
	MostSeen = FMath::Max(MostSeen, Seen);
	MostInDoors = FMath::Max(MostInDoors, InDoors);
	Seen = InDoors = Hidden = 0;
	const APlayerController* Looks = GetWorld()->GetFirstPlayerController();
	Him = Looks && Looks->GetPawn() && Looks->GetViewTarget() == Looks->GetPawn() ? TOptional<FVector>(Looks->GetPawn()->GetActorLocation()) : TOptional<FVector>();
	const FBakuMetroData& All = *Metro->Data();
	if (Metro->IsUnder() || Metro->GetTrains().Num()) { for (int32 s = 0; s < All.Services.Num(); s++) { for (int32 k = 0; k < All.Services[s].Trains; k++) { Train(s, k); } } }
	// On the platforms: who waits for a train that has not come yet stands where he will get in. The places are the ones of the station's own list.
	for (int32 s = 0; s < All.Stations.Num(); s++)
	{
		const auto& S = All.Stations[s];
		if (!Metro->Station(s) || S.Far(Metro->Eye()) > Near) { continue; }
		for (int32 i = 0; i < S.Waiting.Num(); i++)
		{
			// Every few minutes somebody else, each place at its own time; now and then nobody.
			const uint32 Seed = Mix(s, i, 7);
			const double Round = 150.0 + Seed % 120, T = Metro->Clock() + Seed % 1000;
			const uint32 Who = Mix(s, i, FMath::FloorToInt32(T / Round), 9) | 1u;
			if (Who % 100 > 72) { continue; }
			Show(Who, S.Frame.TransformPosition(S.Waiting[i].At), (S.Frame.GetRotation() * FRotator(0.0, S.Waiting[i].Yaw, 0.0).Quaternion()).Rotator().Yaw, false, 0.0);
		}
	}
	if (!Holder) { Holder = GetWorld()->SpawnActor<ABakuMetroPlace>(); for (const auto& Figure : Figures) { UInstancedStaticMeshComponent* New = UBakuPeople::Draw(Holder, Figure, 0); New->SetupAttachment(Holder->GetRootComponent()); New->RegisterComponent(); Copies.Add(New); } }
	for (int32 f = 0; f < Copies.Num(); f++)
	{
		UInstancedStaticMeshComponent* Mine = Copies[f];
		TArray<FTransform> At;
		for (const FShown& One : Now[f]) { At.Add(One.At); }
		if (Mine->GetInstanceCount() != At.Num()) { Mine->ClearInstances(); if (At.Num()) { Mine->AddInstances(At, false, true); } }
		else if (At.Num()) { Mine->BatchUpdateInstancesTransforms(0, At, true, true, true); }
		for (int32 i = 0; i < Now[f].Num(); i++) { Mine->SetCustomData(i, MakeArrayView(Now[f][i].Numbers, 4), true); }
	}
}
