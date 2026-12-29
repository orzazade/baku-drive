// The city comes up out of the ground: a shot with `grow` says for every tile of the map and every famous building when, how long and from how deep. Only for films.
#include "BakuCrowd.h"
#include "BakuDrive.h"
#include "BakuFilm.h"
#include "Camera/CameraActor.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/HitResult.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInterface.h"
#include "UObject/UObjectIterator.h"

namespace
{
	/** The map's tiles: 500 m, the first one's corner. The same numbers as in tools/citygen. */
	constexpr double Tile = 500.0, West = -6000.0, South = -4250.0;
	int32 KeyOf(int32 Col, int32 Row) { return Col * 1000 + Row; }
	int32 KeyAt(const FVector& Spot) { return KeyOf(FMath::FloorToInt32((Spot.X / 100.0 - West) / Tile), FMath::FloorToInt32((-Spot.Y / 100.0 - South) / Tile)); }
	bool IsFlat(const FString& Kind) { return Kind == TEXT("roads") || Kind == TEXT("lines") || Kind == TEXT("kerbs") || Kind == TEXT("grass") || Kind == TEXT("cobbles") || Kind.StartsWith(TEXT("pave")); }
	/** How far under its place a thing is, 0 to 1: out of the ground fast, home slowly. */
	double Under(double Time, double At, double Long) { const double S = FMath::Clamp((Time - At) / FMath::Max(Long, 0.01), 0.0, 1.0); return FMath::Pow(1.0 - S, 2.6); }
}

void UBakuFilm::ReadGrow(const FJsonObject& Shot)
{
	const TSharedPtr<FJsonObject>* Part = nullptr;
	if (!Shot.TryGetObjectField(TEXT("grow"), Part)) { return; }
	const auto Rise = [](const TArray<TSharedPtr<FJsonValue>>& N, int32 From) { FRise R; R.At = N[From]->AsNumber(); R.Long = N[From + 1]->AsNumber(); R.Deep = N[From + 2]->AsNumber() * 100.0; return R; };
	const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
	if ((*Part)->TryGetArrayField(TEXT("tiles"), List)) { for (const auto& One : *List) { const auto& N = One->AsArray(); FGrown& T = GrowTiles.Add(KeyOf(N[0]->AsNumber(), N[1]->AsNumber())); T.Rise = Rise(N, 2); T.Streets = N.IsValidIndex(5) ? N[5]->AsNumber() : T.Rise.At; } }
	if ((*Part)->TryGetArrayField(TEXT("marks"), List)) { for (const auto& One : *List) { const auto& N = One->AsArray(); FGrown& M = GrowMarks.AddDefaulted_GetRef(); M.Name = N[0]->AsString(); M.At = FVector(N[1]->AsNumber() * 100.0, -N[2]->AsNumber() * 100.0, 0.0); M.Rise = Rise(N, 3); } }
	(*Part)->TryGetNumberField(TEXT("far"), GrowFar);
	(*Part)->TryGetStringArrayField(TEXT("dull"), GrowDull);
	bGrow = GrowTiles.Num() || GrowMarks.Num();
}

