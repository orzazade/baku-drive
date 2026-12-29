// The metro in a film: trains that come, open and go at a second of the shot, a camera that rides with them, lamps that go out. How a shot is written: tools/film/README.md.
#include "BakuFilm.h"

#include "BakuDrive.h"
#include "BakuDrivePawn.h"
#include "BakuMetro.h"
#include "BakuMetroApart.h"
#include "BakuMetroCrowd.h"
#include "BakuMetroTrain.h"
#include "BakuPeople.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/World.h"

void UBakuFilm::ReadMetro(const FJsonObject& Shot)
{
	const TSharedPtr<FJsonObject>* Part = nullptr;
	if (!Shot.TryGetObjectField(TEXT("metro"), Part)) { return; }
	const FJsonObject& From = **Part;
	Metro.bOn = true;
	From.TryGetStringField(TEXT("from"), Metro.From); From.TryGetStringField(TEXT("to"), Metro.To); From.TryGetStringField(TEXT("does"), Metro.Does);
	From.TryGetBoolField(TEXT("under"), Metro.bUnder);
	double N = 0.0;
	if (From.TryGetNumberField(TEXT("at"), N)) { Metro.At = float(N); }
	if (From.TryGetNumberField(TEXT("wagon"), N)) { Metro.Wagon = FMath::Clamp(int32(N), 0, FBakuMetroData::Cars - 1); }
	if (From.TryGetNumberField(TEXT("crowd"), N)) { Metro.Crowd = FMath::Max(0, int32(N)); }
	if (From.TryGetNumberField(TEXT("room"), N)) { Metro.Room = float(N) * 100.0f; }
	const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
	if (From.TryGetArrayField(TEXT("dark"), List))
	{
		for (const TSharedPtr<FJsonValue>& One : *List) { const auto& Pair = One->AsArray(); if (Pair.Num() > 1) { Metro.Dark.Add(FVector2D(Pair[0]->AsNumber(), Pair[1]->AsNumber())); } }
	}
}

/** Which train that is, and what the clock of the metro has to show at the moment the shot names. */
bool UBakuFilm::FindTrain(const FBakuMetroData& All)
{
	Metro.Station = All.Stations.IndexOfByPredicate([&](const auto& S) { return S.Name == Metro.From; });
	if (Metro.Station == INDEX_NONE) { Finish(TEXT("metro: no station ") + Metro.From); return false; }
	const int32 To = All.Stations.IndexOfByPredicate([&](const auto& S) { return S.Name == Metro.To; });
	if (To == INDEX_NONE) { Finish(TEXT("metro: no station ") + Metro.To); return false; }
	// The line that is there after the fewest stops, without turning back.
	int32 Least = MAX_int32, Halt = INDEX_NONE;
	for (int32 s = 0; s < All.Services.Num(); s++)
	{
		const auto& Stops = All.Services[s].Stops;
		for (int32 i = 0; i < Stops.Num(); i++)
		{
			if (Stops[i].Station != Metro.Station) { continue; }
			for (int32 j = i + 1; j < Stops.Num() && Stops[j].Way == Stops[i].Way; j++) { if (Stops[j].Station == To) { if (j - i < Least) { Least = j - i; Metro.Service = s; Halt = i; } break; } }
		}
	}
	if (Halt == INDEX_NONE) { Finish(FString::Printf(TEXT("metro: no train goes from %s to %s without a change"), *Metro.From, *Metro.To)); return false; }
	const auto& Service = All.Services[Metro.Service];
	const auto& S = Service.Stops[Halt];
	const TMap<FString, double> Moments = { { TEXT("stops"), S.Arrive }, { TEXT("opens"), S.Open }, { TEXT("shuts"), S.Shut }, { TEXT("leaves"), S.Leave } };
	const double* When = Moments.Find(Metro.Does);
	if (!When) { Finish(TEXT("metro: `does` is stops, opens, shuts or leaves, not ") + Metro.Does); return false; }
	// Another round of the same train has other people in it.
	Metro.Event = Service.First + *When + Service.Loop * (1 + Metro.Crowd);
	const FTransform& Hall = All.Stations[Metro.Station].Frame;
	const FVector Here = Hall.GetLocation() / 100.0, Ahead = Hall.GetUnitAxis(EAxis::X);
	UE_LOG(LogBakuDrive, Display, TEXT("BakuFilm: %s of %s to %s: stops at %.2f, opens %.2f, shuts %.2f, leaves %.2f of the shot; platform of %.1f m begins at %.2f %.2f %.2f, runs to %.3f %.3f, half as wide %.1f; %s wall"), *Service.Name, *Metro.From, *Metro.To,
		Metro.At + S.Arrive - *When, Metro.At + S.Open - *When, Metro.At + S.Shut - *When, Metro.At + S.Leave - *When, All.Stations[Metro.Station].Length / 100.0, Here.X, -Here.Y, Here.Z, Ahead.X, -Ahead.Y, All.Stations[Metro.Station].Half / 100.0,
		S.bLeft ? TEXT("left") : TEXT("right"));
	return true;
}

