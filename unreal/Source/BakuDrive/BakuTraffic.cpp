#include "BakuTraffic.h"
#include "BakuCrowd.h"
#include "BakuDrive.h"
#include "BakuDrivePawn.h"
#include "BakuDriving.h"
#include "BakuSounds.h"
#include "BakuTrafficSound.h"
#include "Algo/BinarySearch.h"
#include "Algo/Find.h"
#include "Components/BoxComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInterface.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "PhysicalMaterials/PhysicalMaterial.h"
#include "UObject/ConstructorHelpers.h"
#include "PhysicsEngine/BodySetup.h"

namespace
{
	constexpr int32 Most = 60;				// cars at a time
	constexpr float Gone = 430.0f;			// metres from the player: further off there are none
	constexpr float Small = 330.0f;			// so far away a car is a few dots, nobody sees it come out of nothing
	constexpr float Behind = 160.0f;		// the same for those he has passed
	constexpr float Gas = 1.7f, Brake = 2.6f;	// m/s2, as people drive in town
	constexpr float Bends = 2.4f;			// m/s2 sideways, more is no fun for the passengers
	constexpr double Square = 10000.0;		// cm

	/** Where the wheels of each car are, cm: front and rear axle before its middle, radius of the tyre, and how far from the middle line it begins. Measured in art/cars/Cars.glb. */
	struct FWheels { const TCHAR* Name; float Front, Rear, Radius, Inside; };
	constexpr FWheels Wheels[] = {
		{ TEXT("SovietSaloon"), 131.1f, -111.5f, 28.8f, 62.8f },
		{ TEXT("SmallSaloon"), 133.5f, -125.4f, 31.2f, 65.3f },
		{ TEXT("BigSaloon"), 149.0f, -131.0f, 31.7f, 65.8f },
		{ TEXT("Offroader"), 145.5f, -132.8f, 38.5f, 65.3f },
		{ TEXT("SovietSaloonOld"), 131.2f, -111.0f, 28.8f, 62.8f },
		{ TEXT("ModernSaloon"), 141.6f, -134.9f, 32.7f, 68.8f },
		{ TEXT("Crossover"), 137.4f, -129.6f, 35.0f, 68.8f },
		{ TEXT("Van"), 159.3f, -150.0f, 33.5f, 72.3f },
		{ TEXT("LondonTaxi"), 154.5f, -134.5f, 32.5f, 70.3f },
		{ TEXT("CityBus"), 322.8f, -271.7f, 48.0f, 97.0f },
		{ TEXT("BudgetSaloon"), 133.1f, -122.8f, 30.5f, 65.3f },
		{ TEXT("ExecutiveSaloon"), 148.6f, -136.6f, 32.8f, 67.3f },
		{ TEXT("Hatchback"), 128.1f, -129.9f, 31.5f, 67.8f },
		{ TEXT("CityHatch"), 110.9f, -122.9f, 26.5f, 58.3f },
		{ TEXT("SmallCrossover"), 127.9f, -131.0f, 33.2f, 66.3f },
		{ TEXT("BigOffroader"), 150.4f, -134.5f, 39.5f, 68.8f },
		{ TEXT("SovietEstate"), 130.5f, -111.5f, 28.8f, 62.8f },
		{ TEXT("SovietOffroader"), 113.6f, -106.9f, 34.2f, 63.8f },
		{ TEXT("FamilyVan"), 136.0f, -135.6f, 31.8f, 68.3f },
		{ TEXT("DeliveryVan"), 194.5f, -170.5f, 34.8f, 74.3f },
		{ TEXT("Pickup"), 174.5f, -133.5f, 38.3f, 63.8f },
		{ TEXT("SmallLorry"), 196.1f, -127.2f, 35.5f, 66.3f },
		{ TEXT("WhiteTaxi"), 136.0f, -133.9f, 31.2f, 66.8f },
	};
	/** The way of a car that drives round something, one step on: it steers no sharper than a car can. */
	void Sway(float& Aside, float& Lean, float To, float Step)
	{
		Lean += FMath::Clamp(FMath::Clamp((To - Aside) * 0.4f, -0.6f, 0.6f) - Lean, -0.25f * Step, 0.25f * Step);
		Aside += Lean * Step;
		if (To == 0.0f && FMath::Abs(Aside) < 0.02f && FMath::Abs(Lean) < 0.02f) { Aside = Lean = 0.0f; }
	}
	FVector RightOf(const FVector& Way) { return FVector(-Way.Y, Way.X, 0.0); }

	/** The kinds that drive, by the names of art/cars, and what they weigh. Lorries and vans swing out in narrow bends, so they are few by nature. */
	struct FWeight { const TCHAR* Name; float Mass; };
	const FWeight Weights[] = { { TEXT("SovietSaloon"), 1000 }, { TEXT("SovietEstate"), 1050 }, { TEXT("SovietOffroader"), 1200 }, { TEXT("BudgetSaloon"), 1150 }, { TEXT("SmallSaloon"), 1200 }, { TEXT("ModernSaloon"), 1450 },
		{ TEXT("BigSaloon"), 1650 }, { TEXT("ExecutiveSaloon"), 1700 }, { TEXT("Hatchback"), 1200 }, { TEXT("CityHatch"), 900 }, { TEXT("SmallCrossover"), 1350 }, { TEXT("Crossover"), 1600 }, { TEXT("Offroader"), 2000 },
		{ TEXT("BigOffroader"), 2400 }, { TEXT("FamilyVan"), 1700 }, { TEXT("Van"), 1900 }, { TEXT("DeliveryVan"), 2300 }, { TEXT("Pickup"), 2000 }, { TEXT("SmallLorry"), 3000 } };
	float MassOf(const FString& Name) { for (const FWeight& W : Weights) { if (Name.StartsWith(W.Name)) { return W.Mass; } } return 0.0f; }
}

UBakuTraffic::UBakuTraffic()
{
	PrimaryComponentTick.bCanEverTick = true;
	// Before the physics, so that it knows how fast they move when somebody touches them.
	PrimaryComponentTick.TickGroup = TG_PrePhysics;
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Paint(TEXT("/Game/City/Kits/Cars/Moving.Moving"));
	Moving = Paint.Object;
}

