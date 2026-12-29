#include "BakuTraffic.h"
#include "BakuDents.h"
#include "BakuNight.h"
#include "BakuBody.h"
#include "BakuBike.h"
#include "BakuCrowd.h"
#include "BakuDrive.h"
#include "BakuBreak.h"
#include "BakuDrivePawn.h"
#include "BakuPeople.h"
#include "BakuDriving.h"
#include "BakuSounds.h"
#include "BakuTrafficSound.h"
#include "Algo/BinarySearch.h"
#include "Algo/Find.h"
#include "Components/BoxComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SphereComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/OverlapResult.h"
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
	int32 Most = 60;						// cars at a time; a film asks for more with -BakuCars=
	constexpr float Gone = 430.0f;			// metres from the player: further off there are none
	constexpr float Small = 330.0f;			// so far away a car is a few dots, nobody sees it come out of nothing
	constexpr float Behind = 160.0f;		// the same for those he has passed
	constexpr float Gas = 2.8f, Brake = 3.4f;	// m/s2, as people drive in Baku
	constexpr float Eases = 2.4f;			// m/s2, how it slows down for a turn it sees coming
	/** How far ahead a car looks at this speed, metres: as far as it needs to slow down, and a bit. */
	float Sight(float V) { return FMath::Max(60.0f, V * V / (2.0f * Eases) + 25.0f); }
	constexpr int32 BusRank = 3;			// a bus keeps to streets of this rank and more: secondary, primary, trunk (tools/traffic)
	constexpr float BusShare = 0.05f;		// of the cars that come onto such a street
	constexpr float Bends = 3.6f;			// m/s2 sideways, more is no fun for the passengers
	constexpr double Square = 10000.0;		// cm
	/** From here on the player is fast (cm/s, 60 km/h). He drove 110 km/h and more through the city and ran into somebody every 16 seconds, four times out of five on a straight street: there was no way through. */
	constexpr double Fast = 1670.0;
	constexpr float Stronger = 1.5f;		// times the weight of his car when he runs into another one: it costs speed, not the drive
	bool OldTraffic() { static const bool bOld = FParse::Param(FCommandLine::Get(), TEXT("BakuOldTraffic")); return bOld; }	// for tests: to compare

	/** Where the wheels of each car are, cm: front and rear axle before its middle, radius of the tyre, and how far from the middle line it begins. Measured in art/cars/Cars.glb.
	 *  Then the middle of the driver's head in the measure of the shape, from the cabins in baku-buildings/cars. */
	struct FWheels { const TCHAR* Name; float Front, Rear, Radius, Inside, HeadX, HeadY, HeadZ; };
	constexpr FWheels Wheels[] = {
		{ TEXT("SovietSaloon"), 142.0f, -100.8f, 28.9f, 62.7f, 33.0f, 0.0f, 124.0f },
		{ TEXT("SmallSaloon"), 133.5f, -125.4f, 31.2f, 65.3f, 36.0f, 8.0f, 126.0f },
		{ TEXT("BigSaloon"), 149.0f, -131.0f, 31.7f, 65.8f, 36.0f, 4.0f, 124.0f },
		{ TEXT("Offroader"), 145.5f, -132.8f, 38.5f, 65.3f, 36.0f, 4.0f, 148.0f },
		{ TEXT("SovietSaloonOld"), 141.8f, -100.1f, 28.9f, 62.7f, 33.0f, 0.0f, 124.0f },
		{ TEXT("ModernSaloon"), 141.6f, -134.9f, 32.7f, 68.8f, 36.0f, 8.0f, 127.0f },
		{ TEXT("Crossover"), 137.4f, -129.6f, 35.0f, 68.8f, 36.0f, 6.0f, 143.0f },
		{ TEXT("Van"), 159.3f, -150.0f, 33.5f, 72.3f, 40.0f, 70.0f, 143.0f },
		{ TEXT("LondonTaxi"), 154.5f, -134.5f, 32.5f, 70.3f, -34.0f, 20.0f, 138.0f },
		{ TEXT("CityBus"), 322.8f, -271.7f, 48.0f, 97.0f, 62.0f, 488.0f, 170.0f },
		{ TEXT("BudgetSaloon"), 133.1f, -122.8f, 30.5f, 65.3f, 36.0f, 8.0f, 126.0f },
		{ TEXT("ExecutiveSaloon"), 148.6f, -136.6f, 32.8f, 67.3f, 36.0f, 8.0f, 125.0f },
		{ TEXT("Hatchback"), 128.1f, -129.9f, 31.5f, 67.8f, 36.0f, 8.0f, 128.0f },
		{ TEXT("CityHatch"), 110.9f, -122.9f, 26.5f, 58.3f, 31.0f, 10.0f, 128.0f },
		{ TEXT("SmallCrossover"), 127.9f, -131.0f, 33.2f, 66.3f, 36.0f, 6.0f, 139.0f },
		{ TEXT("BigOffroader"), 150.4f, -134.5f, 39.5f, 68.8f, 36.0f, 6.0f, 153.0f },
		{ TEXT("SovietEstate"), 141.0f, -101.9f, 28.7f, 62.7f, 33.0f, 0.0f, 124.0f },
		{ TEXT("SovietOffroader"), 115.7f, -104.2f, 34.1f, 63.7f, 33.0f, -4.0f, 135.0f },
		{ TEXT("FamilyVan"), 136.0f, -135.6f, 31.8f, 68.3f, 36.0f, 10.0f, 137.0f },
		{ TEXT("DeliveryVan"), 194.5f, -170.5f, 34.8f, 74.3f, 40.0f, 116.0f, 155.0f },
		{ TEXT("Pickup"), 174.5f, -133.5f, 38.3f, 63.8f, 36.0f, 30.0f, 147.0f },
		{ TEXT("SmallLorry"), 196.1f, -127.2f, 35.5f, 66.3f, 38.0f, -24.0f, 148.0f },
		{ TEXT("WhiteTaxi"), 136.0f, -133.9f, 31.2f, 66.8f, 36.0f, 4.0f, 129.0f },
		{ TEXT("PoliceSaloon"), 141.6f, -134.9f, 32.7f, 68.8f, 36.0f, 8.0f, 127.0f },	// on the body of ModernSaloon
		{ TEXT("PoliceCrossover"), 137.4f, -129.6f, 35.0f, 68.8f, 36.0f, 6.0f, 143.0f },
		// The Soviet ones, from soviet.json (dca17a2 of baku-buildings; the four of cars.json above are from there too).
		{ TEXT("FirstSaloon"), 142.1f, -100.4f, 28.8f, 62.7f, 33.0f, 2.0f, 124.3f },
		{ TEXT("BroadSaloon"), 161.4f, -118.6f, 31.9f, 69.3f, 37.0f, 0.0f, 128.5f },
		{ TEXT("CrownSaloon"), 158.4f, -111.4f, 35.0f, 69.3f, 35.0f, -4.0f, 138.3f },
		{ TEXT("NarrowSaloon"), 134.2f, -105.8f, 30.2f, 59.7f, 31.0f, -2.0f, 128.4f },
		{ TEXT("RearMini"), 121.0f, -94.8f, 28.6f, 60.7f, 31.0f, -2.0f, 123.3f },
		{ TEXT("CanvasFour"), 126.2f, -112.0f, 39.1f, 61.4f, 36.0f, -18.0f, 160.0f },
		{ TEXT("ForwardVan"), 111.5f, -118.4f, 37.5f, 61.5f, 42.0f, 100.0f, 166.0f },
		{ TEXT("FarmLorry"), 227.9f, -142.2f, 47.8f, 60.4f, 36.0f, 56.0f, 181.6f },
		// The sports cars, from sports.json.
		{ TEXT("MidWedge"), 127.4f, -134.4f, 32.7f, 66.3f, 36.0f, 8.0f, 98.0f },
		{ TEXT("RearCoupe"), 124.4f, -120.4f, 33.7f, 63.6f, 35.0f, -12.0f, 110.0f },
		{ TEXT("GrandTourer"), 152.4f, -119.4f, 35.0f, 67.4f, 37.0f, -14.0f, 107.0f },
		{ TEXT("WingHyper"), 116.7f, -150.2f, 33.1f, 69.3f, 36.0f, 8.0f, 101.0f },
		{ TEXT("Roadster"), 118.4f, -112.4f, 30.1f, 64.7f, 33.0f, -50.0f, 102.0f },
		{ TEXT("SportSaloon"), 147.4f, -138.1f, 34.7f, 66.5f, 37.0f, 6.0f, 124.0f },
		{ TEXT("HotHatch"), 124.0f, -132.2f, 31.0f, 68.0f, 35.0f, 2.0f, 127.0f },
		{ TEXT("SportUtility"), 149.4f, -151.0f, 39.6f, 68.8f, 39.0f, 2.0f, 145.0f },
	};
	/** The way of a car that drives round something, one step on: it steers no sharper than a car can. */
	void Sway(float& Aside, float& Lean, float To, float Step, bool bGently = false)
	{
		// Round a wreck it goes sharply and slowly, over for a faster one as one does while driving on.
		const float Steep = bGently ? 0.09f : 0.6f, Turn = bGently ? 0.02f : 0.25f;
		Lean += FMath::Clamp(FMath::Clamp((To - Aside) * (bGently ? 0.12f : 0.4f), -Steep, Steep) - Lean, -Turn * Step, Turn * Step);
		Aside += Lean * Step;
		if (To == 0.0f && FMath::Abs(Aside) < 0.02f && FMath::Abs(Lean) < 0.02f) { Aside = Lean = 0.0f; }
	}
	FVector RightOf(const FVector& Way) { return FVector(-Way.Y, Way.X, 0.0); }

	/** The kinds that drive, by the names of art/cars, and what they weigh. Lorries and vans swing out in narrow bends, so they are few by nature. */
	struct FWeight { const TCHAR* Name; float Mass; };
	const FWeight Weights[] = { { TEXT("SovietSaloon"), 1000 }, { TEXT("SovietEstate"), 1050 }, { TEXT("SovietOffroader"), 1200 }, { TEXT("BudgetSaloon"), 1150 }, { TEXT("SmallSaloon"), 1200 }, { TEXT("ModernSaloon"), 1450 },
		{ TEXT("BigSaloon"), 1650 }, { TEXT("ExecutiveSaloon"), 1700 }, { TEXT("Hatchback"), 1200 }, { TEXT("CityHatch"), 900 }, { TEXT("SmallCrossover"), 1350 }, { TEXT("Crossover"), 1600 }, { TEXT("Offroader"), 2000 },
		{ TEXT("BigOffroader"), 2400 }, { TEXT("FamilyVan"), 1700 }, { TEXT("Van"), 1900 }, { TEXT("DeliveryVan"), 2300 }, { TEXT("Pickup"), 2000 }, { TEXT("SmallLorry"), 3000 }, { TEXT("PoliceSaloon"), 1600 }, { TEXT("PoliceCrossover"), 1700 },
		{ TEXT("FirstSaloon"), 955 }, { TEXT("BroadSaloon"), 1420 }, { TEXT("CrownSaloon"), 1460 }, { TEXT("NarrowSaloon"), 1000 }, { TEXT("RearMini"), 790 }, { TEXT("CanvasFour"), 1650 }, { TEXT("ForwardVan"), 1720 }, { TEXT("FarmLorry"), 3250 },
		{ TEXT("MidWedge"), 1420 }, { TEXT("RearCoupe"), 1500 }, { TEXT("GrandTourer"), 1630 }, { TEXT("WingHyper"), 1200 }, { TEXT("Roadster"), 1050 }, { TEXT("SportSaloon"), 1730 }, { TEXT("HotHatch"), 1210 }, { TEXT("SportUtility"), 2200 } };
	/** The road police drives far more than it parks: one car in so many of the traffic is theirs, half of them of either kind. */
	constexpr int32 OnePatrolIn = 70;
	/** Those that only stand at the kerb. */
	const FWeight Standing[] = { { TEXT("LondonTaxi"), 1950 }, { TEXT("WhiteTaxi"), 1300 }, { TEXT("CityBus"), 9000 } };
	float StandingMassOf(const FString& Name) { for (const FWeight& W : Standing) { if (Name.StartsWith(W.Name)) { return W.Mass; } } return 0.0f; }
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
	FParse::Value(FCommandLine::Get(), TEXT("BakuCars="), Most);
	const double Began = FPlatformTime::Seconds();
	for (TActorIterator<ABakuCrowd> It(GetWorld()); It; ++It)
	{
		const UStaticMesh* Mesh = It->Copies->GetStaticMesh();
		const float Drives = Mesh ? MassOf(Mesh->GetName()) : 0.0f, Mass = Mesh && Drives <= 0.0f ? StandingMassOf(Mesh->GetName()) : Drives;
		const UBodySetup* Setup = Mass > 0.0f ? Mesh->GetBodySetup() : nullptr;
		if (!Setup || Setup->AggGeom.BoxElems.IsEmpty() || It->Copies->GetInstanceCount() == 0) { continue; }
		const FKBoxElem& Box = Setup->AggGeom.BoxElems[0];
		const int32 Share = Drives > 0.0f ? It->Copies->GetInstanceCount() : 0;
		Kinds.Add({ *It, FVector(Box.X, Box.Y, Box.Z), Box.Center, Mass, Share });
		Shares += Share;
	}
	const int32 Patrol = Shares / (2 * OnePatrolIn);
	for (FKind& Kind : Kinds)
	{
		if (Kind.Share == 0 || !Kind.Crowd->Copies->GetStaticMesh()->GetName().StartsWith(TEXT("Police"))) { continue; }
		Shares += Patrol - Kind.Share;
		Kind.Share = Patrol;
	}
	// No bus parks in the city, so there is none to copy: one stands deep under the ground for all of them.
	if (UStaticMesh* Shape = FPackageName::DoesPackageExist(TEXT("/Game/City/Kits/Cars/CityBus")) ? LoadObject<UStaticMesh>(nullptr, TEXT("/Game/City/Kits/Cars/CityBus.CityBus")) : nullptr; Shape && Shape->GetBodySetup() && Shape->GetBodySetup()->AggGeom.BoxElems.Num() && !Kinds.ContainsByPredicate([&](const FKind& K) { return K.Crowd->Copies->GetStaticMesh() == Shape; }))
	{
		const FKBoxElem& Box = Shape->GetBodySetup()->AggGeom.BoxElems[0];
		ABakuCrowd* Depot = GetWorld()->SpawnActor<ABakuCrowd>();
		Depot->Copies->SetMobility(EComponentMobility::Movable);
		Depot->Copies->SetStaticMesh(Shape);
		Depot->Copies->AddInstance(FTransform(FVector(0.0, 0.0, -500000.0)));
		Bus = Kinds.Add({ Depot, FVector(Box.X, Box.Y, Box.Z), Box.Center, StandingMassOf(TEXT("CityBus")), 0 });
	}
	if (Kinds.IsEmpty()) { bOn = false; SetComponentTickEnabled(false); return; }
	if (bOn && (!Read() || Shares == 0))
	{
		UE_LOG(LogBakuDrive, Warning, TEXT("Traffic: no lanes or no cars, the streets stay empty"));
		bOn = false;
	}
	Iron = NewObject<UPhysicalMaterial>(this);
	Iron->Friction = 0.55f; Iron->Restitution = 0.05f;
	Iron->bOverrideFrictionCombineMode = true; Iron->FrictionCombineMode = EFrictionCombineMode::Min;
	Iron->bOverrideRestitutionCombineMode = true; Iron->RestitutionCombineMode = EFrictionCombineMode::Min;
	Road = GetWorld()->SpawnActor<AActor>();
	USceneComponent* Root = NewObject<USceneComponent>(Road);
	Road->SetRootComponent(Root); Root->RegisterComponent();
	int32 Thrown = 5;		// -BakuDice=<n>: another evening on the same streets
	FParse::Value(FCommandLine::Get(), TEXT("BakuDice="), Thrown);
	Dice.Initialize(FApp::IsUnattended() ? Thrown : FMath::Rand());
	Again();
	UE_LOG(LogBakuDrive, Log, TEXT("Traffic: %d lanes, %d turns, %d kinds of cars, %d on the road, ready in %.0f ms"), Lanes, Paths.Num() - Lanes, Kinds.Num(), Cars.Num(), (FPlatformTime::Seconds() - Began) * 1000.0);
}