void UBakuFilm::FindGrown()
{
	const double Began = FPlatformTime::Seconds();
	int32 Sheets = 0, Flats = 0, Marks = 0, Others = 0, Left = 0; int64 Things = 0;
	TArray<UStaticMeshComponent*> All;
	for (TObjectIterator<UStaticMeshComponent> One; One; ++One) { if (One->GetWorld() == GetWorld() && One->GetStaticMesh() && One->IsRegistered()) { All.Add(*One); } }
	for (UStaticMeshComponent* One : All)
	{
		const FString Path = One->GetStaticMesh()->GetPathName(), Name = One->GetStaticMesh()->GetName();
		if (UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(One))
		{
			if (!Many->GetOwner() || !Many->GetOwner()->IsA<ABakuCrowd>()) { Left++; continue; }
			TMap<int32, TArray<int32>> Where;
			for (int32 i = 0; i < Many->PerInstanceSMData.Num(); i++) { const int32 Key = KeyAt(Many->PerInstanceSMData[i].Transform.GetOrigin()); if (GrowTiles.Contains(Key)) { Where.FindOrAdd(Key).Add(i); } }
			if (Where.IsEmpty()) { continue; }
			Many->SetCollisionEnabled(ECollisionEnabled::NoCollision); Many->SetMobility(EComponentMobility::Movable);
			for (auto& Some : Where) { Things += Some.Value.Num(); GrowTiles[Some.Key].Many.Emplace(Many, MoveTemp(Some.Value)); }
			continue;
		}
		if (!One->GetOwner() || One->GetOwner() == GetOwner()) { continue; }
		FGrown* Home = nullptr; bool bFlatOne = false;
		if (Path.StartsWith(TEXT("/Game/City/Kits/")))
		{
			// The models of one name stand in one folder; the pieces of the wall are many of the same name, so the nearest one counts.
			TArray<FString> Bits; Path.ParseIntoArray(Bits, TEXT("/")); double Near = 1e18;
			for (FGrown& M : GrowMarks) { const double Off = M.Name == Bits[3] ? FVector::DistSquared2D(M.At, One->GetOwner()->GetActorLocation()) : 1e18; if (Off < Near) { Near = Off; Home = &M; } }
			// `dull`: ["FlameSouth=/Game/City/M_PaveTar", ...]: all of it gets this one dark paint, so it is a black shape before the evening sky. Its own paints take their colours from the shape.
			for (const FString& Dull : Home ? GrowDull : TArray<FString>())
			{
				FString Whose, Path_; if (!Dull.Split(TEXT("="), &Whose, &Path_) || Whose != Home->Name) { continue; }
				UMaterialInterface* Paint = LoadObject<UMaterialInterface>(nullptr, *Path_);
				for (int32 i = 0; Paint && i < One->GetNumMaterials(); i++) { One->SetMaterial(i, Paint); }
				UE_LOG(LogBakuDrive, Display, TEXT("BakuFilm grows: %s is dark, %s"), *Home->Name, Paint ? *Path_ : TEXT("NO PAINT"));
			}
			if (Home) { Marks++; } else if ((Home = GrowTiles.Find(KeyAt(One->Bounds.Origin)))) { Others++; }
		}
		else if (Path.StartsWith(TEXT("/Game/City/")))
		{
			TArray<FString> Bits; Name.ParseIntoArray(Bits, TEXT("_"));
			if (Name.StartsWith(TEXT("far"))) { if (GrowFar > 0.0) { GrowFars.Add(One); One->SetVisibility(false); } continue; }
			if (Bits.Num() < 3 || !Bits[1].IsNumeric() || !Bits[2].IsNumeric() || Bits[0] == TEXT("ground") || Bits[0] == TEXT("tile") || Bits[0] == TEXT("water") || Bits[0] == TEXT("unseen")) { Left++; continue; }
			Home = GrowTiles.Find(KeyOf(FCString::Atoi(*Bits[1]), FCString::Atoi(*Bits[2]))); bFlatOne = IsFlat(Bits[0]); if (Home) { (bFlatOne ? Flats : Sheets)++; }
		}
		else if (One->Bounds.SphereRadius < 20000.0 && One->GetOwner()->GetClass()->GetName().StartsWith(TEXT("BakuMetro"))) { Home = GrowTiles.Find(KeyAt(One->Bounds.Origin)); if (Home) { Others++; } }
		if (!Home) { Left++; continue; }
		One->SetCollisionEnabled(ECollisionEnabled::NoCollision); One->SetMobility(EComponentMobility::Movable);
		(bFlatOne ? Home->Flat : Home->Parts).Emplace(One, One->GetComponentLocation());
	}
	UE_LOG(LogBakuDrive, Display, TEXT("BakuFilm grows: %d tiles with %d walls and roofs, %d streets, %lld things; %d parts of %d famous ones; %d others, %d stay; %.1f s"), GrowTiles.Num(), Sheets, Flats, Things, Marks, GrowMarks.Num(), Others, Left, FPlatformTime::Seconds() - Began);
	for (const FGrown& M : GrowMarks) { if (M.Parts.IsEmpty()) { UE_LOG(LogBakuDrive, Warning, TEXT("BakuFilm grows: no %s"), *M.Name); } }
}