bool UBakuTraffic::Read()
{
	TArray<uint8> Raw;
	FString From = BakuFile(TEXT("traffic.bin"));
	FParse::Value(FCommandLine::Get(), TEXT("BakuLanes="), From);	// to try new lanes without packing the app anew
	if (!FFileHelper::LoadFileToArray(Raw, *From) || Raw.Num() < 36 || FMemory::Memcmp(Raw.GetData(), "BTRF", 4) != 0) { return false; }
	const uint32* Head = reinterpret_cast<const uint32*>(Raw.GetData() + 4);
	const uint32 NumPaths = Head[1], NumPoints = Head[2], NumNexts = Head[3], NumClash = Head[4];
	if (Head[0] != 2 || uint64(Raw.Num()) != 36 + uint64(NumPaths) * 44 + uint64(NumPoints) * 12 + uint64(NumNexts) * 8 + uint64(NumClash) * 4) { return false; }
	Lanes = Head[5];
	Round = reinterpret_cast<const float*>(Head)[6]; Amber = reinterpret_cast<const float*>(Head)[7];
	const uint32* At = Head + 8;
	Paths.Reserve(NumPaths);
	for (uint32 i = 0; i < NumPaths; i++, At += 11) { const float* F = reinterpret_cast<const float*>(At); Paths.Add({ int32(At[0]), int32(At[1]), int32(At[2]), int32(At[3]), int32(At[4]), int32(At[5]), int32(At[6]), F[7], F[8], F[9], F[10] }); }
	Points.Reserve(NumPoints);
	for (uint32 i = 0; i < NumPoints; i++, At += 3) { const float* F = reinterpret_cast<const float*>(At); Points.Emplace(F[0] * 100.0f, -F[1] * 100.0f, F[2] * 100.0f); }
	Nexts.Reserve(NumNexts);
	for (uint32 i = 0; i < NumNexts; i++, At += 2) { Nexts.Emplace(int32(At[0]), reinterpret_cast<const float*>(At)[1]); }
	Clash.Append(reinterpret_cast<const int32*>(At), NumClash);
	// A damaged file must not stop the game: then the streets stay empty.
	auto Fits = [](int32 First, int32 Num, uint32 All) { return First >= 0 && Num >= 0 && uint64(First) + uint64(Num) <= All; };
	bool bWhole = Lanes > 0 && uint32(Lanes) <= NumPaths && Round > 1.0f && Amber >= 0.0f;
	for (const FPath& P : Paths) { bWhole &= P.Num >= 2 && Fits(P.First, P.Num, NumPoints) && Fits(P.FirstNext, P.Nexts, NumNexts) && Fits(P.FirstClash, P.Clashes, NumClash) && FMath::IsFinite(P.Speed) && P.Speed > 0.0f && FMath::IsFinite(P.Wait) && FMath::IsFinite(P.Shift) && FMath::IsFinite(P.Green); }
	for (const FVector3f& P : Points) { bWhole &= !P.ContainsNaN() && P.GetAbsMax() < 1.0e7f; }
	for (const TPair<int32, float>& N : Nexts) { bWhole &= N.Key >= 0 && uint32(N.Key) < NumPaths && FMath::IsFinite(N.Value); }
	for (int32 C : Clash) { bWhole &= C >= 0 && uint32(C) < NumPaths; }
	if (!bWhole) { UE_LOG(LogBakuDrive, Warning, TEXT("Traffic: traffic.bin is damaged")); Paths.Empty(); return false; }
	Run.SetNumZeroed(NumPoints);
	for (int32 p = 0; p < Paths.Num(); p++)
	{
		const FPath& P = Paths[p];
		for (int32 i = 1; i < P.Num; i++) { Run[P.First + i] = Run[P.First + i - 1] + FVector3f::Dist2D(Points[P.First + i - 1], Points[P.First + i]) / 100.0f; }
		if (p >= Lanes) { continue; }
		for (float S = 4.0f; S < LongOf(p) - 4.0f; S += 20.0f)
		{
			const FVector Spot = On(p, S);
			Squares.FindOrAdd(FIntPoint(FMath::FloorToInt32(Spot.X / Square), FMath::FloorToInt32(Spot.Y / Square))).Emplace(p, S);
		}
	}
	return true;
}

void UBakuTraffic::BeginPlay()
{
	Super::BeginPlay();
	bOn = !FParse::Param(FCommandLine::Get(), TEXT("BakuEmpty")) && (!FApp::IsUnattended() || FParse::Param(FCommandLine::Get(), TEXT("BakuTraffic")));
	if (!bOn) { SetComponentTickEnabled(false); return; }
	const double Began = FPlatformTime::Seconds();
	for (TActorIterator<ABakuCrowd> It(GetWorld()); It; ++It)
	{
		const UStaticMesh* Mesh = It->Copies->GetStaticMesh();
		const float Mass = Mesh ? MassOf(Mesh->GetName()) : 0.0f;
		const UBodySetup* Setup = Mass > 0.0f ? Mesh->GetBodySetup() : nullptr;
		if (!Setup || Setup->AggGeom.BoxElems.IsEmpty() || It->Copies->GetInstanceCount() == 0) { continue; }
		const FKBoxElem& Box = Setup->AggGeom.BoxElems[0];
		Kinds.Add({ *It, FVector(Box.X, Box.Y, Box.Z), Mass, It->Copies->GetInstanceCount() });
		Shares += It->Copies->GetInstanceCount();
	}
	if (!Read() || Kinds.IsEmpty())
	{
		UE_LOG(LogBakuDrive, Warning, TEXT("Traffic: no lanes or no cars, the streets stay empty"));
		bOn = false; SetComponentTickEnabled(false);
		return;
	}
	Iron = NewObject<UPhysicalMaterial>(this);
	Iron->Friction = 0.55f; Iron->Restitution = 0.05f;
	Iron->bOverrideRestitutionCombineMode = true; Iron->RestitutionCombineMode = EFrictionCombineMode::Min;
	Road = GetWorld()->SpawnActor<AActor>();
	USceneComponent* Root = NewObject<USceneComponent>(Road);
	Road->SetRootComponent(Root); Root->RegisterComponent();
	Dice.Initialize(FApp::IsUnattended() ? 5 : FMath::Rand());
	Again();
	UE_LOG(LogBakuDrive, Log, TEXT("Traffic: %d lanes, %d turns, %d kinds of cars, %d on the road, ready in %.0f ms"), Lanes, Paths.Num() - Lanes, Kinds.Num(), Cars.Num(), (FPlatformTime::Seconds() - Began) * 1000.0);
}

void UBakuTraffic::Again()
{
	while (Cars.Num()) { Remove(Cars.Num() - 1); }
	for (int32 i = 0; i < 400 && Cars.Num() < Most; i++) { Add(true); }
}

void UBakuTraffic::Clear(const FVector& At, double Far)
{
	for (int32 i = Cars.Num() - 1; i >= 0; i--) { if (FVector::Dist2D(Cars[i].Body->GetComponentLocation(), At) < Far) { Remove(i); } }
}

FVector UBakuTraffic::On(int32 Path, float S, FVector* Way) const
{
	const FPath& P = Paths[Path];
	const TConstArrayView<float> R = MakeArrayView(&Run[P.First], P.Num);
	const int32 k = FMath::Clamp(Algo::UpperBound(R, S) - 1, 0, P.Num - 2);
	const FVector A(Points[P.First + k]), B(Points[P.First + k + 1]);
	if (Way) { *Way = (B - A).GetSafeNormal2D(); }
	return FMath::Lerp(A, B, double((S - R[k]) / FMath::Max(R[k + 1] - R[k], 0.01f)));	// goes straight on before the first point and after the last
}