void UBakuTraffic::Again()
{
	while (Cars.Num()) { Remove(Cars.Num() - 1); }
	for (int32 i = 0; bOn && i < 400 && Cars.Num() < Most; i++) { Add(true); }
}

void UBakuTraffic::Clear(const FVector& At, double Far)
{
	for (int32 i = Cars.Num() - 1; i >= 0; i--) { if (FVector::Dist2D(Cars[i].Body->GetComponentLocation(), At) < (Cars[i].bLeft ? FMath::Min(Far, 700.0) : Far)) { Remove(i); } }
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
	while (Far < Sight(Paths[Car.Route[0]].Speed * Car.Taste) + 10.0f && Car.Route.Num() < 24)
	{
		const FPath& Last = Paths[Car.Route.Last()];
		if (!Last.Nexts) { return; }
		// A bus does not turn into a small street as long as a big one goes on.
		bool bBig = false;
		// A turn has the rank of the street it comes from, so the street behind the turn counts.
		const auto Leads = [&](int32 i) { const FPath& Turn = Paths[Nexts[Last.FirstNext + i].Key]; return Turn.Nexts == 1 ? Paths[Nexts[Turn.FirstNext].Key].Rank : Turn.Rank; };
		if (Bus != INDEX_NONE && Car.Look.Kind == Bus) { for (int32 i = 0; i < Last.Nexts; i++) { bBig |= Leads(i) >= BusRank; } }
		const auto Wants = [&](int32 i) { return bBig && Leads(i) < BusRank ? 0.0f : Nexts[Last.FirstNext + i].Value; };
		float All = 0.0f;
		for (int32 i = 0; i < Last.Nexts; i++) { All += Wants(i); }
		float Pick = Dice.FRand() * All;
		int32 k = 0;
		while (k + 1 < Last.Nexts && (Pick > Wants(k) || Wants(k) <= 0.0f)) { Pick -= Wants(k); k++; }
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
	if (Car.V < 9.0f && CutsIn(Car, Car.Route[At])) { Tell(TEXT("the player comes fast"), Me); return false; }
	for (int32 j = 0; j < Cars.Num(); j++)
	{
		const FCar& Other = Cars[j];
		if (j == Me || Other.bHit || Other.bActs) { continue; }
		// Somebody is on it, or his rear still is. When both have stood for long, each may wait for the other: then who has room to pass him does, his eyes tell him (Want).
		const bool bTired = Car.Waits > 7.0f + 0.4f * (Me % 5);
		if (Bad.Contains(Other.Route[0]) || (Other.Past != INDEX_NONE && Other.S < Other.Long * 0.5f + 0.8f && Bad.Contains(Other.Past))) { if (bTired && Other.V < 0.3f && Other.Waits > (Car.Waits > 20.0f ? 0.5f : 4.0f)) { continue; } Tell(TEXT("is on it"), j); return false; }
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

void UBakuTraffic::Noses(const FVector& Eye, double Room, TArray<TPair<FVector, FVector>>& Out) const
{
	for (const FCar& Car : Cars)
	{
		if (!Car.Body || Car.bHit || Car.bDark) { continue; }
		const FVector At = Car.Body->GetComponentLocation(), Way = Car.Body->GetForwardVector();
		if (FVector::DistSquared(At, Eye) < Room * Room) { Out.Emplace(At + Way * Car.Half.X, Way - FVector(0.0, 0.0, 0.06)); }
	}
}

bool UBakuTraffic::Stands(const FVector& At, double Room, bool bDrives) const
{
	for (const FCar& Car : Cars)
	{
		if (bDrives && Car.V < 0.5f) { continue; }
		const FVector In = Car.Body->GetComponentTransform().InverseTransformPositionNoScale(At);
		if (FMath::Abs(In.X) < Car.Half.X + Room && FMath::Abs(In.Y) < Car.Half.Y + Room && FMath::Abs(In.Z) < 250.0) { return true; }
	}
	return false;
}

bool UBakuTraffic::MayCross(int32 Which, const FVector& A, const FVector& B, float Time) const
{
	if (!bOn) { return true; }
	const FVector Mid = (A + B) * 0.5;
	const double Half = FVector::Dist2D(A, B) * 0.5;
	const TArray<int32>* Known = LightsAt.Find(Which);
	if (!Known)
	{
		TArray<int32> Found;
		for (int32 i = 0; i < Paths.Num(); i++)
		{
			if (Paths[i].Wait < 0.0f || FVector::DistSquared2D(FVector(Points[Paths[i].First + Paths[i].Num - 1]), Mid) > FMath::Square(Half + 3000.0)) { continue; }
			FVector Way;
			const FVector To = Mid - On(i, Paths[i].Wait, &Way);
			if ((To | Way) > -100.0 && (To | Way) < 1100.0 && FMath::Abs(To.X * Way.Y - To.Y * Way.X) < Half + 100.0 && FMath::Abs(To.Z) < 300.0) { Found.Add(i); }
		}
		Known = &LightsAt.Add(Which, MoveTemp(Found));
	}
	for (const int32 i : *Known)
	{
		const float Part = float(FMath::Frac(GetWorld()->GetTimeSeconds() / Round + Paths[i].Shift));
		if (Shows(Paths[i]) != 0 || (1.0f - Part) * Round < Time * 0.8f) { return false; }
	}
	const FVector A0(A.X, A.Y, 0.0), B0(B.X, B.Y, 0.0);
	for (const FCar& Car : Cars)
	{
		const FVector At = Car.Body->GetComponentLocation();
		// So far it still comes when its driver brakes at his ease; one that stands sees him and stays.
		const float Stop = Car.bHit || Car.V < 0.4f ? 0.0f : Car.V * Car.V / (2.0f * Brake) + Car.V * 0.8f + 1.5f;
		if (Car.bParked || FVector::DistSquared2D(At, Mid) > FMath::Square(Half + 100.0 * FMath::Max(Stop + Car.Long + 2.0f, 30.0f)) || FMath::Abs(At.Z - Mid.Z) > 400.0) { continue; }
		const FVector Nose = Car.Body->GetForwardVector();
		for (float D = -Car.Long * 0.5f; D < Car.Long * 0.5f + Stop; D += 1.0f)
		{
			const FVector P = Car.bHit || Car.bActs || D < Car.Long * 0.5f ? At + Nose * (D * 100.0) : Ahead(Car, D);
			if (FMath::PointDistToSegment(FVector(P.X, P.Y, 0.0), A0, B0) < 130.0) { return false; }
		}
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
	for (int32 r = 0; r < Car.Route.Num() && Far < Sight(V); r++)
	{
		const int32 Path = Car.Route[r];
		for (int32 j = 0; j < Cars.Num(); j++)
		{
			const FCar& Other = Cars[j];
			if (j == Me || Other.bHit || Other.bActs || Other.Route[0] != Path || (r == 0 && (Other.S < Car.S || (Other.S == Car.S && j < Me)))) { continue; }
			Before(Far + Other.S - (Car.Long + Other.Long) * 0.5f, Other.V, TEXT("behind"), j);
		}
		const FPath& Here = Paths[Path];
		if (const float Line = Far + Here.Wait - Car.Long * 0.5f; Red(Here, Line, V)) { Before(Line - 0.4f, 0.0f, TEXT("red light")); }
		if (r > 0)
		{
			const float Top = Paths[Path].Speed * (Path >= Lanes ? 1.0f : Car.Taste);
			Speed = FMath::Min(Speed, FMath::Sqrt(Top * Top + 2.0f * Eases * FMath::Max(Far, 0.0f)));
			if (Path >= Lanes && Far > 0.0f && Far < Stop + 9.0f && !Free(Me, r, Far)) { Before(Far - Car.Long * 0.5f + 0.4f, 0.0f); break; }
		}
		Far += LongOf(Path);
	}
	// Bends of the street itself.
	for (float D = 5.0f; D < FMath::Max(Sight(V) - 25.0f, 25.0f); D += D < 10.0f ? 8.0f : 11.0f)
	{
		FVector A, B;
		Ahead(Car, D - 4.0f, &A); Ahead(Car, D + 4.0f, &B);
		const float Turned = FMath::Acos(FMath::Clamp(float(A | B), -1.0f, 1.0f));
		if (Turned > 0.08f) { Speed = FMath::Min(Speed, FMath::Sqrt(Bends * 8.0f / Turned + 2.0f * Eases * FMath::Max(D - 4.0f, 0.0f))); }
	}
	// While it drives round something: how far beside its lane it will be after so many metres.
	float Swayed[56] = {};
	const bool bSways = Car.AsideTo != 0.0f || Car.Aside != 0.0f;
	if (bSways) { float Aside = Car.Aside, Lean = Car.Lean; for (float& B : Swayed) { B = Aside; Sway(Aside, Lean, Car.AsideTo, 1.0f, Car.bMakesWay); } if (!Car.bMakesWay) { Speed = FMath::Min(Speed, 5.0f); } }
	// The player, and cars that were knocked off their lane: whatever stands in the way. `Room` to keep before it, so that one can steer round it later.
	auto Look = [&](const FVector& At, const FVector& Nose, double Long, double Wide, const FVector& Moves, float Room = 0.0f, int32 Who = 0, int32 Number = INDEX_NONE)
	{
		const FVector Mine = Car.Body->GetComponentLocation();
		if (FVector::DistSquared2D(At, Mine) > FMath::Square(100.0 * FMath::Max(Stop + 20.0f, 55.0f)) || FMath::Abs(At.Z - Mine.Z) > 400.0) { return; }
		for (float D = 1.0f; D < FMath::Min(Stop + 14.0f, 170.0f); D += 1.0f)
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
				Before(Far_, FMath::Max(float(Moves | Way) / 100.0f, 0.0f), Who == 1 ? TEXT("the player") : Who == 2 ? TEXT("a wreck") : Who == 3 ? TEXT("somebody") : TEXT("sees"), Number);
				return;
			}
		}
	};
	const USkeletalMeshComponent* His_ = CastChecked<ABakuDrivePawn>(GetOwner())->GetMesh();
	Look(His_->GetComponentLocation(), His_->GetForwardVector().GetSafeNormal2D(), 225.0, 95.0, His_->GetPhysicsLinearVelocity(), His_->GetPhysicsLinearVelocity().SizeSquared() < 10000.0 ? 6.0f : 0.0f, 1);
	// The motorcycle, ridden or not.
	const ABakuBike* Bike = CastChecked<ABakuDrivePawn>(GetOwner())->GetBike();
	if (Bike) { const FTransform Its = Bike->Stands(); Look(Its.GetLocation(), Its.GetUnitAxis(EAxis::X), 112.0, 42.0, Bike->GetVelocity(), Bike->GetVelocity().SizeSquared() < 10000.0 ? 4.0f : 0.0f, 1); }
	if (const AActor* Foot = Player(); Foot != GetOwner() && Foot != Bike) { Look(Foot->GetActorLocation(), Foot->GetActorForwardVector(), 45.0, 45.0, FVector::ZeroVector, 1.5f, 1); }
	for (int32 j = 0; j < Cars.Num(); j++)
	{
		if (Cars[j].bHit) { Look(Cars[j].Body->GetComponentLocation(), Cars[j].Body->GetForwardVector().GetSafeNormal2D(), Cars[j].Half.X, Cars[j].Half.Y, Cars[j].Moves, Cars[j].Moves.SizeSquared() < 10000.0 ? 6.0f : 0.0f, 2); }
	}
	// Whoever walks over the street: he and the two steps he takes next.
	if (const UBakuPeople* People = CastChecked<ABakuDrivePawn>(GetOwner())->GetPeople())
	{
		for (int32 j = 0; j < People->OnTheStreet().Num(); j++)
		{
			// Who lets a car pass is only where he stands.
			const UBakuPeople::FOver& One = People->OnTheStreet()[j];
			if (One.Way.IsZero()) { Look(One.At, Car.Body->GetForwardVector().GetSafeNormal2D(), 30.0, 30.0, FVector::ZeroVector, 0.5f, 3, -100 - j); }
			else { Look(One.At + One.Way * 80.0, One.Way, 125.0, 45.0, FVector::ZeroVector, 1.2f, 3, -100 - j); }
		}
	}
	// Where lanes join, part or run beside each other: whoever goes about the same way and is further on goes first.
	const FVector Mine = Car.Body->GetComponentLocation(), Nose = Car.Body->GetForwardVector();
	for (int32 j = 0; j < Cars.Num(); j++)
	{
		const FCar& Other = Cars[j];
		if (j == Me || Other.bHit || (!Other.bActs && Other.Route[0] == Car.Route[0])) { continue; }          // a car of a film has no lane: it is only seen
		const FVector To = Other.Body->GetComponentLocation() - Mine;
		if (To.SizeSquared2D() > FMath::Square((Stop + 18.0) * 100.0) || (To | Nose) <= 0.0) { continue; }
		const FVector Theirs = Other.Body->GetForwardVector();
		// Who is beside his lane to pass something, and who stands across a crossing for long, is in the way of everybody.
		const bool bOdd = Other.bActs || (FMath::Abs(Other.Aside) > 0.7f && !Other.bMakesWay) || (Other.V < 0.3f && Car.Waits > 4.0f) || (Other.V < 0.3f && Car.Route[0] >= Lanes);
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
	// The front wheels look along the lane where they are, as they would have to.
	Car.Steers = FMath::Clamp(FMath::DegreesToRadians(float(FMath::FindDeltaAngleDegrees(Turned.Yaw, FMath::RadiansToDegrees(FMath::Atan2(Ways[0].Y, Ways[0].X))))) + Car.Lean * 0.7f, -0.5f, 0.5f);
	const FVector At = (Ends[0] + Ends[1]) * 0.5 + Turned.RotateVector(FVector(0, 0, Car.Half.Z + 2.0));
	Car.Body->SetWorldLocationAndRotation(At, Turned, false, nullptr, Delta > 0.0f ? ETeleportType::None : ETeleportType::ResetPhysics);
	Car.Moves = Turned.Vector() * Car.V * 100.0;
}

UBakuTraffic::FLook UBakuTraffic::LookOf(int32 Kind, int32 Model) const
{
	const UInstancedStaticMeshComponent* From = Kinds[Kind].Crowd->Copies;
	const int32 Numbers = From->NumCustomDataFloats;
	FLook Look;
	Look.Kind = Kind;
	if (Numbers > 0 && From->PerInstanceSMCustomData.IsValidIndex((Model + 1) * Numbers - 1)) { Look.Paint.Append(&From->PerInstanceSMCustomData[Model * Numbers], Numbers); }
	return Look;
}

UBakuTraffic::FLook UBakuTraffic::LookNamed(const FString& Name, int32 Model) const
{
	for (int32 k = 0; k < Kinds.Num(); k++) { if (FLook Look = LookOf(k, Model); NameOf(Look) == Name) { return Look; } }
	return FLook();
}

int32 UBakuTraffic::BusOn(const FCar& Car) const { return Bus == INDEX_NONE || Car.Look.Kind != Bus || !Car.Route.Num() ? 0 : Paths[Car.Route[0]].Rank >= BusRank ? 2 : 1; }

FString UBakuTraffic::NameOf(const FLook& Look) const { return Kinds.IsValidIndex(Look.Kind) ? Kinds[Look.Kind].Crowd->Copies->GetStaticMesh()->GetName() : TEXT("OwnCar"); }

bool UBakuTraffic::AxlesOf(const FString& Name, FVector& FrontRearRadius)
{
	const FWheels* W = Algo::FindByPredicate(Wheels, [&](const FWheels& One) { return Name == One.Name; });
	if (W) { FrontRearRadius = FVector(W->Front, W->Rear, W->Radius); }
	return W != nullptr;
}

UMeshComponent* UBakuTraffic::Dress(AActor* Of, const FLook& Look, bool bRolls) const
{
	if (!Kinds.IsValidIndex(Look.Kind))
	{
		// The sports car: its body, its glass and four wheels, as they sit on its unseen bones.
		const USkeletalMeshComponent* Own = CastChecked<ABakuDrivePawn>(GetOwner())->GetMesh();
		TArray<USceneComponent*> Parts;
		Own->GetChildrenComponents(true, Parts);
		UStaticMeshComponent* Whole = nullptr;
		for (int32 Pass = 0; Pass < 2; Pass++)
		{
			for (const USceneComponent* Part : Parts)
			{
				const UStaticMeshComponent* From = Part->GetClass() == UStaticMeshComponent::StaticClass() ? CastChecked<UStaticMeshComponent>(Part) : nullptr;
				// Its lamps (BakuNight) are looked after on the car he drives only: on one left behind they would burn for ever.
				if (!From || !From->GetStaticMesh() || From->ComponentHasTag(TEXT("Lamp")) || (From->GetName() == TEXT("Chassis_Main")) != (Pass == 0)) { continue; }
				UStaticMeshComponent* Copy = NewObject<UStaticMeshComponent>(Of);
				Copy->SetStaticMesh(From->GetStaticMesh());
				for (int32 m = 0; m < From->GetNumMaterials(); m++) { Copy->SetMaterial(m, From->GetMaterial(m)); }
				Copy->SetCollisionEnabled(ECollisionEnabled::NoCollision);
				Copy->SetCanEverAffectNavigation(false);
				if (Pass == 0) { Whole = Copy; continue; }
				if (!Whole) { break; }
				Copy->SetupAttachment(Whole);
				Copy->SetRelativeTransform(From->GetComponentTransform().GetRelativeTransform(Own->GetComponentTransform()));
				Copy->RegisterComponent();
			}
		}
		return Whole ? Whole : NewObject<UStaticMeshComponent>(Of);
	}
	// One copy of the parked shape, in the paint of one of them.
	const UInstancedStaticMeshComponent* From = Kinds[Look.Kind].Crowd->Copies;
	UInstancedStaticMeshComponent* Shape = NewObject<UInstancedStaticMeshComponent>(Of);
	Shape->SetStaticMesh(From->GetStaticMesh());
	for (int32 m = 0; m < From->GetNumMaterials(); m++) { Shape->SetMaterial(m, From->GetMaterial(m)); }
	const FString Name = From->GetStaticMesh()->GetName();
	if (const FWheels* W = Algo::FindByPredicate(Wheels, [&](const FWheels& One) { return Name == One.Name; }); W && Moving && bRolls)
	{
		if (const int32 Slot = Shape->GetMaterialIndex(TEXT("Fittings")); Slot != INDEX_NONE) { Shape->SetMaterial(Slot, Moving); }
		Shape->SetCustomPrimitiveDataVector4(0, FVector4(0.0f, W->Front, W->Rear, W->Radius));
		Shape->SetCustomPrimitiveDataVector4(4, FVector4(W->Inside, 0.0f, 0.0f, 0.0f));
	}
	Shape->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Shape->SetCanEverAffectNavigation(false);
	Shape->SetNumCustomDataFloats(Look.Paint.Num());
	Shape->AddInstance(FTransform::Identity);
	if (Look.Paint.Num()) { Shape->SetCustomData(0, Look.Paint, false); }
	return Shape;
}

void UBakuTraffic::Seat(UMeshComponent* Shape, const FString& Name, bool bSits, float Pick)
{
	const FWheels* W = bSits ? Algo::FindByPredicate(Wheels, [&](const FWheels& One) { return Name == One.Name; }) : nullptr;
	Shape->SetCustomPrimitiveDataVector4(7, W ? FVector4(W->HeadX, W->HeadY, W->HeadZ, Pick) : FVector4(0.0f, 0.0f, 0.0f, 0.0f));
}

void UBakuTraffic::Build(FCar& Car, const FLook& Look, const FTransform* Stood)
{
	const FKind* Kind = Kinds.IsValidIndex(Look.Kind) ? &Kinds[Look.Kind] : nullptr;
	const FVector Whole = Kind ? Kind->Size : FVector(440.0, 186.0, 122.0);	// without a kind it is the player's own car
	const bool bAlongY = Whole.Y >= Whole.X;
	const FQuat Turn = FRotator(0.0, bAlongY ? -90.0 : 0.0, 0.0).Quaternion();
	const FVector Size = Whole * (Stood ? Stood->GetScale3D().GetAbs() : FVector::OneVector);
	Car.Half = FVector(FMath::Max(Size.X, Size.Y), FMath::Min(Size.X, Size.Y), Size.Z) * 0.5;
	Car.Long = Car.Half.X / 50.0f;
	Car.Mass = Kind ? Kind->Mass : 1500.0f;
	Car.Look = Look;
	Car.Who = ++LastWho;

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
	if (Stood) { Body->SetWorldLocationAndRotation(Stood->TransformPosition(Kind ? Kind->Middle : FVector(0.0, 0.0, Car.Half.Z)), Stood->GetRotation() * Turn.Inverse()); }
	Body->RegisterComponent();
	Car.Body = Body;

	UMeshComponent* Shape = Dress(Road, Look, !Stood);
	// For pictures: `-BakuDentAll=14` lets every car of the street come from a crash at so many m/s.
	static const float Crashed = [] { float Hard = 0.0f; FParse::Value(FCommandLine::Get(), TEXT("BakuDentAll="), Hard); return Hard; }();
	TArray<FVector4f> Marks = Look.Dents;
	if (Crashed > 0.0f && Kind)
	{
		const FBox Box = Kind->Crowd->Copies->GetStaticMesh()->GetBoundingBox();
		BakuDents::Add(Marks, FVector(FMath::FRandRange(-70.0, 70.0), Box.Max.Y, 50.0), FVector(FMath::FRandRange(-0.3, 0.3), -1.0, 0.0), BakuDents::Depth(Crashed, BakuDents::EWide::Car), BakuDents::EWide::Car, true);
		BakuDents::Add(Marks, FVector(Box.Max.X, FMath::FRandRange(-100.0, 100.0), 50.0), FVector(-1.0, 0.0, 0.0), BakuDents::Depth(Crashed, BakuDents::EWide::Post), BakuDents::EWide::Post, true);
	}
	if (Marks.Num()) { BakuDents::Show(Shape, Marks); }
	Shape->SetupAttachment(Body);
	if (Stood) { Shape->SetRelativeTransform(Stood->GetRelativeTransform(Body->GetComponentTransform())); }
	else { Shape->SetRelativeLocationAndRotation(FVector(0, 0, -Car.Half.Z - 2.0), Turn); }
	if (FVector Axles; !Stood && Kind && Moving && AxlesOf(NameOf(Look), Axles)) { Car.Tyre = Axles.Z; Seat(Shape, NameOf(Look), true, Dice.FRand()); }
	Shape->RegisterComponent();
	Car.Shape = Shape;
}

bool UBakuTraffic::Parks(const UPrimitiveComponent* What) const { return What && Kinds.ContainsByPredicate([&](const FKind& K) { return K.Crowd->Copies.Get() == What; }); }

UPrimitiveComponent* UBakuTraffic::Unpark(const UPrimitiveComponent* Theirs, int32 Item, const FVector& Where)
{
	const FKind* Kind = Kinds.FindByPredicate([&](const FKind& K) { return K.Crowd->Copies.Get() == Theirs; });
	if (!Kind || !Road) { return nullptr; }
	UInstancedStaticMeshComponent* Copies = Kind->Crowd->Copies;
	FTransform Stood;
	// How far this spot is from the sheet metal of a copy, cm.
	const auto Off = [&](int32 Copy)
	{
		if (!Copies->GetInstanceTransform(Copy, Stood, true) || Stood.GetScale3D().IsNearlyZero()) { return 1.0e9; }
		const FVector In = (Stood.InverseTransformPosition(Where) - Kind->Middle).GetAbs() - Kind->Size * 0.5;
		return FMath::Max3(In.X, In.Y, In.Z);
	};
	int32 Copy = Item;
	double Best = Copies->IsValidInstance(Item) ? Off(Item) : 1.0e9;
	if (Best > 40.0) { for (const int32 Other : Copies->GetInstancesOverlappingSphere(Where, 100.0f)) { if (const double Far = Off(Other); Far < Best) { Best = Far; Copy = Other; } } }
	if (Best > 80.0) { return nullptr; }
	Off(Copy);
	FCar& Car = Cars.AddDefaulted_GetRef();
	Car.bParked = true;
	Build(Car, LookOf(int32(Kind - Kinds.GetData()), Copy), &Stood);
	Spaces.Add({ Kind->Crowd, Copy, Stood });
	Copies->UpdateInstanceTransform(Copy, FTransform(Stood.GetRotation(), Stood.GetLocation(), FVector::ZeroVector), true, false, true);
	Unparked++;
	return Car.Body;
}

const AActor* UBakuTraffic::Player() const { return CastChecked<ABakuDrivePawn>(GetOwner())->Here(); }

double UBakuTraffic::ToSide(const FTransform& Stands, const FVector& Half, const FVector& At)
{
	const FVector In = Stands.InverseTransformPositionNoScale(At);
	if (In.Z < -150.0 || In.Z > 300.0) { return 1.0e9; }
	return FVector2D(FMath::Max(FMath::Abs(In.X) - Half.X, 0.0), FMath::Max(FMath::Abs(In.Y) - Half.Y, 0.0)).Size();
}

bool UBakuTraffic::Nearest(const FVector& At, double Far, FFound& Found, const FVector& Sees) const
{
	Found = FFound();
	double Best = 1.0e9;
	const auto Better = [&](const FTransform& Stands, const FVector& Half, double& Off)
	{
		Off = ToSide(Stands, Half, At);
		if (Off > Far) { return false; }
		const double Rank = Off - 90.0 * ((Stands.GetLocation() - At).GetSafeNormal2D() | Sees.GetSafeNormal2D());
		if (Rank >= Best) { return false; }
		Best = Rank;
		return true;
	};
	double Off = 0.0;
	for (const FCar& Car : Cars)
	{
		if (Car.Moves.SizeSquared() > 10000.0 || Car.Body->GetUpVector().Z < 0.7) { continue; }
		// Of the driven ones only those whose shape can roll under the player.
		if (!Car.bParked && (!Kinds.IsValidIndex(Car.Look.Kind) || !Algo::FindByPredicate(Wheels, [&](const FWheels& One) { return NameOf(Car.Look) == One.Name; }))) { continue; }
		const FTransform Stands(Car.Body->GetComponentQuat(), Car.Body->GetComponentLocation() - Car.Body->GetUpVector() * Car.Half.Z);
		if ((Car.Look.Kind == INDEX_NONE || FMath::IsWithin(Car.Long, 3.3f, 5.4f)) && Better(Stands, Car.Half, Off)) { Found = { Car.Look.Kind, INDEX_NONE, Car.Who, Stands, Car.Half, Off, !Car.bParked }; }
	}
	for (int32 k = 0; k < Kinds.Num(); k++)
	{
		const FKind& Kind = Kinds[k];
		const bool bAlongY = Kind.Size.Y >= Kind.Size.X;
		// A bus or a lorry does not fit the wheels the player drives on.
		if (!FMath::IsWithin(Kind.Size.GetMax(), 330.0, 540.0) || !Algo::FindByPredicate(Wheels, [&](const FWheels& One) { return Kind.Crowd->Copies->GetStaticMesh()->GetName() == One.Name; })) { continue; }
		for (const int32 Copy : Kind.Crowd->Copies->GetInstancesOverlappingSphere(At, float(Far + 60.0)))
		{
			FTransform Stood;
			if (!Kind.Crowd->Copies->GetInstanceTransform(Copy, Stood, true) || Stood.GetScale3D().IsNearlyZero()) { continue; }
			const FVector Half = FVector(Kind.Size.GetMax(), FMath::Min(Kind.Size.X, Kind.Size.Y), Kind.Size.Z) * 0.5;
			const FTransform Stands(Stood.GetRotation() * FRotator(0.0, bAlongY ? 90.0 : 0.0, 0.0).Quaternion(), Stood.TransformPosition(Kind.Middle - FVector(0.0, 0.0, Kind.Size.Z * 0.5)));
			if (Better(Stands, Half, Off)) { Found = { k, Copy, 0, Stands, Half, Off }; }
		}
	}
	return Found.Copy != INDEX_NONE || Found.Who != 0;
}

UBakuTraffic::FLook UBakuTraffic::Take(const FFound& Found)
{
	if (Found.Who)
	{
		const int32 i = Cars.IndexOfByPredicate([&](const FCar& Car) { return Car.Who == Found.Who; });
		if (i == INDEX_NONE) { return FLook(); }
		const FLook Look = Cars[i].Look;
		if (Look.Kind == INDEX_NONE) { bOwnLeft = false; }
		Remove(i);
		return Look;
	}
	UInstancedStaticMeshComponent* Copies = Kinds[Found.Kind].Crowd->Copies;
	const FLook Look = LookOf(Found.Kind, Found.Copy);
	FTransform Stood;
	Copies->GetInstanceTransform(Found.Copy, Stood, true);
	Spaces.Add({ Kinds[Found.Kind].Crowd, Found.Copy, Stood });
	Copies->UpdateInstanceTransform(Found.Copy, FTransform(Stood.GetRotation(), Stood.GetLocation(), FVector::ZeroVector), true, false, true);
	return Look;
}

void UBakuTraffic::Leave(const FLook& Look, const FTransform& Stands)
{
	if (!Road) { return; }
	const bool bOwn = !Kinds.IsValidIndex(Look.Kind);
	if (bOwn) { bOwnLeft = true; OwnStands = Stands; OwnDents = Look.Dents; }
	FCar& Car = Cars.AddDefaulted_GetRef();
	Build(Car, Look, nullptr);
	if (bOwn)
	{
		// Its shape has its nose along x already; its zero is on the ground, as far as the springs let it down.
		Car.Shape->SetRelativeLocationAndRotation(FVector(0.0, 0.0, -Car.Half.Z - CastChecked<ABakuDrivePawn>(GetOwner())->GetBody()->GroundOfOwn()), FQuat::Identity);
	}
	Seat(Car.Shape, NameOf(Look), false);
	Car.Body->SetWorldLocationAndRotation(Stands.TransformPosition(FVector(0.0, 0.0, Car.Half.Z + 2.0)), Stands.GetRotation(), false, nullptr, ETeleportType::TeleportPhysics);
	Car.bParked = Car.bLeft = true;
	Unbolt(Car);
}

uint32 UBakuTraffic::Cast(const FString& Name, int32 Model, const TArray<FHurt>& Hurts, bool bDriven, bool bLamps)
{
	FLook Look = LookNamed(Name, Model);
	if (!Road || Look.Kind == INDEX_NONE) { return 0; }
	const FBox Box = Kinds[Look.Kind].Crowd->Copies->GetStaticMesh()->GetBoundingBox();
	const bool bAlongY = Box.GetSize().Y >= Box.GetSize().X;
	const FQuat Turn = FRotator(0.0, bAlongY ? -90.0 : 0.0, 0.0).Quaternion().Inverse();
	for (const FHurt& One : Hurts) { BakuDents::Add(Look.Dents, Turn.RotateVector(One.At * 100.0), Turn.RotateVector(FRotator(0.0, One.Way, 0.0).Vector()), One.Deep, BakuDents::EWide(One.Wide), bAlongY); }
	FCar& Car = Cars.AddDefaulted_GetRef();
	Build(Car, Look, nullptr);
	Car.bActs = true; Car.bDark = !bDriven || !bLamps;
	if (!bDriven) { Seat(Car.Shape, NameOf(Look), false); }
	return Car.Who;
}

bool UBakuTraffic::Act(uint32 Who, const FVector& At, float Yaw, float Roll, float Pitch, float V, float Stops, float Steers, float Delta, FVector* Foot)
{
	FCar* Car = Cars.FindByPredicate([Who](const FCar& One) { return One.Who == Who; });
	if (!Car || Car->bHit) { return false; }
	const float Axle = Car->Long * 0.3f;
	const FVector Nose = FRotator(0.0, Yaw, 0.0).Vector();
	FVector Ends[2] = { At + Nose * (Axle * 100.0), At - Nose * (Axle * 100.0) };
	FCollisionQueryParams Rule(NAME_None, true, Road);
	Rule.AddIgnoredActor(GetOwner());
	for (int32 i = 0; i < 2; i++)
	{
		for (int32 k = 0; k < 4; k++)
		{
			FHitResult Hit;
			if (!GetWorld()->LineTraceSingleByChannel(Hit, Ends[i] + FVector(0, 0, 160), Ends[i] - FVector(0, 0, 300), ECC_Visibility, Rule)) { break; }
			if (Hit.GetActor() && Hit.GetActor()->IsA<ABakuCrowd>()) { Rule.AddIgnoredActor(Hit.GetActor()); continue; }
			// At once, not softly: over a hump it would come after the street and be seen in the air.
			if (Hit.ImpactNormal.Z > 0.7) { Car->Lift[i] = Hit.ImpactPoint.Z - Ends[i].Z; }
			break;
		}
		Ends[i].Z += Car->Lift[i];
	}
	const FVector Along = Ends[0] - Ends[1];
	const FRotator Turned(FMath::RadiansToDegrees(FMath::Atan2(Along.Z, Along.Size2D())) + Pitch, Yaw, Roll);
	const FVector Was = Car->Body->GetComponentLocation(), Middle = (Ends[0] + Ends[1]) * 0.5;
	if (Foot) { *Foot = Middle; }
	// On its side it lies as high as it is wide, without the mirrors (18 cm).
	const double Tilt = FMath::DegreesToRadians(Roll);
	const FVector Now = FMath::Abs(Roll) > 20.0f ? Middle + FVector(0, 0, Car->Half.Z * FMath::Abs(FMath::Cos(Tilt)) + (Car->Half.Y - 18.0) * FMath::Abs(FMath::Sin(Tilt))) : Middle + Turned.RotateVector(FVector(0, 0, Car->Half.Z + 2.0));
	Car->Body->SetWorldLocationAndRotation(Now, Turned, false, nullptr, Delta > 0.0f ? ETeleportType::None : ETeleportType::ResetPhysics);
	Car->Moves = Delta > 0.0f ? (Now - Was) / Delta : FVector::ZeroVector;
	Car->V = V; Car->Stops = Stops; Car->Steers = Steers;
	if (Car->Tyre > 0.0f)
	{
		Car->Turned = FMath::Fmod(Car->Turned + V * Delta * 100.0f / Car->Tyre, UE_TWO_PI);
		Car->Shape->SetCustomPrimitiveDataFloat(0, Car->Turned); Car->Shape->SetCustomPrimitiveDataFloat(5, Car->bDark ? 0.0f : FMath::Max(Stops, 0.14f * UBakuNight::In(GetWorld()))); Car->Shape->SetCustomPrimitiveDataFloat(6, Steers);
	}
	return true;
}

void UBakuTraffic::Fling(uint32 Who, const FVector& Moves, const FVector& Spin)
{
	FCar* Car = Cars.FindByPredicate([Who](const FCar& One) { return One.Who == Who; });
	if (!Car || Car->bHit) { return; }
	Unbolt(*Car);
	Car->Moves = Moves;
	Car->Body->SetPhysicsLinearVelocity(Moves);
	Car->Body->SetPhysicsAngularVelocityInDegrees(Spin);
}

FVector2D UBakuTraffic::Over(uint32 Who) const
{
	const FCar* Car = Cars.FindByPredicate([Who](const FCar& One) { return One.Who == Who; });
	FVector2D Gaps(1e9, -1e9);
	if (!Car) { return FVector2D::ZeroVector; }
	FCollisionQueryParams Rule(NAME_None, false, Road);
	Rule.AddIgnoredActor(GetOwner());
	for (int32 i = 0; i < 4; i++)
	{
		const FVector Wheel = Car->Body->GetComponentTransform().TransformPositionNoScale(FVector((i & 1 ? 30.0 : -30.0) * Car->Long, (i & 2 ? 0.7 : -0.7) * Car->Half.Y, -Car->Half.Z - 2.0));
		FHitResult Hit;
		if (!GetWorld()->LineTraceSingleByChannel(Hit, Wheel + FVector(0, 0, 100), Wheel - FVector(0, 0, 300), ECC_WorldStatic, Rule)) { continue; }
		Gaps.X = FMath::Min(Gaps.X, Wheel.Z - Hit.ImpactPoint.Z); Gaps.Y = FMath::Max(Gaps.Y, Wheel.Z - Hit.ImpactPoint.Z);
	}
	return Gaps.Y < Gaps.X ? FVector2D::ZeroVector : Gaps;
}

FVector UBakuTraffic::Where(uint32 Who, const FVector& Spot) const
{
	const FCar* Car = Cars.FindByPredicate([Who](const FCar& One) { return One.Who == Who; });
	return Car ? Car->Body->GetComponentTransform().TransformPositionNoScale(Spot) : FVector::ZeroVector;
}

bool UBakuTraffic::Add(bool bFirst)
{
	const FVector Me = Player()->GetActorLocation(), Goes = Player()->GetVelocity();
	const FVector Middle = Me + Goes.GetClampedToMaxSize2D(3000.0) * 3.0;	// more of them where the player is going
	const FIntPoint Here(FMath::FloorToInt32(Middle.X / Square) + Dice.RandRange(-4, 4), FMath::FloorToInt32(Middle.Y / Square) + Dice.RandRange(-4, 4));
	const TArray<TPair<int32, float>>* In = Squares.Find(Here);
	if (!In) { return false; }
	const TPair<int32, float> Spot = (*In)[Dice.RandRange(0, In->Num() - 1)];
	const int32 Rank = Paths[Spot.Key].Rank;
	if (Dice.FRand() > (Rank >= 4 ? 1.0f : Rank == 3 ? 0.85f : Rank == 2 ? 0.65f : 0.3f)) { return false; }
	const FVector At = On(Spot.Key, Spot.Value);
	const double Far = FVector::Dist2D(At, Me) / 100.0;
	const APlayerController* Who = GetWorld()->GetFirstPlayerController();
	const FVector Eye = Who && Who->PlayerCameraManager ? Who->PlayerCameraManager->GetCameraLocation() : Me;
	const FVector Sees = Who && Who->PlayerCameraManager ? Who->PlayerCameraManager->GetCameraRotation().Vector() : Player()->GetActorForwardVector();
	// Nobody comes out of nothing before one's eyes: behind a house, or so far off that he is a dot.
	const bool bAhead = ((At - Eye).GetSafeNormal() | Sees) > 0.4;
	if (Far > (((At - Me).GetSafeNormal() | Sees) < 0.2 ? Behind - 15.0f : Gone - 30.0f) || Far < (bFirst ? 22.0 : bAhead ? 110.0 : 90.0)) { return false; }
	for (const FCar& Other : Cars) { if (FVector::DistSquared2D(Other.Body->GetComponentLocation(), At) < FMath::Square(1500.0)) { return false; } }
	// Before a fast player there is always a gap: nobody side by side with another one, or close behind him in the next lane.
	if (Goes.SizeSquared2D() > Fast * Fast && !OldTraffic())
	{
		FVector Way;
		On(Spot.Key, Spot.Value, &Way);
		for (const FCar& Other : Cars)
		{
			const FVector To = Other.Body->GetComponentLocation() - At;
			if (!Other.bHit && (Other.Body->GetForwardVector() | Way) > 0.7 && FMath::Abs(To | Way) < 4500.0 && FMath::Abs(To | RightOf(Way)) < 900.0 && FMath::Abs(To.Z) < 500.0) { return false; }
		}
	}
	if (!bFirst && Far < Small && Seen(At)) { return false; }
	// Nor right before somebody who walks over the street: it comes with some speed and must be able to stop.
	if (const UBakuPeople* People = CastChecked<ABakuDrivePawn>(GetOwner())->GetPeople())
	{
		const double Room = 800.0 + 100.0 * FMath::Square(Paths[Spot.Key].Speed * 0.7) / (2.0 * Brake);
		for (const UBakuPeople::FOver& One : People->OnTheStreet()) { if (FVector::DistSquared2D(One.At, At) < Room * Room && FMath::Abs(One.At.Z - At.Z) < 400.0) { return false; } }
	}

	int32 Pick = Dice.RandRange(0, Shares - 1), k = 0;
	while (k + 1 < Kinds.Num() && Pick >= Kinds[k].Share) { Pick -= Kinds[k].Share; k++; }
	if (Bus != INDEX_NONE && Rank >= BusRank && Dice.FRand() < BusShare)
	{
		// Twelve metres long: it needs a gap.
		bool bRoom = true;
		for (const FCar& Other : Cars) { bRoom &= FVector::DistSquared2D(Other.Body->GetComponentLocation(), At) > FMath::Square(2400.0); }
		if (bRoom) { k = Bus; }
	}
	const FKind& Kind = Kinds[k];
	FCar& Car = Cars.AddDefaulted_GetRef();
	Car.Taste = k == Bus ? Dice.FRandRange(0.72f, 0.84f) : Dice.FRandRange(0.84f, 1.12f);
	Car.Patience = Dice.FRandRange(1.2f, 4.0f);
	Car.Look.Kind = k;	// a bus plans its way as a bus
	Car.Route.Add(Spot.Key);
	Car.S = Spot.Value;
	Extend(Car);

	Build(Car, LookOf(k, Dice.RandRange(0, Kind.Crowd->Copies->GetInstanceCount() - 1)), nullptr);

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
	if (Cars[Which].bLeft && Cars[Which].Look.Kind == INDEX_NONE) { OwnDents = Cars[Which].Look.Dents; }
	TArray<USceneComponent*> Parts;
	Cars[Which].Body->GetChildrenComponents(true, Parts);	// its shape and, once hit, its wheels
	for (USceneComponent* Part : Parts) { Part->DestroyComponent(); }
	Cars[Which].Body->DestroyComponent();
	Cars.RemoveAtSwap(Which);
}

void UBakuTraffic::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	const double Began = FPlatformTime::Seconds();
	Delta = FMath::Min(Delta, 0.1f);
	Pictures++;
	const FVector Me = Player()->GetActorLocation();
	const APlayerController* Who = GetWorld()->GetFirstPlayerController();
	const FVector Nose = Player()->GetActorForwardVector(), Sees = Who && Who->PlayerCameraManager ? Who->PlayerCameraManager->GetCameraRotation().Vector() : Nose;
	for (int32 i = Cars.Num() - 1; i >= 0; i--)
	{
		const FVector To = Cars[i].Body->GetComponentLocation() - Me;
		const double Far = To.Size2D() / 100.0;
		// Behind the eye and behind the car: a look back must not empty the road ahead.
		const bool bBehind = (To.GetSafeNormal() | Sees) < 0.2 && (To.GetSafeNormal() | Nose) < 0.2;
		// Wrecks, and cars that wait for each other for ever, are towed away while nobody looks.
		if (Cars[i].bLeft)
		{
			// His own car is there for him as long as the game lasts: remembered where it last stood on its wheels on dry ground. Pushed into the sea or under the street, it comes back there.
			const UPrimitiveComponent* Body = Cars[i].Body;
			const FVector Foot = Body->GetComponentLocation() - Body->GetUpVector() * Cars[i].Half.Z;
			const bool bOwn = Cars[i].Look.Kind == INDEX_NONE;
			const double Sea = CastChecked<ABakuDrivePawn>(GetOwner())->SeaAt();
			if (Far > Gone || To.Z < -20000.0 || (bOwn && Foot.Z < Sea - 60.0)) { Remove(i); }
			else if (bOwn && Foot.Z > Sea + 20.0 && Body->GetUpVector().Z > 0.8 && FMath::Abs(Body->GetComponentVelocity().Z) < 60.0) { OwnStands = FTransform(Body->GetComponentQuat(), Foot); }
			continue;
		}
		if (Cars[i].bActs) { continue; }
		const bool bOld = Cars[i].bHit ? Cars[i].Since > (Cars[i].bParked ? 90.0f : 30.0f) : Cars[i].Waits > 28.0f || Cars[i].Stands > 140.0f;	// four at a small square can each wait for the next for ever
		if (Far > Gone || (bBehind && Far > (Cars[i].bHit ? 90.0f : Behind)) || To.Z < -20000.0 || (Cars[i].bBlocks && Far > 60.0) || (bOld && Far > 15.0 && (Pictures + i) % 16 == 0 && !Seen(Cars[i].Body->GetComponentLocation()))) { Remove(i); }
	}
	// The places of those that were shoved away are filled again, so far off that nobody sees it.
	for (int32 i = Spaces.Num() - 1; i >= 0; i--)
	{
		if (FVector::Dist2D(Spaces[i].Stood.GetLocation(), Me) < Small * 100.0) { continue; }
		// Not into a car the player left there, nor his own.
		const FVector Slot = Spaces[i].Stood.GetLocation();
		if (Cars.ContainsByPredicate([&](const FCar& Car) { return Car.bLeft && FVector::Dist2D(Car.Body->GetComponentLocation(), Slot) < 550.0; }) || (bOwnLeft && FVector::Dist2D(OwnStands.GetLocation(), Slot) < 550.0)) { continue; }
		Spaces[i].Crowd->Copies->UpdateInstanceTransform(Spaces[i].Copy, Spaces[i].Stood, true, false, true);
		Spaces.RemoveAtSwap(i);
	}
	// The player's own car is there again when he comes back to it.
	if (bOwnLeft && FVector::Dist2D(OwnStands.GetLocation(), Me) < Small * 100.0 && !Cars.ContainsByPredicate([](const FCar& Car) { return Car.bLeft && Car.Look.Kind == INDEX_NONE; })) { FLook Own; Own.Dents = OwnDents; Leave(Own, FTransform(OwnStands)); }
	int32 Rolling = 0;
	for (const FCar& Car : Cars) { Rolling += !Car.bParked; }
	// The faster he is, the more road each of them needs: at 60 km/h all of them, from 110 on six of ten.
	const FVector Moves = Player()->GetVelocity();
	const float Rush = OldTraffic() ? 1.0f : float(FMath::GetMappedRangeValueClamped(FVector2D(Fast, 3050.0), FVector2D(1.0, 0.6), Moves.Size2D()));
	if (bOn && Rolling < Most * Rush * Calm * (0.3f + 0.7f * UBakuNight::Awake(GetWorld()))) { for (int32 i = 0; i < 16; i++) { if (Add(false)) { break; } } }	// one at a time, or the picture jerks

	if (!OldTraffic()) { for (int32 i = 0; i < Cars.Num(); i++) { MakeWay(i, Me, Moves, Delta); } }
	// First everybody makes up his mind, then all move.
	TArray<float, TInlineAllocator<64>> Pulls;
	TArray<int32, TInlineAllocator<64>> Causes;
	TArray<float, TInlineAllocator<64>> Where;
	for (int32 i = 0; i < Cars.Num(); i++) { int32 Cause = 0; float At = 0.0f; Pulls.Add(Cars[i].bHit || Cars[i].bActs ? 0.0f : Want(i, Cause, &At)); Cars[i].bLets = Cause == 3 && Pulls.Last() < -0.5f; Causes.Add(Cause == 3 ? 0 : Cause); Where.Add(At); }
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
		TArray<FOverlapResult> Near;
		if (Pushing > 0.5f) { GetWorld()->OverlapMultiByChannel(Near, Tip, FQuat::Identity, ECC_WorldDynamic, FCollisionShape::MakeSphere(90.0f)); }
		for (const FOverlapResult& One : Near)
		{
			if (!Parks(One.GetComponent()) || !Unpark(One.GetComponent(), One.ItemIndex, Tip)) { continue; }
			Loosen(Cars.Last(), Way * (Cars.Last().Mass * 60.0), Tip); Pushing = 0.0f;
			Pulls.Add(0.0f); Causes.Add(0); Where.Add(0.0f);
			break;
		}
	}
	SinceHorn += Delta;
	for (int32 i = 0; i < Cars.Num(); i++)
	{
		FCar& Car = Cars[i];
		Car.Since += Delta;
		if (Car.bHit)
		{
			// The physics takes a step before the push shows: until then a car that was just hit moves as it was told to.
			if (const FVector Now = Car.Body->GetPhysicsLinearVelocity(); Car.Since > 0.1f || Now.SizeSquared2D() > Car.Moves.SizeSquared2D()) { Car.Moves = Now; }
			if (Car.Since > 0.1f && (Car.Hops -= Delta) <= 0.0f) { Climb(Car); }
			Hold(Car);
			if (Car.Alarm > 0.0f) { Wail(Car, Delta); }
			continue;
		}
		if (Car.bActs) { continue; }
		Car.V = FMath::Max(Car.V + Pulls[i] * Delta, 0.0f);
		// To creep up half a metre is no driving on: who does it at his line has still waited.
		Car.Waits = Car.V < 0.4f ? Car.Waits + Delta : Car.V > 2.2f ? 0.0f : Car.Waits;
		Car.Stands = Car.V < 0.4f ? Car.Stands + Delta : Car.V > 2.2f ? 0.0f : Car.Stands;
		Car.S += Car.V * Delta;
		if (Car.AsideTo != 0.0f || Car.Aside != 0.0f) { Sway(Car.Aside, Car.Lean, Car.AsideTo, Car.V * Delta, Car.bMakesWay); }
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
			for (const float To : { -2.4f, -3.2f, 2.4f, 3.2f }) { if (Passes(i, To)) { Car.AsideTo = To; Car.bMakesWay = false; Rounds++; break; } }
		}
		else if (Car.AsideTo != 0.0f && !Car.bMakesWay && (Pictures + i) % 12 == 0 && Passes(i, 0.0f)) { Car.AsideTo = 0.0f; }
		// The street stays shut: after a while somebody tows the wreck away.
		if (Causes[i] == 2 && !bHeld && Car.Waits > 25.0f)
		{
			for (FCar& Wreck : Cars) { if (Wreck.bHit && FVector::Dist2D(Wreck.Body->GetComponentLocation(), Car.Body->GetComponentLocation()) < 1800.0 && !Wreck.bBlocks) { Wreck.bBlocks = true; UE_LOG(LogBakuDrive, Log, TEXT("Traffic: a wreck at x %.0f y %.0f shuts the street"), Wreck.Body->GetComponentLocation().X / 100.0, -Wreck.Body->GetComponentLocation().Y / 100.0); } }
		}
		while (Car.Route.Num() > 1 && Car.S > LongOf(Car.Route[0])) { Car.S -= LongOf(Car.Route[0]); Car.Past = Car.Route[0]; Car.Route.RemoveAt(0); }
		Extend(Car);
		const double Far = FVector::Dist2D(Car.Body->GetComponentLocation(), Me);
		Place(Car, Far < 6000.0 || (Far < 14000.0 && (Pictures + i) % 4 == 0), Delta);
		if (Car.Tyre > 0.0f)
		{
			// The wheels roll as far as the car; the lamps at the back shine while it slows down or holds.
			Car.Turned = FMath::Fmod(Car.Turned + Car.V * Delta * 100.0f / Car.Tyre, UE_TWO_PI);
			Car.Stops = FMath::FInterpConstantTo(Car.Stops, Pulls[i] < -0.7f || Car.V < 0.2f ? 1.0f : 0.0f, Delta, 9.0f);
			if (Far < 20000.0) { Car.Shape->SetCustomPrimitiveDataFloat(0, Car.Turned); Car.Shape->SetCustomPrimitiveDataFloat(5, FMath::Max(Car.Stops, 0.14f * UBakuNight::In(GetWorld()))); Car.Shape->SetCustomPrimitiveDataFloat(6, Car.Steers); }
		}
	}
	Jostle();
	if (const float Took = float((FPlatformTime::Seconds() - Began) * 1000.0); Pictures > 30) { Slowest = FMath::Max(Slowest, Took); Slow += Took > 6.0f; }
}