void UBakuFilm::Grow(float Time)
{
	const double Began = FPlatformTime::Seconds(); int64 Moved = 0;
	Rumble *= 0.86f;
	const auto Put = [](TArray<TPair<TWeakObjectPtr<UStaticMeshComponent>, FVector>>& Parts, double Down) { for (auto& P : Parts) { if (UStaticMeshComponent* C = P.Key.Get()) { C->SetWorldLocation(P.Value - FVector(0.0, 0.0, Down), false, nullptr, ETeleportType::None); } } };
	const auto Move = [&](FGrown& G)
	{
		const double Down = G.Rise.Deep * Under(Time, G.Rise.At, G.Rise.Long);
		// The streets lie just under the ground and need less time; in the oldest part they come later than the houses, for the film wants no tar in the year 1100.
		const double Low = FMath::Min(G.Rise.Deep, 150.0 * Under(Time, G.Streets, G.Rise.Long * 0.35));
		if (FMath::Abs(Low - G.Low) > 0.01) { Put(G.Flat, Low); G.Low = Low; }
		if (FMath::Abs(Down - G.Down) < 0.01) { return; }
		Put(G.Parts, Down);
		const double By = G.Down - Down;
		if (Ticks >= 0) { Stir(G, By * Rate / 100.0); }
		for (auto& Some : G.Many)
		{
			UInstancedStaticMeshComponent* C = Some.Key.Get(); if (!C) { continue; }
			for (int32 i : Some.Value) { FTransform T(C->PerInstanceSMData[i].Transform); T.AddToTranslation(FVector(0.0, 0.0, By)); C->UpdateInstanceTransform(i, T, false, false, false); }
			C->MarkRenderInstancesDirty(); Moved += Some.Value.Num();
		}
		G.Down = Down;
	};
	for (auto& One : GrowTiles) { Move(One.Value); }
	for (FGrown& One : GrowMarks) { Move(One); }
	Dust(1.0f / Rate);
	if (GrowFar > 0.0 && Time >= GrowFar) { for (auto& One : GrowFars) { if (One.IsValid()) { One->SetVisibility(true); } } GrowFars.Empty(); }
	if (Moved > 200000 || Ticks < 0) { UE_LOG(LogBakuDrive, Display, TEXT("BakuFilm grows: %.2f s, %lld things moved in %.2f s"), Time, Moved, FPlatformTime::Seconds() - Began); }
}

void UBakuFilm::Stir(const FGrown& G, double Speed)
{
	if (!Camera || Speed <= 0.0) { return; }
	const FVector Eye = Camera->GetActorLocation();
	// Where it breaks the ground: along the foot of a building, or beside some of the houses of a tile.
	FBox Foot(ForceInit); double Floor = 0.0;
	if (!G.Name.IsEmpty()) { for (const auto& P : G.Parts) { if (const UStaticMeshComponent* C = P.Key.Get()) { Foot += C->Bounds.GetBox(); Floor = P.Value.Z; } } }
	const auto Blow = [&](const FVector& Spot, const FVector& Away, float Big, float Much = 1.0f)
	{
		if (DustPuffs.Num() < MostDust) { DustPuffs.AddDefaulted(); }
		FDust& D = DustPuffs[NextDust % DustPuffs.Num()]; NextDust = (NextDust + 1) % MostDust;
		D.At = Spot; D.Moves = Away * FMath::FRandRange(250.0f, 700.0f) + FVector(0.0, 0.0, FMath::FRandRange(120.0f, 480.0f)); D.Age = 0.0f; D.Life = FMath::FRandRange(1.8f, 3.6f); D.Size = Big * FMath::FRandRange(0.7f, 1.3f); D.Turn = FMath::FRandRange(0.0f, 360.0f); D.Seed = FMath::FRand();
		D.Thick = FMath::FRandRange(0.18f, 0.4f) * Much;
	};
	if (Foot.IsValid)
	{
		const double Off = FMath::Sqrt(Foot.ComputeSquaredDistanceToPoint(FVector(Eye.X, Eye.Y, Foot.GetCenter().Z))) / 100.0;
		if (Off > 1600.0) { return; }
		Rumble = FMath::Max(Rumble, float(FMath::Clamp(Speed / 25.0, 0.0, 1.0) * FMath::Clamp(1.0 - Off / 700.0, 0.0, 1.0)));
		const FVector Half = Foot.GetExtent(), Mid = Foot.GetCenter(); const double Round = (Half.X + Half.Y) * 0.04;
		const int32 Count = FMath::RoundToInt(FMath::Clamp(Speed / 12.0, 0.15, 1.6) * FMath::Clamp(Round / 20.0, 1.0, 9.0) + FMath::FRand() - 0.5f);
		for (int32 i = 0; i < Count; i++)
		{
			const double A = FMath::FRand() * 2.0 * PI; FVector Away(FMath::Cos(A), FMath::Sin(A), 0.0);
			const double Reach = 1.0 / FMath::Max(FMath::Abs(Away.X) / FMath::Max(Half.X, 1.0), FMath::Abs(Away.Y) / FMath::Max(Half.Y, 1.0));
			// Seen from above, a house with thick dust all round it looks like a ring: a small one gets little, and not all of it at its wall.
			const float Much = FMath::Clamp(float(Round) / 220.0f, 0.25f, 1.0f);
			Blow(FVector(Mid.X, Mid.Y, Floor + 150.0) + Away * Reach * FMath::FRandRange(0.7, 1.05), Away * (0.4 + 0.6 * Much), FMath::Clamp(float(Round) / 9.0f, 4.0f, 16.0f), Much);
		}
		return;
	}
	if (!G.Name.IsEmpty() || G.Many.IsEmpty()) { return; }
	int32 Found = 0;
	for (int32 Try = 0; Try < 60 && Found < 7; Try++)
	{
		const auto& Some = G.Many[FMath::RandHelper(G.Many.Num())]; const UInstancedStaticMeshComponent* C = Some.Key.Get(); if (!C || Some.Value.IsEmpty()) { continue; }
		FVector Spot = C->PerInstanceSMData[Some.Value[FMath::RandHelper(Some.Value.Num())]].Transform.GetOrigin(); const double Off = FVector::Dist2D(Spot, Eye) / 100.0;
		if (Off > 650.0) { continue; }
		FHitResult Hit; if (!GetWorld()->LineTraceSingleByChannel(Hit, FVector(Spot.X, Spot.Y, 40000.0), FVector(Spot.X, Spot.Y, -6000.0), ECC_Visibility)) { continue; }
		Rumble = FMath::Max(Rumble, float(FMath::Clamp(Speed / 25.0, 0.0, 0.7) * (1.0 - Off / 650.0)));
		if (Speed > 1.5) { const double A = FMath::FRand() * 2.0 * PI; Blow(Hit.ImpactPoint + FVector(0.0, 0.0, 200.0), FVector(FMath::Cos(A), FMath::Sin(A), 0.0) * 0.6, 6.0f); }
		Found++;
	}
}