FVector UBakuTraffic::Ahead(const FCar& Car, float Far, FVector* Way) const
{
	float S = Car.S + Far;
	if (S < 0.0f && Car.Past != INDEX_NONE) { return On(Car.Past, FMath::Max(LongOf(Car.Past) + S, 0.0f), Way); }
	int32 r = 0;
	while (r + 1 < Car.Route.Num() && S > LongOf(Car.Route[r])) { S -= LongOf(Car.Route[r]); r++; }
	return On(Car.Route[r], S, Way);
}

void UBakuTraffic::Extend(FCar& Car) const
{
	float Far = -Car.S;
	for (int32 Path : Car.Route) { Far += LongOf(Path); }
	while (Far < 70.0f && Car.Route.Num() < 11)
	{
		const FPath& Last = Paths[Car.Route.Last()];
		if (!Last.Nexts) { return; }
		float All = 0.0f;
		for (int32 i = 0; i < Last.Nexts; i++) { All += Nexts[Last.FirstNext + i].Value; }
		float Pick = Dice.FRand() * All;
		int32 k = 0;
		while (k + 1 < Last.Nexts && Pick > Nexts[Last.FirstNext + k].Value) { Pick -= Nexts[Last.FirstNext + k].Value; k++; }
		Car.Route.Add(Nexts[Last.FirstNext + k].Key);
		Far += LongOf(Car.Route.Last());
	}
}

int32 UBakuTraffic::Shows(const FPath& Path) const
{
	if (Path.Wait < 0.0f) { return INDEX_NONE; }
	const float Part = float(FMath::Frac(GetWorld()->GetTimeSeconds() / Round + Path.Shift));
	return Part < Path.Green ? 2 : Part < Path.Green + Amber / Round ? 1 : 0;
}

bool UBakuTraffic::Red(const FPath& Path, float Far, float V) const
{
	if (Path.Wait < 0.0f || Far < -0.6f) { return false; }
	const int32 Light = Shows(Path);
	if (Light != 1) { return Light == 0 && Far > V * V / 14.0f - 0.5f; }
	// Amber: who gets over the line before it ends drives on, and who could not stop.
	const float Left = (Path.Green - float(FMath::Frac(GetWorld()->GetTimeSeconds() / Round + Path.Shift))) * Round + Amber;
	return Far > V * Left * 0.85f && Far > V * V / 10.0f;
}

bool UBakuTraffic::RedAhead(const FCar& Car, float To) const
{
	float Far = -Car.S - Car.Long * 0.5f;
	for (int32 r = 0; r < Car.Route.Num() && Far < To; r++)
	{
		const FPath& Path = Paths[Car.Route[r]];
		if (Path.Wait >= 0.0f && Far + Path.Wait <= To && Red(Path, Far + Path.Wait, Car.V)) { return true; }
		Far += LongOf(Car.Route[r]);
	}
	return false;
}

bool UBakuTraffic::Free(int32 Me, int32 At, float Far) const
{
	const FCar& Car = Cars[Me];
	const FPath& Turn = Paths[Car.Route[At]];
	if (!Turn.Clashes) { return true; }
	const int32* From = &Clash[Turn.FirstClash];
	auto Tell = [&](const TCHAR* What, int32 j) { if (Say) { *Say += FString::Printf(TEXT("turn %d: %d on %d %s (%.0f km/h, waits %.0f); "), Car.Route[At], j, Cars[j].Route[0], What, Cars[j].V * 3.6f, Cars[j].Waits); } };
	const TConstArrayView<int32> Bad = MakeArrayView(From, Turn.Clashes);
	for (int32 j = 0; j < Cars.Num(); j++)
	{
		const FCar& Other = Cars[j];
		if (j == Me || Other.bHit) { continue; }
		// Somebody is on it, or his rear still is. When both have stood for long, each may wait for the other: then who has room to pass him does, his eyes tell him (Want).
		const bool bTired = Car.Waits > 7.0f + 0.4f * (Me % 5);
		if (Bad.Contains(Other.Route[0]) || (Other.Past != INDEX_NONE && Other.S < Other.Long * 0.5f + 0.8f && Bad.Contains(Other.Past))) { if (bTired && Other.V < 0.3f && Other.Waits > 4.0f) { continue; } Tell(TEXT("is on it"), j); return false; }
		// No room behind the crossing: who drives on now stands in everybody's way. At a red light there will be room soon, and even the tired one waits for it.
		if ((!bTired || Other.bRed) && At + 1 < Car.Route.Num() && Other.Route[0] == Car.Route[At + 1] && Other.V < 2.0f && Other.S - Other.Long * 0.5f < Car.Long + 1.5f) { Tell(TEXT("leaves no room behind it"), j); return false; }
		// Who has stood at his line for long is let in: the next one who can still stop with ease does, once.
		if (Other.Waits > 6.0f + 0.3f * (j % 7) && Other.Route.Num() > 1 && LongOf(Other.Route[0]) - Other.S < Other.Long * 0.5f + 2.0f && Bad.Contains(Other.Route[1]) && Car.Waits < 1.5f && Far > Car.V * Car.V / (2.0f * Brake) + 3.0f) { Tell(TEXT("is let in"), j); return false; }
		if (bTired || Other.bRed || Other.Route.Num() < 2 || !Bad.Contains(Other.Route[1])) { continue; }
		// He comes along the bigger road, or is nearer.
		const float His = LongOf(Other.Route[0]) - Other.S, Time = His / FMath::Max(Other.V, 1.5f);
		const int32 Bigger = Paths[Other.Route[1]].Rank - Turn.Rank;
		if (Time < 3.0f && Other.Waits < 3.0f && (Bigger > 0 || (Bigger == 0 && (His < Far - 1.0f || (His < Far + 1.0f && j < Me))))) { Tell(TEXT("comes first"), j); return false; }
	}
	return true;
}