bool UBakuTraffic::Owns(const UPrimitiveComponent* What) const { return Road && What && What->GetOwner() == Road; }

FVector UBakuTraffic::MovesOf(const UPrimitiveComponent* Theirs) const
{
	const FCar* Car = Cars.FindByPredicate([&](const FCar& C) { return C.Body.Get() == Theirs || C.Body.Get() == Theirs->GetAttachParent(); });
	return Car ? Car->Moves : FVector::ZeroVector;
}

float UBakuTraffic::Strike(const UPrimitiveComponent* Theirs, const FVector& Where, const FVector& Out, const FVector& Before, FVector& After, float Mass)
{
	FCar* Car = Cars.FindByPredicate([&](const FCar& C) { return C.Body.Get() == Theirs || C.Body.Get() == Theirs->GetAttachParent(); });
	After = Before;
	if (!Car) { return 0.0f; }
	const double Closing = FVector::DotProduct(Car->Moves - Before, Out);	// cm/s
	if (Closing < 80.0) { return 0.0f; }
	const USkeletalMeshComponent* Mine = CastChecked<ABakuDrivePawn>(GetOwner())->GetMesh();
	// Two lumps of iron that crumple: hardly any bounce, and the heavier one goes on.
	const double Heavy = Mass > 0.0f ? Mass : FMath::Max(Mine->GetMass(), 800.0f) * (OldTraffic() ? 1.0f : Stronger), Bounce = 0.04;
	const double Blow = (1.0 + Bounce) * Closing / (1.0 / Heavy + 1.0 / Car->Mass);	// kg cm/s
	After = Before + Out * (Blow / Heavy);
	if (!Car->bHit)
	{
		Loosen(*Car, -Out * Blow, Where);
		UE_LOG(LogBakuDrive, Log, TEXT("Traffic: hit a %s with %.0f km/h, x %.0f y %.0f"), *NameOf(Car->Look), Closing * 0.036, Where.X / 100.0, -Where.Y / 100.0);
	}
	if (Car->Shape)
	{
		const FTransform Frame = Car->Shape->GetComponentTransform();
		BakuDents::Add(Car->Look.Dents, Frame.InverseTransformPosition(Where), Frame.InverseTransformVectorNoScale(-Out), BakuDents::Depth(Closing / 100.0, BakuDents::EWide::Car), BakuDents::EWide::Car, Car->Look.Kind != INDEX_NONE);
		if (Car->Look.Dents.Num()) { BakuDents::Show(Car->Shape, Car->Look.Dents); }
	}
	return Closing / 100.0;
}