/** Seconds of the city between two moments of the film: they differ where it runs slower or faster. */
double UBakuFilm::Lasts(float From, float To) const
{
	if (Speeds.IsEmpty()) { return (To - From) * Fast; }
	const double Bit = (To >= From ? 1.0 : -1.0) / (Rate * Steps);
	const int32 Count = FMath::RoundToInt32(FMath::Abs(To - From) * Rate * Steps);
	double Sum = 0.0;
	for (int32 i = 0; i < Count; i++) { Sum += SpeedAt(From + (i + 0.5) * Bit) * Bit; }
	return Sum;
}

/** Every step: the clock of the trains is a rule of the time in the shot and of nothing else, so every take is the same. */
void UBakuFilm::RunMetro(float Time)
{
	if (!Metro.bOn) { return; }
	UBakuMetro* Under = UBakuMetro::Of(this);
	if (!Under || !Under->Data()) { return; }
	const FBakuMetroData& All = *Under->Data();
	if (Metro.Service == INDEX_NONE)
	{
		if (!FindTrain(All)) { return; }
		Metro.Begins = Metro.Event - Lasts(-Roll, Metro.At);
		if (UBakuMetroCrowd* Crowd = GetWorld()->GetSubsystem<UBakuMetroCrowd>()) { Crowd->Room = Metro.Room; }
	}
	if (Ticks <= 0) { Metro.Ran = 0.0; } else { Metro.Ran += Speeds.IsEmpty() ? Fast / (Rate * Steps) : SpeedAt(Time - 0.5f / (Rate * Steps)) / (Rate * Steps); }
	Under->Set(Metro.Begins + Metro.Ran);
	if (Under->IsUnder() != Metro.bUnder) { Under->Under(Metro.bUnder); }
	if (Metro.Dark.Num()) { Under->Dim(SpeedOf(Metro.Dark, Time)); }
	UBakuPeople* People = CastChecked<ABakuDrivePawn>(GetOwner())->GetPeople();
	UBakuMetroApart* Apart = UBakuMetroApart::Of(this);
	if (!People) { return; }
	if (Apart && Apart->Guests.IsEmpty() && (Folk.Num() || Metro.Riders.Num())) { for (const auto& Shape : People->Shapes()) { if (Shape) { Apart->Guests.Add(Shape.Get()); } } }
	for (const FFolk& One : Metro.Riders)
	{
		const FTransform On = Frame(One.On);
		const FVector Sees = On.TransformVector(One.Sees - One.At);
		People->Direct(One.Is, On.TransformPosition(One.At), FMath::RadiansToDegrees(FMath::Atan2(Sees.Y, Sees.X)), One.Does, 0.0f);
	}
}

/** `train`: the middle of the chosen wagon, on its floor, ahead the way it runs; `station`: the beginning of the platform, on its floor, along it. */
FTransform UBakuFilm::Frame(const FString& Of) const
{
	const UBakuMetro* Under = UBakuMetro::Of(this);
	if (!Under || !Under->Data() || Metro.Service == INDEX_NONE) { return FTransform::Identity; }
	const FBakuMetroData& All = *Under->Data();
	if (Of == TEXT("station")) { return All.Stations[Metro.Station].Frame; }
	const auto& Service = All.Services[Metro.Service];
	const auto When = Service.When(0, Under->Clock());
	const int32 Car = When.Way == 0 ? Metro.Wagon : FBakuMetroData::Cars - 1 - Metro.Wagon;
	FTransform Is = All.CarPlace(Service, When.Way, When.Nose, Car);
	Is.SetLocation(Is.TransformPosition(FVector(0.0, 0.0, All.CarKind(Car).Floor)));
	const bool bAhead = (Car != FBakuMetroData::Cars - 1) == (When.Way == 0);
	if (!bAhead) { const FRotator R = Is.Rotator(); Is.SetRotation(FRotator(-R.Pitch, R.Yaw + 180.0, 0.0).Quaternion()); }
	return Is;
}

/** Halls, tunnels and the train itself stand, so the first picture may be taken. */
bool UBakuFilm::IsMetroThere() const
{
	if (!Metro.bOn) { return true; }
	const UBakuMetro* Under = UBakuMetro::Of(this);
	if (!Under || Metro.Service == INDEX_NONE || (Metro.bUnder && !Under->IsSettled())) { return false; }
	if (Follows != Train_) { return true; }
	return Under->GetTrains().ContainsByPredicate([&](const ABakuMetroTrain* T) { return T && T->GetService() == Metro.Service && T->GetNumber() == 0; });
}