float UBakuTraffic::Want(int32 Me, int32& Cause, float* CauseAt) const
{
	const FCar& Car = Cars[Me];
	const float V = Car.V, Stop = V * V / (2.0f * Brake);
	Cause = 0;
	float Speed = Paths[Car.Route[0]].Speed * Car.Taste;
	float Gap = 1.0e6f, His = 0.0f;
	auto Before = [&](float Far, float Moves, const TCHAR* What = TEXT("the turn is not free"), int32 Who = INDEX_NONE)
	{
		if (Far < Gap) { Gap = Far; His = Moves; }
		if (Say && Far < 12.0f) { *Say += FString::Printf(TEXT("%.1f m: %s %d; "), Far, What, Who); }
	};

	// Along its own way: who drives there, how fast the turns are, and may it go in?
	float Far = -Car.S;
	for (int32 r = 0; r < Car.Route.Num() && Far < 60.0f; r++)
	{
		const int32 Path = Car.Route[r];
		for (int32 j = 0; j < Cars.Num(); j++)
		{
			const FCar& Other = Cars[j];
			if (j == Me || Other.bHit || Other.Route[0] != Path || (r == 0 && (Other.S < Car.S || (Other.S == Car.S && j < Me)))) { continue; }
			Before(Far + Other.S - (Car.Long + Other.Long) * 0.5f, Other.V, TEXT("behind"), j);
		}
		const FPath& Here = Paths[Path];
		if (const float Line = Far + Here.Wait - Car.Long * 0.5f; Red(Here, Line, V)) { Before(Line - 0.4f, 0.0f, TEXT("red light")); }
		if (r > 0)
		{
			const float Top = Paths[Path].Speed * (Path >= Lanes ? 1.0f : Car.Taste);
			Speed = FMath::Min(Speed, FMath::Sqrt(Top * Top + 2.0f * 1.8f * FMath::Max(Far, 0.0f)));
			if (Path >= Lanes && Far > 0.0f && Far < Stop + 9.0f && !Free(Me, r, Far)) { Before(Far - Car.Long * 0.5f + 0.4f, 0.0f); break; }
		}
		Far += LongOf(Path);
	}
	// Bends of the street itself.
	for (const float D : { 5.0f, 13.0f, 24.0f })
	{
		FVector A, B;
		Ahead(Car, D - 4.0f, &A); Ahead(Car, D + 4.0f, &B);
		const float Turned = FMath::Acos(FMath::Clamp(float(A | B), -1.0f, 1.0f));
		if (Turned > 0.08f) { Speed = FMath::Min(Speed, FMath::Sqrt(Bends * 8.0f / Turned + 2.0f * 1.8f * FMath::Max(D - 4.0f, 0.0f))); }
	}
	// While it drives round something: how far beside its lane it will be after so many metres.
	float Swayed[56] = {};
	const bool bSways = Car.AsideTo != 0.0f || Car.Aside != 0.0f;
	if (bSways) { float Aside = Car.Aside, Lean = Car.Lean; for (float& B : Swayed) { B = Aside; Sway(Aside, Lean, Car.AsideTo, 1.0f); } Speed = FMath::Min(Speed, 5.0f); }
	// The player, and cars that were knocked off their lane: whatever stands in the way. `Room` to keep before it, so that one can steer round it later.
	auto Look = [&](const FVector& At, const FVector& Nose, double Long, double Wide, const FVector& Moves, float Room = 0.0f, int32 Who = 0, int32 Number = INDEX_NONE)
	{
		const FVector Mine = Car.Body->GetComponentLocation();
		if (FVector::DistSquared2D(At, Mine) > FMath::Square(5500.0) || FMath::Abs(At.Z - Mine.Z) > 400.0) { return; }
		for (float D = 1.0f; D < FMath::Min(Stop + 14.0f, 50.0f); D += 1.0f)
		{
			FVector Way;
			const float Here = Car.Long * 0.5f + D;
			FVector To = Ahead(Car, Here, &Way) - At;
			if (bSways) { To += RightOf(Way) * (Swayed[FMath::Min(int32(Here), 55)] * 100.0); }
			const double Along = To.X * Nose.X + To.Y * Nose.Y, Aside = -To.X * Nose.Y + To.Y * Nose.X;
			if (FMath::Abs(Along) < Long + Car.Half.Y + 25.0 && FMath::Abs(Aside) < Wide + Car.Half.Y + 25.0) 
			{
				const float Far_ = D - 0.6f - (bSways ? 0.0f : Room);
				if (Far_ < Gap) { Cause = Who; if (CauseAt) { *CauseAt = Far_; } }
				Before(Far_, FMath::Max(float(Moves | Way) / 100.0f, 0.0f), Who == 1 ? TEXT("the player") : Who == 2 ? TEXT("a wreck") : TEXT("sees"), Number);
				return;
			}
		}
	};
	const USkeletalMeshComponent* Player = CastChecked<ABakuDrivePawn>(GetOwner())->GetMesh();
	Look(Player->GetComponentLocation(), Player->GetForwardVector().GetSafeNormal2D(), 225.0, 95.0, Player->GetPhysicsLinearVelocity(), Player->GetPhysicsLinearVelocity().SizeSquared() < 10000.0 ? 6.0f : 0.0f, 1);
	for (int32 j = 0; j < Cars.Num(); j++)
	{
		if (Cars[j].bHit) { Look(Cars[j].Body->GetComponentLocation(), Cars[j].Body->GetForwardVector().GetSafeNormal2D(), Cars[j].Half.X, Cars[j].Half.Y, Cars[j].Moves, Cars[j].Moves.SizeSquared() < 10000.0 ? 6.0f : 0.0f, 2); }
	}
	// Where lanes join, part or run beside each other: whoever goes about the same way and is further on goes first.
	const FVector Mine = Car.Body->GetComponentLocation(), Nose = Car.Body->GetForwardVector();
	for (int32 j = 0; j < Cars.Num(); j++)
	{
		const FCar& Other = Cars[j];
		if (j == Me || Other.bHit || Other.Route[0] == Car.Route[0]) { continue; }
		const FVector To = Other.Body->GetComponentLocation() - Mine;
		if (To.SizeSquared2D() > FMath::Square((Stop + 18.0) * 100.0) || (To | Nose) <= 0.0) { continue; }
		const FVector Theirs = Other.Body->GetForwardVector();
		// Who is beside his lane to pass something, and who stands across a crossing for long, is in the way of everybody.
		const bool bOdd = FMath::Abs(Other.Aside) > 0.7f || (Other.V < 0.3f && Car.Waits > 4.0f) || (Other.V < 0.3f && Car.Route[0] >= Lanes);
		if (!bOdd && ((Theirs | Nose) < 0.35 || ((To | Theirs) <= 0.0 && Me < j))) { continue; }
		Look(Other.Body->GetComponentLocation(), Theirs.GetSafeNormal2D(), Other.Half.X, Other.Half.Y, Other.Moves, 0.0f, 0, j);
	}
	// How a person drives behind another: some room, a second of time, and the more the faster one comes up to him.
	const float Room = 2.2f + V * 1.1f + FMath::Max(V * (V - His) / (2.0f * FMath::Sqrt(Gas * Brake)), -V);
	const float Pull = Gas * (1.0f - FMath::Pow(V / FMath::Max(Speed, 0.5f), 4.0f) - (Gap < 200.0f ? FMath::Square(Room / FMath::Max(Gap, 0.3f)) : 0.0f));
	return FMath::Clamp(Pull, Gap < 200.0f ? -9.0f : -3.5f, Gas);
}