void UBakuTraffic::Unbolt(FCar& Car)
{
	Car.bHit = true;
	UBoxComponent* Body = Car.Body;
	// A box would catch at every kerb. So its belly is lifted, and it slides on four balls where the wheels are.
	const double Lift = 18.0, Ball = FMath::Clamp(Car.Half.Z * 0.5, 30.0, 46.0);
	Body->SetBoxExtent(Car.Half - FVector(0.0, 0.0, Lift * 0.5), false);
	Body->AddWorldOffset(Body->GetUpVector() * (Lift * 0.5), false, nullptr, ETeleportType::TeleportPhysics);
	Car.Shape->AddRelativeLocation(FVector(0.0, 0.0, -Lift * 0.5));
	// A parked car stands at a kerb or with two wheels on it. Its balls would touch the stone from the first moment, and the stone takes the whole blow. So it begins as high as the
	// highest ground a step around its wheels: a hand's breadth, which nobody sees in a crash.
	double Out = 0.0;
	FCollisionQueryParams Rule(NAME_None, true, Road);
	Rule.AddIgnoredActor(GetOwner());
	const FTransform Now = Body->GetComponentTransform();
	for (const FVector2D& Corner : { FVector2D(1, 1), FVector2D(1, -1), FVector2D(-1, 1), FVector2D(-1, -1) }) { for (const FVector2D& Off : { FVector2D(0, 0), FVector2D(0.6, 0), FVector2D(-0.6, 0), FVector2D(0, 0.6), FVector2D(0, -0.6), FVector2D(0, 1.5), FVector2D(0, -1.5) })
	{
		const FVector At = Now.TransformPositionNoScale(FVector(Corner.X * Car.Half.X * 0.62 + Off.X * Ball, Corner.Y * (Car.Half.Y - Ball * 0.6) + Off.Y * Ball, -Car.Half.Z - Lift * 0.5));
		FHitResult Down;
		if (GetWorld()->LineTraceSingleByChannel(Down, At + FVector(0, 0, 60), At - FVector(0, 0, 60), ECC_Visibility, Rule) && !Down.bStartPenetrating && Down.ImpactNormal.Z > 0.9 && Down.ImpactPoint.Z - At.Z < 32.0) { Out = FMath::Max(Out, Down.ImpactPoint.Z - At.Z); }
	} }
	if (Out > 0.5) { Body->AddWorldOffset(FVector(0.0, 0.0, Out + 1.5), false, nullptr, ETeleportType::TeleportPhysics); }
	Body->SetSimulatePhysics(true);
	for (const FVector2D& Corner : { FVector2D(1, 1), FVector2D(1, -1), FVector2D(-1, 1), FVector2D(-1, -1) })
	{
		USphereComponent* Wheel = NewObject<USphereComponent>(Road);
		Wheel->InitSphereRadius(Ball);
		Wheel->SetupAttachment(Body);
		Wheel->SetRelativeLocation(FVector(Corner.X * Car.Half.X * 0.62, Corner.Y * (Car.Half.Y - Ball * 0.6), Ball - Car.Half.Z - Lift * 0.5));
		Wheel->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
		Wheel->SetCollisionObjectType(ECC_WorldDynamic);
		Wheel->SetCollisionResponseToAllChannels(ECR_Block);
		Wheel->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
		Wheel->SetCollisionResponseToChannel(ECC_Visibility, ECR_Ignore);
		Wheel->SetPhysMaterialOverride(Iron);
		Wheel->SetCanEverAffectNavigation(false);
		Wheel->RegisterComponent();
		Wheel->WeldTo(Body);
	}
	Body->SetMaxDepenetrationVelocity(NAME_None, 120.0f);	// one that stood with a wheel on the kerb must not jump off it
	Body->SetMassOverrideInKg(NAME_None, Car.Mass, true);
	Body->SetCenterOfMass(FVector(0.0, 0.0, -Car.Half.Z * 0.55));	// low, so that a bump from the side turns it round and does not lay it on its side
	Body->SetLinearDamping(0.15f); Body->SetAngularDamping(0.8f);
	Body->SetPhysicsLinearVelocity(Car.Moves);
	Car.Since = 0.0f;
}