void UBakuFilm::Dust(float Delta)
{
	if (DustPuffs.IsEmpty() || !Camera) { return; }
	if (!DustCloud.IsValid())
	{
		UStaticMesh* Flat = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane")); UMaterialInterface* Paint = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Tyres/M_TyreSmoke.M_TyreSmoke"));
		if (!Flat || !Paint) { DustPuffs.Empty(); return; }
		UInstancedStaticMeshComponent* Made = NewObject<UInstancedStaticMeshComponent>(Camera.Get());
		Made->SetUsingAbsoluteLocation(true); Made->SetUsingAbsoluteRotation(true); Made->SetUsingAbsoluteScale(true);
		Made->SetStaticMesh(Flat); Made->SetMaterial(0, Paint); Made->SetNumCustomDataFloats(2); Made->SetCollisionEnabled(ECollisionEnabled::NoCollision); Made->SetCastShadow(false); Made->SetTranslucentSortPriority(2);
		Made->RegisterComponent(); Camera->AddInstanceComponent(Made);
		TArray<FTransform> None; None.Init(FTransform(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector), MostDust); Made->AddInstances(None, false, true); DustCloud = Made;
	}
	UInstancedStaticMeshComponent* Cloud = DustCloud.Get(); const FVector Eye = Camera->GetActorLocation(); TArray<FTransform> All; All.Init(FTransform(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector), MostDust);
	for (int32 i = 0; i < DustPuffs.Num(); i++)
	{
		FDust& D = DustPuffs[i]; D.Age += Delta; if (D.Age >= D.Life) { continue; }
		D.Moves *= FMath::Exp(-0.9f * Delta); D.At += D.Moves * Delta;
		const float Part = D.Age / D.Life, Size = D.Size * (0.45f + 1.1f * FMath::Sqrt(Part)); const FVector To = (Eye - D.At).GetSafeNormal();
		All[i] = FTransform(FQuat(To, FMath::DegreesToRadians(D.Turn + 12.0f * D.Age)) * FRotationMatrix::MakeFromZX(To, FVector::UpVector).ToQuat(), D.At, FVector(Size, Size, 1.0f));
		// Nobody flies into the middle of a flat cloud: it is gone before.
		const float Off = FMath::Clamp((float(FVector::Dist(Eye, D.At)) - Size * 60.0f) / 2500.0f, 0.0f, 1.0f);
		Cloud->SetCustomDataValue(i, 0, D.Thick * Off * FMath::Min(1.0f, Part * 7.0f) * FMath::Square(1.0f - Part), false); Cloud->SetCustomDataValue(i, 1, D.Seed + D.Age * 0.03f, false);
	}
	Cloud->BatchUpdateInstancesTransforms(0, All, true, true, true);
}