void UBakuTraffic::Place(FCar& Car, bool bNear, float Delta)
{
	const float Axle = Car.Long * 0.3f;
	FVector Ways[2], Ends[2] = { Ahead(Car, Axle, &Ways[0]), Ahead(Car, -Axle, &Ways[1]) };
	if (Car.Aside != 0.0f || Car.Lean != 0.0f) { for (int32 i = 0; i < 2; i++) { Ends[i] += RightOf(Ways[i]) * ((Car.Aside + Car.Lean * (i ? -Axle : Axle)) * 100.0); } }
	for (int32 i = 0; i < 2; i++)
	{
		// The lane knows its height every four metres; near the player the ground itself is asked.
		if (bNear)
		{
			FCollisionQueryParams Rule(NAME_None, true, Road);
			Rule.AddIgnoredActor(GetOwner());
			for (int32 k = 0; k < 4; k++)
			{
				FHitResult Hit;
				if (!GetWorld()->LineTraceSingleByChannel(Hit, Ends[i] + FVector(0, 0, 130), Ends[i] - FVector(0, 0, 250), ECC_Visibility, Rule)) { break; }
				if (Hit.GetActor() && Hit.GetActor()->IsA<ABakuCrowd>()) { Rule.AddIgnoredActor(Hit.GetActor()); continue; }
				const float Off = Hit.ImpactPoint.Z - Ends[i].Z;
				Car.Lift[i] = Delta > 0.0f ? FMath::FInterpTo(Car.Lift[i], Off, Delta, 14.0f) : Off;
				break;
			}
		}
		Ends[i].Z += Car.Lift[i];
	}
	const FVector Along = Ends[0] - Ends[1];
	const FRotator Turned(FMath::RadiansToDegrees(FMath::Atan2(Along.Z, Along.Size2D())), FMath::RadiansToDegrees(FMath::Atan2(Along.Y, Along.X)), 0.0);
	const FVector At = (Ends[0] + Ends[1]) * 0.5 + Turned.RotateVector(FVector(0, 0, Car.Half.Z + 2.0));
	Car.Body->SetWorldLocationAndRotation(At, Turned, false, nullptr, Delta > 0.0f ? ETeleportType::None : ETeleportType::ResetPhysics);
	Car.Moves = Turned.Vector() * Car.V * 100.0;
}

bool UBakuTraffic::Add(bool bFirst)
{
	const FVector Me = GetOwner()->GetActorLocation(), Goes = GetOwner()->GetVelocity();
	const FVector Middle = Me + Goes.GetClampedToMaxSize2D(3000.0) * 3.0;	// more of them where the player is going
	const FIntPoint Here(FMath::FloorToInt32(Middle.X / Square) + Dice.RandRange(-4, 4), FMath::FloorToInt32(Middle.Y / Square) + Dice.RandRange(-4, 4));
	const TArray<TPair<int32, float>>* In = Squares.Find(Here);
	if (!In) { return false; }
	const TPair<int32, float> Spot = (*In)[Dice.RandRange(0, In->Num() - 1)];
	const int32 Rank = Paths[Spot.Key].Rank;
	if (Dice.FRand() > (Rank >= 4 ? 1.0f : Rank == 3 ? 0.85f : Rank == 2 ? 0.65f : 0.3f)) { return false; }
	const FVector At = On(Spot.Key, Spot.Value);
	const double Far = FVector::Dist2D(At, Me) / 100.0;
	const APlayerController* Player = GetWorld()->GetFirstPlayerController();
	const FVector Eye = Player && Player->PlayerCameraManager ? Player->PlayerCameraManager->GetCameraLocation() : Me;
	const FVector Sees = Player && Player->PlayerCameraManager ? Player->PlayerCameraManager->GetCameraRotation().Vector() : GetOwner()->GetActorForwardVector();
	// Nobody comes out of nothing before one's eyes: behind a house, or so far off that he is a dot.
	const bool bAhead = ((At - Eye).GetSafeNormal() | Sees) > 0.4;
	if (Far > (((At - Me).GetSafeNormal() | Sees) < 0.2 ? Behind - 15.0f : Gone - 30.0f) || Far < (bFirst ? 22.0 : bAhead ? 110.0 : 90.0)) { return false; }
	for (const FCar& Other : Cars) { if (FVector::DistSquared2D(Other.Body->GetComponentLocation(), At) < FMath::Square(1500.0)) { return false; } }
	if (!bFirst && Far < Small && Seen(At)) { return false; }

	int32 Pick = Dice.RandRange(0, Shares - 1), k = 0;
	while (k + 1 < Kinds.Num() && Pick >= Kinds[k].Share) { Pick -= Kinds[k].Share; k++; }
	const FKind& Kind = Kinds[k];
	FCar& Car = Cars.AddDefaulted_GetRef();
	const bool bAlongY = Kind.Size.Y >= Kind.Size.X;
	Car.Half = FVector(FMath::Max(Kind.Size.X, Kind.Size.Y), FMath::Min(Kind.Size.X, Kind.Size.Y), Kind.Size.Z) * 0.5;
	Car.Long = Car.Half.X / 50.0f;
	Car.Mass = Kind.Mass;
	Car.Taste = Dice.FRandRange(0.84f, 1.12f);
	Car.Who = ++LastWho;
	Car.Patience = Dice.FRandRange(1.2f, 4.0f);
	Car.Route.Add(Spot.Key);
	Car.S = Spot.Value;
	Extend(Car);

	UBoxComponent* Body = NewObject<UBoxComponent>(Road);
	Body->SetBoxExtent(Car.Half, false);
	Body->SetupAttachment(Road->GetRootComponent());
	Body->SetUsingAbsoluteLocation(true); Body->SetUsingAbsoluteRotation(true); Body->SetUsingAbsoluteScale(true);
	Body->SetMobility(EComponentMobility::Movable);
	Body->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
	Body->SetCollisionObjectType(ECC_WorldDynamic);
	Body->SetCollisionResponseToAllChannels(ECR_Block);
	// The eye of the camera and whoever asks for the ground look through it.
	Body->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	Body->SetCollisionResponseToChannel(ECC_Visibility, ECR_Ignore);
	Body->SetPhysMaterialOverride(Iron);
	Body->SetCanEverAffectNavigation(false);
	Body->RegisterComponent();
	Car.Body = Body;

	// One copy of the parked shape, in the paint of one of them.
	UInstancedStaticMeshComponent* From = Kind.Crowd->Copies;
	UInstancedStaticMeshComponent* Shape = NewObject<UInstancedStaticMeshComponent>(Road);
	Shape->SetupAttachment(Body);
	Shape->SetRelativeLocationAndRotation(FVector(0, 0, -Car.Half.Z - 2.0), FRotator(0.0, bAlongY ? -90.0 : 0.0, 0.0));
	Shape->SetStaticMesh(From->GetStaticMesh());
	for (int32 m = 0; m < From->GetNumMaterials(); m++) { Shape->SetMaterial(m, From->GetMaterial(m)); }
	const FString Name = From->GetStaticMesh()->GetName();
	if (const FWheels* W = Algo::FindByPredicate(Wheels, [&](const FWheels& One) { return Name == One.Name; }); W && Moving)
	{
		if (const int32 Slot = Shape->GetMaterialIndex(TEXT("Fittings")); Slot != INDEX_NONE) { Shape->SetMaterial(Slot, Moving); }
		Car.Tyre = W->Radius;
		Shape->SetCustomPrimitiveDataVector4(0, FVector4(0.0f, W->Front, W->Rear, W->Radius));
		Shape->SetCustomPrimitiveDataVector2(4, FVector2D(W->Inside, 0.0f));
	}
	Shape->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Shape->SetCanEverAffectNavigation(false);
	const int32 Numbers = From->NumCustomDataFloats, Model = Dice.RandRange(0, From->GetInstanceCount() - 1);
	Shape->SetNumCustomDataFloats(Numbers);
	Shape->AddInstance(FTransform::Identity);
	if (Numbers > 0 && From->PerInstanceSMCustomData.IsValidIndex((Model + 1) * Numbers - 1)) { Shape->SetCustomData(0, MakeArrayView(&From->PerInstanceSMCustomData[Model * Numbers], Numbers), false); }
	Shape->RegisterComponent();
	Car.Shape = Shape;

	Car.V = Paths[Spot.Key].Speed * 0.7f;
	// It has already seen the light it comes to.
	float Along = -Car.S - Car.Long * 0.5f;
	for (int32 Path : Car.Route)
	{
		const FPath& P = Paths[Path];
		if (const int32 Light = Shows(P); (Light == 0 || Light == 1) && Along + P.Wait > -0.6f) { Car.V = FMath::Min(Car.V, FMath::Sqrt(2.0f * Brake * FMath::Max(Along + P.Wait - 2.0f, 0.0f))); }
		Along += LongOf(Path);
	}
	Place(Car, Far < 90.0, 0.0f);
	return true;
}