void UBakuTraffic::Hold(FCar& Car)
{
	// A box that is pushed at one corner trips over a kerb or is lifted by the nose that comes under it: one hit in sixteen threw a car on its side or two metres up. A car of the street slides and spins; it does not fly.
	UBoxComponent* Body = Car.Body;
	FVector Goes = Body->GetPhysicsLinearVelocity(), Turn = Body->GetPhysicsAngularVelocityInRadians();
	if (Goes.Z < -500.0 || (Goes.SizeSquared() < 900.0 && Turn.SizeSquared() < 0.04)) { return; }	// it falls, or it lies still
	if (const double Rise = 60.0 + 0.15 * Goes.Size2D(); Goes.Z > Rise) { Goes.Z = Rise; Body->SetPhysicsLinearVelocity(Goes); }
	const FVector Up = Body->GetUpVector(), Rights = (Up ^ FVector::UpVector).GetSafeNormal();	// turning about this it comes upright
	if (Rights.IsZero()) { return; }
	const double Tilt = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(Up.Z, -1.0, 1.0))), Least = Tilt < 12.0 ? -0.9 : Tilt < 25.0 ? -0.3 : 0.4;
	if (const double Rate = Turn | Rights; Rate < Least) { Body->SetPhysicsAngularVelocityInRadians(Turn + Rights * (Least - Rate)); }
}