void UBakuTraffic::Remove(int32 Which)
{
	Cars[Which].Shape->DestroyComponent();
	Cars[Which].Body->DestroyComponent();
	Cars.RemoveAtSwap(Which);
}

void UBakuTraffic::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	const double Began = FPlatformTime::Seconds();
	Delta = FMath::Min(Delta, 0.1f);
	Pictures++;
	const FVector Me = GetOwner()->GetActorLocation();
	const APlayerController* Player = GetWorld()->GetFirstPlayerController();
	const FVector Nose = GetOwner()->GetActorForwardVector(), Sees = Player && Player->PlayerCameraManager ? Player->PlayerCameraManager->GetCameraRotation().Vector() : Nose;
	for (int32 i = Cars.Num() - 1; i >= 0; i--)
	{
		const FVector To = Cars[i].Body->GetComponentLocation() - Me;
		const double Far = To.Size2D() / 100.0;
		// Behind the eye and behind the car: a look back must not empty the road ahead.
		const bool bBehind = (To.GetSafeNormal() | Sees) < 0.2 && (To.GetSafeNormal() | Nose) < 0.2;
		// Wrecks, and cars that wait for each other for ever, are towed away while nobody looks.
		const bool bOld = Cars[i].bHit ? Cars[i].Since > 30.0f : Cars[i].Waits > 100.0f || Cars[i].Stands > 140.0f;
		if (Far > Gone || (bBehind && Far > (Cars[i].bHit ? 90.0f : Behind)) || To.Z < -20000.0 || (bOld && Far > 15.0 && (Pictures + i) % 16 == 0 && !Seen(Cars[i].Body->GetComponentLocation()))) { Remove(i); }
	}
	if (Cars.Num() < Most) { for (int32 i = 0; i < 16; i++) { if (Add(false)) { break; } } }	// one at a time, or the picture jerks

	// First everybody makes up his mind, then all move.
	TArray<float, TInlineAllocator<64>> Pulls;
	TArray<int32, TInlineAllocator<64>> Causes;
	TArray<float, TInlineAllocator<64>> Where;
	for (int32 i = 0; i < Cars.Num(); i++) { int32 Cause = 0; float At = 0.0f; Pulls.Add(Cars[i].bHit ? 0.0f : Want(i, Cause, &At)); Causes.Add(Cause); Where.Add(At); }
	// Boxed in, one can still push a car that stands: slowly, with the gas down for half a second.
	const ABakuDrivePawn* Mine = CastChecked<ABakuDrivePawn>(GetOwner());
	Pushing = Mine->GetVelocity().SizeSquared2D() < 22500.0 && Mine->GetDriving()->IsPushing() ? Pushing + Delta : 0.0f;
	if (Pushing > 0.5f)
	{
		const FVector Way = Mine->GetActorForwardVector() * (Mine->GetDriving()->GasPressed() > 0.5f ? 1.0 : -1.0), Tip = Me + Way * 260.0;
		for (FCar& Car : Cars)
		{
			const FVector Local = Car.Body->GetComponentTransform().InverseTransformPositionNoScale(Tip);
			if (!Car.bHit && FMath::Abs(Local.X) < Car.Half.X + 60.0 && FMath::Abs(Local.Y) < Car.Half.Y + 60.0 && FMath::Abs(Local.Z) < 250.0) { Loosen(Car, Way * (Car.Mass * 60.0), Tip); Pushing = 0.0f; break; }
		}
	}
	SinceHorn += Delta;
	for (int32 i = 0; i < Cars.Num(); i++)
	{
		FCar& Car = Cars[i];
		Car.Since += Delta;
		if (Car.bHit) { Car.Moves = Car.Body->GetPhysicsLinearVelocity(); continue; }
		Car.V = FMath::Max(Car.V + Pulls[i] * Delta, 0.0f);
		// To creep up half a metre is no driving on: who does it at his line has still waited.
		Car.Waits = Car.V < 0.4f ? Car.Waits + Delta : Car.V > 2.2f ? 0.0f : Car.Waits;
		Car.Stands = Car.V < 0.4f ? Car.Stands + Delta : Car.V > 2.2f ? 0.0f : Car.Stands;
		Car.S += Car.V * Delta;
		if (Car.AsideTo != 0.0f || Car.Aside != 0.0f) { Sway(Car.Aside, Car.Lean, Car.AsideTo, Car.V * Delta); }
		// Something stands in its way: it blows the horn, and after a while it drives round it. Back to its lane as soon as that is free.
		Car.Quiet -= Delta;
		// At a red light everybody waits: nobody blows the horn, drives round or grows tired.
		Car.bRed = Red(Paths[Car.Route[0]], ToLine(Car), Car.V);
		// The light may be further on than its own piece of the road. Behind the player it counts as long as he too may be standing in its queue, behind a wreck only when that lies at the line.
		const bool bHeld = RedAhead(Car, Causes[i] == 1 ? Where[i] + 45.0f : Causes[i] == 2 ? Where[i] + 8.0f : 45.0f);
		if (bHeld && Car.V < 0.4f) { Car.Waits = 0.0f; }
		if (Causes[i] && !bHeld && Car.Blows < 3 && Car.Quiet <= 0.0f && SinceHorn > 0.45f && (Car.Waits > Car.Patience || (Pulls[i] < -5.0f && Car.V > 4.0f)))
		{
			Car.Blows++; Car.Quiet = Dice.FRandRange(3.0f, 8.0f); SinceHorn = 0.0f; Horns++;
			if (UBakuTrafficSound* Sound = GetOwner()->FindComponentByClass<UBakuTrafficSound>()) { Sound->Horn(Car.Body->GetComponentLocation(), Car.Who); }
		}
		else if (!Causes[i] && Car.V > 5.0f) { Car.Blows = 0; }
		if (Car.AsideTo == 0.0f && Causes[i] && !bHeld && Car.Waits > (Causes[i] == 1 ? 5.0f : 2.0f) && (Pictures + i) % 40 == 0)
		{
			No = FString::Printf(TEXT("x %.0f y %.0f: "), Car.Body->GetComponentLocation().X / 100.0, -Car.Body->GetComponentLocation().Y / 100.0);
			for (const float To : { -2.4f, -3.2f, 2.4f, 3.2f }) { if (Passes(i, To)) { Car.AsideTo = To; Rounds++; break; } }
		}
		else if (Car.AsideTo != 0.0f && (Pictures + i) % 12 == 0 && Passes(i, 0.0f)) { Car.AsideTo = 0.0f; }
		while (Car.Route.Num() > 1 && Car.S > LongOf(Car.Route[0])) { Car.S -= LongOf(Car.Route[0]); Car.Past = Car.Route[0]; Car.Route.RemoveAt(0); }
		Extend(Car);
		const double Far = FVector::Dist2D(Car.Body->GetComponentLocation(), Me);
		Place(Car, Far < 6000.0 || (Far < 14000.0 && (Pictures + i) % 4 == 0), Delta);
		if (Car.Tyre > 0.0f)
		{
			// The wheels roll as far as the car; the lamps at the back shine while it slows down or holds.
			Car.Turned = FMath::Fmod(Car.Turned + Car.V * Delta * 100.0f / Car.Tyre, UE_TWO_PI);
			Car.Stops = FMath::FInterpConstantTo(Car.Stops, Pulls[i] < -0.7f || Car.V < 0.2f ? 1.0f : 0.0f, Delta, 9.0f);
			if (Far < 20000.0) { Car.Shape->SetCustomPrimitiveDataFloat(0, Car.Turned); Car.Shape->SetCustomPrimitiveDataFloat(5, Car.Stops); }
		}
	}
	if (Pictures > 30) { Slowest = FMath::Max(Slowest, float((FPlatformTime::Seconds() - Began) * 1000.0)); }
}

bool UBakuTraffic::Owns(const UPrimitiveComponent* What) const { return bOn && What && What->GetOwner() == Road; }

float UBakuTraffic::Strike(const UPrimitiveComponent* Theirs, const FVector& Where, const FVector& Out, const FVector& Before, FVector& After)
{
	FCar* Car = Cars.FindByPredicate([&](const FCar& C) { return C.Body.Get() == Theirs; });
	After = Before;
	if (!Car) { return 0.0f; }
	const double Closing = FVector::DotProduct(Car->Moves - Before, Out);	// cm/s
	if (Closing < 80.0) { return 0.0f; }
	const USkeletalMeshComponent* Mine = CastChecked<ABakuDrivePawn>(GetOwner())->GetMesh();
	// Two lumps of iron that crumple: hardly any bounce, and the heavier one goes on.
	const double Heavy = FMath::Max(Mine->GetMass(), 800.0f), Bounce = 0.12;
	const double Blow = (1.0 + Bounce) * Closing / (1.0 / Heavy + 1.0 / Car->Mass);	// kg cm/s
	After = Before + Out * (Blow / Heavy);
	if (!Car->bHit)
	{
		Loosen(*Car, -Out * Blow, Where);
		UE_LOG(LogBakuDrive, Log, TEXT("Traffic: hit a %s with %.0f km/h, x %.0f y %.0f"), *Car->Shape->GetStaticMesh()->GetName(), Closing * 0.036, Where.X / 100.0, -Where.Y / 100.0);
	}
	return Closing / 100.0;
}

void UBakuTraffic::Loosen(FCar& Car, const FVector& Push, const FVector& Where)
{
	Car.bHit = true;
	Struck++;
	UBoxComponent* Body = Car.Body;
	Body->SetSimulatePhysics(true);
	Body->SetMassOverrideInKg(NAME_None, Car.Mass, true);
	Body->SetCenterOfMass(FVector(0.0, 0.0, -Car.Half.Z * 0.35));
	Body->SetLinearDamping(0.15f); Body->SetAngularDamping(0.8f);
	Body->SetPhysicsLinearVelocity(Car.Moves);
	// It is hit where it is hit, so it spins; but low, or it would tip over like a box.
	FVector Low = Where;
	Low.Z = FMath::Min(Low.Z, Body->GetComponentLocation().Z - Car.Half.Z * 0.2);
	Body->AddImpulseAtLocation(Push, Low);
	// It may fly into the next one, and that one is not nailed to the street either.
	Body->SetNotifyRigidBodyCollision(true);
	Body->OnComponentHit.AddUniqueDynamic(this, &UBakuTraffic::OnKnock);
	Car.Moves += Push / Car.Mass;
	Car.Since = 0.0f;
}

void UBakuTraffic::OnKnock(UPrimitiveComponent* Mine, AActor* Other, UPrimitiveComponent* Theirs, FVector Push, const FHitResult& Hit)
{
	FCar* Flies = Cars.FindByPredicate([&](const FCar& C) { return C.Body.Get() == Mine; });
	FCar* Stands = Theirs && Theirs != Mine ? Cars.FindByPredicate([&](const FCar& C) { return C.Body.Get() == Theirs; }) : nullptr;
	if (!Flies || !Stands || !Flies->bHit || Stands->bHit) { return; }
	FVector Out = Hit.ImpactNormal.GetSafeNormal2D();
	if (Out.IsNearlyZero()) { Out = (Mine->GetComponentLocation() - Theirs->GetComponentLocation()).GetSafeNormal2D(); }
	if ((Out | (Mine->GetComponentLocation() - Hit.ImpactPoint)) < 0.0) { Out = -Out; }
	const double Closing = (Stands->Moves - Flies->Moves) | Out;
	if (Closing < 100.0) { return; }
	const double Blow = 1.12 * Closing / (1.0 / Flies->Mass + 1.0 / Stands->Mass);
	Loosen(*Stands, -Out * Blow, Hit.ImpactPoint);
	Flies->Moves += Out * (Blow / Flies->Mass);
	Mine->SetPhysicsLinearVelocity(Flies->Moves);
	Knocked++;
	const float Far = FVector::Dist(Hit.ImpactPoint, GetOwner()->GetActorLocation()) / 100.0;
	BakuSounds::Play(this, Closing < 400.0 ? TEXT("bump") : TEXT("crash"), FMath::Clamp(float(Closing) / 1500.0f, 0.2f, 1.0f) * 15.0f / (15.0f + Far), 0.95f);
}