void UBakuTraffic::Loosen(FCar& Car, const FVector& Push, const FVector& Where)
{
	Struck++;
	Unbolt(Car);
	UBoxComponent* Body = Car.Body;
	// It is hit where it is hit, so it spins; but low, or it would tip over like a box.
	FVector Low = Where;
	Low.Z = FMath::Min(Low.Z, Body->GetComponentLocation().Z - Car.Half.Z * 0.2);
	Body->AddImpulseAtLocation(Push, Low);
	Car.Moves += Push / Car.Mass;
	// Two in five have an alarm that works, and more than two at once would be noise.
	int32 Loud = 0;
	for (const FCar& One : Cars) { Loud += One.Alarm > 0.0f; }
	if (Car.bParked && !Car.bLeft && Car.Alarm <= 0.0f && Loud < 2 && Push.Size() / Car.Mass > 250.0 && (Car.Who * 2654435761u >> 16) % 5 < 2) { Car.Alarm = 9.9f; Alarms++; }
}

void UBakuTraffic::Wail(FCar& Car, float Delta)
{
	constexpr float Beat = 0.9f;
	const auto On = [&Car] { return Car.Alarm > 0.0f && FMath::Fmod(Car.Alarm, Beat) > Beat * 0.5f; };
	const bool bWas = On();
	Car.Alarm = FMath::Max(Car.Alarm - Delta, 0.0f);
	if (On() == bWas) { return; }
	Car.Shape->SetCustomPrimitiveDataFloat(5, On() ? 1.0f : 0.0f);
	if (On()) { if (UBakuTrafficSound* Sound = GetOwner()->FindComponentByClass<UBakuTrafficSound>()) { Sound->Horn(Car.Body->GetComponentLocation(), Car.Who); } }
}