bool UBakuTraffic::Seen(const FVector& At) const
{
	const APlayerController* Player = GetWorld()->GetFirstPlayerController();
	const APlayerCameraManager* Camera = Player ? Player->PlayerCameraManager.Get() : nullptr;
	if (!Camera) { return true; }
	const FVector Eye = Camera->GetCameraLocation(), To = At + FVector(0, 0, 130) - Eye, Side = RightOf(To.GetSafeNormal2D()) * 210.0;
	if ((To.GetSafeNormal() | Camera->GetCameraRotation().Vector()) < 0.4) { return false; }
	FCollisionQueryParams Rule(NAME_None, true, Road);
	Rule.AddIgnoredActor(GetOwner());
	// Its roof and both its ends: a lamp post or a parked car can hide one of them, not all.
	for (const FVector& Part : { FVector(0, 0, 25), Side, -Side })
	{
		FHitResult Wall;
		if (!GetWorld()->LineTraceSingleByChannel(Wall, Eye, Eye + To + Part, ECC_Visibility, Rule)) { return true; }
	}
	return false;
}

bool UBakuTraffic::Passes(int32 Me, float To) const
{
	const FCar& Car = Cars[Me];
	// `No` keeps for the tests why the last one could not.
	auto Fails = [&](const TCHAR* What, int32 D) { if (To != 0.0f) { No += FString::Printf(TEXT("%.1f m aside, after %d m: %s; "), To, D, What); } return false; };
	const UWorld* World = GetWorld();
	const USkeletalMeshComponent* Player = CastChecked<ABakuDrivePawn>(GetOwner())->GetMesh();
	FCollisionQueryParams Rule(NAME_None, true, Road);
	Rule.AddIgnoredActor(GetOwner());
	// Two boxes on the street, seen from above: do they touch, with a hand's breadth between them?
	auto Touch = [&](const FVector& At, const FVector& Nose, const FVector& Their, const FVector& TheirNose, double Long, double Wide)
	{
		const FVector D = Their - At, Side = RightOf(Nose), TheirSide = RightOf(TheirNose);
		if (FMath::Abs(D.Z) > 300.0) { return false; }
		const double C = FMath::Abs(Nose | TheirNose), S = FMath::Abs(Nose | TheirSide), L = Car.Half.X + 15.0, W = Car.Half.Y + 22.0;
		return FMath::Abs(D | Nose) < L + Long * C + Wide * S && FMath::Abs(D | Side) < W + Long * S + Wide * C && FMath::Abs(D | TheirNose) < Long + L * C + W * S && FMath::Abs(D | TheirSide) < Wide + L * S + W * C;
	};
	const FVector PlayerNose = Player->GetForwardVector().GetSafeNormal2D();
	float Aside = Car.Aside, Lean = Car.Lean;
	for (int32 D = 1; D <= 52; D++)
	{
		Sway(Aside, Lean, To, 1.0f);
		FVector Way;
		const FVector Lane = Ahead(Car, D, &Way), Right = RightOf(Way), At = Lane + Right * (Aside * 100.0), Nose = (Way + Right * Lean).GetSafeNormal2D();
		if (D <= 24)
		{
			if (Touch(At, Nose, Player->GetComponentLocation(), PlayerNose, 225.0, 95.0)) { return Fails(TEXT("the player"), D); }
			for (int32 j = 0; j < Cars.Num(); j++) { if (j != Me && (Cars[j].bHit || To != 0.0f) && Touch(At, Nose, Cars[j].Body->GetComponentLocation(), Cars[j].Body->GetForwardVector().GetSafeNormal2D(), Cars[j].Half.X, Cars[j].Half.Y)) { return Fails(Cars[j].bHit ? TEXT("a wreck") : TEXT("a car"), D); } }
		}
		if (To == 0.0f) { if (D > 24) { break; } continue; }
		// Nobody comes towards it on the other side.
		for (int32 j = 0; j < Cars.Num(); j++)
		{
			if (j == Me || Cars[j].bHit || (Cars[j].Moves | Way) > -100.0) { continue; }
			const FVector Theirs = Cars[j].Body->GetComponentLocation() - At;
			if (FMath::Abs(Theirs | Way) < 150.0 && FMath::Abs(Theirs | Right) < 230.0 && FMath::Abs(Theirs.Z) < 300.0) { return Fails(TEXT("somebody comes"), D); }
		}
		if (D > 24 || D % 3 != 1) { continue; }
		// No wall, no parked car, no lamp; and it stays on the road: a kerb is a step.
		if (World->OverlapBlockingTestByChannel(At + FVector(0, 0, 100), Nose.ToOrientationQuat(), ECC_Visibility, FCollisionShape::MakeBox(FVector(Car.Half.X, Car.Half.Y + 12.0, 50.0)), Rule)) { return Fails(TEXT("something solid"), D); }
		FHitResult Mid, Edge;
		if (!World->LineTraceSingleByChannel(Mid, Lane + FVector(0, 0, 130), Lane - FVector(0, 0, 250), ECC_Visibility, Rule)) { return Fails(TEXT("no ground"), D); }
		const FVector Rim = At + RightOf(Nose) * (FMath::Sign(To) * (Car.Half.Y - 10.0));
		if (!World->LineTraceSingleByChannel(Edge, Rim + FVector(0, 0, 130), Rim - FVector(0, 0, 250), ECC_Visibility, Rule) || FMath::Abs((Edge.ImpactPoint.Z - Mid.ImpactPoint.Z) - (Rim.Z - Lane.Z)) > 9.0) { return Fails(TEXT("a kerb"), D); }
	}
	if (To == 0.0f) { return true; }
	// And nobody is about to pass it on that side.
	const FVector Here = Car.Body->GetComponentLocation(), Nose = Car.Body->GetForwardVector().GetSafeNormal2D(), Right = RightOf(Nose);
	for (int32 j = 0; j < Cars.Num(); j++)
	{
		if (j == Me || Cars[j].bHit || Cars[j].V < 1.0f) { continue; }
		const FVector Theirs = Cars[j].Body->GetComponentLocation() - Here;
		if ((Theirs | Nose) > -2200.0 && (Theirs | Nose) < 200.0 && FMath::Abs((Theirs | Right) - To * 100.0) < 190.0 && FMath::Abs(Theirs.Z) < 300.0) { return Fails(TEXT("somebody is beside"), 0); }
	}
	return true;
}