void UBakuTraffic::Climb(FCar& Car)
{
	// Its balls stop at a kerb like at a wall, where a real wheel is pushed up it. So each wheel feels for the ground up to a tenth of a second ahead, and the car hops as high as the step.
	const double Speed = Car.Moves.Size2D();
	if (Speed < 220.0) { return; }
	const FVector Way = Car.Moves.GetSafeNormal2D();
	const FTransform Now = Car.Body->GetComponentTransform();
	FCollisionQueryParams Rule(NAME_None, true, Road);
	Rule.AddIgnoredActor(GetOwner());
	const auto Ground = [&](const FVector& P, double& Z) { FHitResult Down; const bool bFound = GetWorld()->LineTraceSingleByChannel(Down, P, P - FVector(0, 0, 200), ECC_Visibility, Rule) && !Down.bStartPenetrating && Down.ImpactNormal.Z > 0.9; Z = Down.ImpactPoint.Z; return bFound; };
	double Step = 0.0;
	for (const FVector2D& Corner : { FVector2D(1, 1), FVector2D(1, -1), FVector2D(-1, 1), FVector2D(-1, -1) })
	{
		const FVector Wheel = Now.TransformPositionNoScale(FVector(Corner.X * Car.Half.X * 0.62, Corner.Y * (Car.Half.Y - 25.0), -Car.Half.Z * 0.2));
		double Here = 0.0, There = 0.0;
		if (!Ground(Wheel, Here)) { continue; }
		for (const double Far : { 35.0, 60.0, 60.0 + Speed * 0.1 }) { if (Ground(Wheel + Way * Far, There) && There - Here < 32.0) { Step = FMath::Max(Step, There - Here); } }
	}
	if (Step < 5.0) { return; }
	const FVector Goes = Car.Body->GetPhysicsLinearVelocity();
	const double Up = FMath::Sqrt(2.0 * 981.0 * (Step + 8.0));
	Car.Hops = 0.35f;
	if (Goes.Z < Up * 0.5) { Car.Body->SetPhysicsLinearVelocity(FVector(Goes.X, Goes.Y, Up)); }
}

void UBakuTraffic::Jostle()
{
	// The physics reports no hits between them, so each one that slides looks a step ahead of itself.
	for (int32 i = 0, Num = Cars.Num(); i < Num; i++)
	{
		if (!Cars[i].bHit || Cars[i].Moves.SizeSquared2D() < 150.0 * 150.0) { continue; }
		const FTransform Mine(Cars[i].Body->GetComponentQuat(), Cars[i].Body->GetComponentLocation() + Cars[i].Moves * 0.03);
		TArray<FOverlapResult> Near;
		GetWorld()->OverlapMultiByChannel(Near, Mine.GetLocation(), Mine.GetRotation(), ECC_WorldDynamic, FCollisionShape::MakeBox(Cars[i].Half + FVector(6, 6, -15)));
		for (const FOverlapResult& One : Near)
		{
			const UPrimitiveComponent* What = One.GetComponent();
			const FKind* Kind = Kinds.FindByPredicate([&](const FKind& K) { return K.Crowd->Copies.Get() == What; });
			int32 Other = Kind ? INDEX_NONE : Cars.IndexOfByPredicate([&](const FCar& C) { return C.Body.Get() == What; });
			if (!Kind && (Other == INDEX_NONE || Other == i || Cars[Other].bHit)) { continue; }
			FTransform Theirs = What->GetComponentTransform();
			FVector Half = Kind ? Kind->Size * 0.5 : Cars[Other].Half;
			if (Kind)
			{
				if (!Kind->Crowd->Copies->GetInstanceTransform(One.ItemIndex, Theirs, true) || Theirs.GetScale3D().IsNearlyZero()) { continue; }
				Half *= Theirs.GetScale3D().GetAbs();
				Theirs = FTransform(Theirs.GetRotation(), Theirs.TransformPosition(Kind->Middle));
			}
			// Which of their sides meet: the one across which they overlap least.
			const FVector Apart = Mine.GetLocation() - Theirs.GetLocation();
			FVector Out = Apart.GetSafeNormal2D();
			double Best = -1.0e9;
			for (const FVector& Axis : { Mine.GetUnitAxis(EAxis::X), Mine.GetUnitAxis(EAxis::Y), Theirs.GetUnitAxis(EAxis::X), Theirs.GetUnitAxis(EAxis::Y) })
			{
				const FVector A = Axis.GetSafeNormal2D();
				const auto Reach = [&A](const FTransform& Box, const FVector& H) { return FMath::Abs(Box.GetUnitAxis(EAxis::X) | A) * H.X + FMath::Abs(Box.GetUnitAxis(EAxis::Y) | A) * H.Y; };
				const double Gap = FMath::Abs(Apart | A) - Reach(Mine, Cars[i].Half) - Reach(Theirs, Half);
				if (Gap > Best) { Best = Gap; Out = (Apart | A) < 0.0 ? -A : A; }
			}
			const double Closing = ((Kind ? FVector::ZeroVector : Cars[Other].Moves) - Cars[i].Moves) | Out;
			if (Closing < 80.0) { continue; }
			const FVector Where = (Mine.GetLocation() + Theirs.GetLocation()) * 0.5;
			if (Kind) { if (!Unpark(What, One.ItemIndex, Theirs.GetLocation())) { continue; } Other = Cars.Num() - 1; }
			const double Blow = 1.04 * Closing / (1.0 / Cars[i].Mass + 1.0 / Cars[Other].Mass);
			Loosen(Cars[Other], -Out * Blow, Where);
			Cars[i].Moves += Out * (Blow / Cars[i].Mass);
			Cars[i].Body->SetPhysicsLinearVelocity(Cars[i].Moves);
			Knocked++;
			const float Far = FVector::Dist(Where, Player()->GetActorLocation()) / 100.0;
			BakuSounds::Hit(this, float(Closing) / 100.0f, FMath::Clamp(float(Closing) / 1500.0f, 0.2f, 1.0f) * 15.0f / (15.0f + Far), 0.95f);
		}
	}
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

bool UBakuTraffic::CutsIn(const FCar& Car, int32 Turn) const
{
	const FVector Moves = Player()->GetVelocity();
	const double V = Moves.Size2D();
	if (V < Fast || OldTraffic()) { return false; }
	const FVector U = Moves.GetSafeNormal2D();
	FVector In, Out;
	On(Turn, 0.0f, &In); On(Turn, LongOf(Turn), &Out);
	// Who drives on straight, with him or towards him, is no danger to him, and must not stop before his nose either.
	if (FMath::Abs(In | U) > 0.8 && FMath::Abs(Out | U) > 0.8) { return false; }
	if ((In | U) > 0.8) { return false; }
	const FVector To = On(Turn, LongOf(Turn) * 0.5f) - Player()->GetActorLocation();
	return (To | U) > 0.0 && (To | U) < V * 3.2 && FMath::Abs(To | RightOf(U)) < 900.0 && FMath::Abs(To.Z) < 600.0;
}

bool UBakuTraffic::RoomBeside(int32 Me, float To) const
{
	const FCar& Car = Cars[Me];
	const UWorld* World = GetWorld();
	const UBakuBreak* Breaks = CastChecked<ABakuDrivePawn>(GetOwner())->GetBreaks();
	FCollisionQueryParams Rule(NAME_None, true, Road);
	Rule.AddIgnoredActor(GetOwner());
	Rule.AddIgnoredActor(Player());
	const float Until = FMath::Clamp(Car.V * 2.6f, 12.0f, 36.0f);
	for (float D = 3.0f; D < Until; D += 4.0f)
	{
		FVector Way;
		const FVector Lane = Ahead(Car, D, &Way), Right = RightOf(Way), At = Lane + Right * (To * 100.0);
		if (World->OverlapBlockingTestByChannel(At + FVector(0, 0, 100), Way.ToOrientationQuat(), ECC_Visibility, FCollisionShape::MakeBox(FVector(Car.Half.X, Car.Half.Y + 12.0, 50.0)), Rule)) { return false; }
		if (!Breaks->Clear(At - Way * Car.Half.X, At + Way * Car.Half.X, Car.Half.Y + 12.0)) { return false; }
		FHitResult Mid, Edge;
		const FVector Rim = At + Right * (FMath::Sign(To) * (Car.Half.Y - 10.0));
		if (!World->LineTraceSingleByChannel(Mid, Lane + FVector(0, 0, 130), Lane - FVector(0, 0, 250), ECC_Visibility, Rule) || !World->LineTraceSingleByChannel(Edge, Rim + FVector(0, 0, 130), Rim - FVector(0, 0, 250), ECC_Visibility, Rule)
			|| FMath::Abs((Edge.ImpactPoint.Z - Mid.ImpactPoint.Z) - (Rim.Z - Lane.Z)) > 9.0) { return false; }
	}
	const FVector Here = Car.Body->GetComponentLocation(), Nose = Car.Body->GetForwardVector().GetSafeNormal2D(), Right = RightOf(Nose);
	for (int32 j = 0; j < Cars.Num(); j++)
	{
		if (j == Me) { continue; }
		const FVector Theirs = Cars[j].Body->GetComponentLocation() - Here;
		const double Aside = Theirs | Right;
		if (FMath::Abs(Theirs | Nose) < 1100.0 && Aside * To > 0.0 && FMath::Abs(Aside) < FMath::Abs(To) * 100.0 + Car.Half.Y + Cars[j].Half.Y + 40.0 && FMath::Abs(Theirs.Z) < 300.0) { return false; }
	}
	return true;
}

void UBakuTraffic::MakeWay(int32 Me, const FVector& At, const FVector& Moves, float Delta)
{
	FCar& Car = Cars[Me];
	if (Car.bMakesWay)
	{
		if (Car.Way > 0.0f && (Car.Way -= Delta) <= 0.0f) { Car.AsideTo = 0.0f; }
		if (Car.AsideTo == 0.0f && Car.Aside == 0.0f && Car.Lean == 0.0f) { Car.bMakesWay = false; }
	}
	if ((Pictures + Me) % 6 || Car.bHit || Car.bActs || Car.V < 2.0f || Car.Who % 8 == 0) { return; }	// one of eight sleeps at the wheel
	if (!Car.bMakesWay && (Car.AsideTo != 0.0f || Car.Aside != 0.0f)) { return; }
	const double V = Moves.Size2D();
	if (V < Fast) { return; }
	const FVector U = Moves.GetSafeNormal2D(), To = Car.Body->GetComponentLocation() - At, Nose = Car.Body->GetForwardVector().GetSafeNormal2D();
	const double Far = To | U, Side = To | RightOf(U), Same = Nose | U, Closing = V - Car.V * 100.0 * Same;
	if (FMath::Abs(Same) < 0.8 || FMath::Abs(To.Z) > 600.0 || Closing < 500.0 || Far < 0.0 || Far > Closing * 4.5 || FMath::Abs(Side) > 330.0 + Far * 0.06) { return; }
	// Where his line runs, seen from this car: metres to its right.
	const double Line = -(To | RightOf(Nose)) / 100.0;
	float Goes = 0.0f;
	if (Line > 1.3) { if (Same > 0.0) { for (const float Try : { -0.9f, -0.5f }) { if (RoomBeside(Me, Try)) { Goes = Try; break; } } } }
	else { for (const float Try : { 1.3f, 0.9f, 0.5f }) { if (RoomBeside(Me, Try)) { Goes = Try; break; } } }
	if (Car.bMakesWay && Car.AsideTo * Goes < 0.0f) { Car.Way = 1.2f; return; }	// not to and fro before him
	if (Goes == 0.0f) { return; }
	Yielded += !Car.bMakesWay;
	Car.bMakesWay = true; Car.AsideTo = Goes; Car.Way = 1.2f;
}

bool UBakuTraffic::Passes(int32 Me, float To) const
{
	const FCar& Car = Cars[Me];
	// `No` keeps for the tests why the last one could not.
	auto Fails = [&](const TCHAR* What, int32 D) { if (To != 0.0f) { No += FString::Printf(TEXT("%.1f m aside, after %d m: %s; "), To, D, What); } return false; };
	const UWorld* World = GetWorld();
	const USkeletalMeshComponent* His = CastChecked<ABakuDrivePawn>(GetOwner())->GetMesh();
	const AActor* Foot = Player() == GetOwner() ? nullptr : Player();
	FCollisionQueryParams Rule(NAME_None, true, Road);
	Rule.AddIgnoredActor(GetOwner());
	Rule.AddIgnoredActor(Foot);
	// Two boxes on the street, seen from above: do they touch, with a hand's breadth between them?
	auto Touch = [&](const FVector& At, const FVector& Nose, const FVector& Their, const FVector& TheirNose, double Long, double Wide)
	{
		const FVector D = Their - At, Side = RightOf(Nose), TheirSide = RightOf(TheirNose);
		if (FMath::Abs(D.Z) > 300.0) { return false; }
		const double C = FMath::Abs(Nose | TheirNose), S = FMath::Abs(Nose | TheirSide), L = Car.Half.X + 15.0, W = Car.Half.Y + 22.0;
		return FMath::Abs(D | Nose) < L + Long * C + Wide * S && FMath::Abs(D | Side) < W + Long * S + Wide * C && FMath::Abs(D | TheirNose) < Long + L * C + W * S && FMath::Abs(D | TheirSide) < Wide + L * S + W * C;
	};
	const FVector HisNose = His->GetForwardVector().GetSafeNormal2D();
	float Aside = Car.Aside, Lean = Car.Lean;
	for (int32 D = 1; D <= 52; D++)
	{
		Sway(Aside, Lean, To, 1.0f);
		FVector Way;
		const FVector Lane = Ahead(Car, D, &Way), Right = RightOf(Way), At = Lane + Right * (Aside * 100.0), Nose = (Way + Right * Lean).GetSafeNormal2D();
		if (D <= 24)
		{
			if (Touch(At, Nose, His->GetComponentLocation(), HisNose, 225.0, 95.0) || (Foot && Touch(At, Nose, Foot->GetActorLocation(), FVector::ForwardVector, 45.0, 45.0))) { return Fails(TEXT("the player"), D); }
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
		if (!CastChecked<ABakuDrivePawn>(GetOwner())->GetBreaks()->Clear(At - Nose * Car.Half.X, At + Nose * Car.Half.X, Car.Half.Y + 12.0)) { return Fails(TEXT("a lamp or a tree"), D); }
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
