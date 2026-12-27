#include "BakuDents.h"
#include "BakuDrive.h"
#include "Components/StaticMeshComponent.h"
#include "AssetRegistry/AssetData.h"
#include "AssetRegistry/IAssetRegistry.h"
#include "Materials/MaterialInterface.h"
#include "UObject/Package.h"

namespace
{
	/** Each plain paint and its soft copy, and the way back. */
	TMap<FName, TWeakObjectPtr<UMaterialInterface>> Soft, Plain;

	/** w of a dent: a tenth of a cm deep each 32, how wide each 8, and the way into the car as an angle below 8. */
	FVector4f Pack(const FVector& At, float Way, float Deep, int32 Wide)
	{
		return FVector4f(FVector3f(At), FMath::FloorToFloat(Deep * 10.0f) * 32.0f + Wide * 8.0f + FMath::Fmod(Way + UE_TWO_PI, UE_TWO_PI));
	}
	float DeepOf(const FVector4f& D) { return FMath::FloorToFloat(D.W / 32.0f) * 0.1f; }
	int32 WideOf(const FVector4f& D) { return FMath::FloorToInt(FMath::Fmod(D.W, 32.0f) / 8.0f); }
	float WayOf(const FVector4f& D) { return FMath::Fmod(D.W, 8.0f); }
}

float BakuDents::Depth(float Speed, EWide Wide)
{
	// Measured on real cars: about 60 cm at 56 km/h against a wall. A little less here: behind the wheel it has to look bent, not flat.
	switch (Wide)
	{
	case EWide::Wall: return FMath::Clamp((Speed - 1.2f) * 2.6f, 0.0f, 45.0f);
	case EWide::Car: return FMath::Clamp((Speed - 1.5f) * 1.7f, 0.0f, 34.0f);
	default: return FMath::Clamp((Speed - 2.0f) * 1.3f, 0.0f, 26.0f);
	}
}

void BakuDents::Add(TArray<FVector4f>& Dents, const FVector& At, const FVector& Into, float Deep, EWide Wide, bool bLong)
{
	if (Deep < 1.0f) { return; }
	const FVector Way = Into.GetSafeNormal2D();
	if (Way.IsNearlyZero()) { return; }
	// Beside the seats there is no room for a deep one: the nose and the tail are made to fold, the doors are not. `bLong`: the car lies along y, else along x.
	const float Along = FMath::Abs(bLong ? Way.Y : Way.X), Room = FMath::Lerp(18.0f, 45.0f, FMath::Square(Along));
	Deep = FMath::Min(Deep, Room);
	const float Turn = FMath::Atan2(Way.Y, Way.X);
	for (FVector4f& One : Dents)
	{
		if (FVector::Dist2D(FVector(One.X, One.Y, 0.0), At) > 45.0 || FMath::Cos(WayOf(One) - Turn) < 0.7f) { continue; }
		const float Both = FMath::Min(FMath::Sqrt(FMath::Square(DeepOf(One)) + FMath::Square(Deep)), Room);
		// The wider one of the two wins, and the deeper one says where and which way.
		const bool bOld = DeepOf(One) >= Deep;
		One = Pack(bOld ? FVector(One.X, One.Y, One.Z) : At, bOld ? WayOf(One) : Turn, Both, FMath::Max(WideOf(One), int32(Wide)));
		return;
	}
	const FVector4f New = Pack(At, Turn, Deep, int32(Wide));
	if (Dents.Num() < Most) { Dents.Add(New); return; }
	int32 Least = 0;
	for (int32 i = 1; i < Dents.Num(); i++) { if (DeepOf(Dents[i]) < DeepOf(Dents[Least])) { Least = i; } }
	if (DeepOf(Dents[Least]) < Deep) { Dents[Least] = New; }
}

void BakuDents::Show(USceneComponent* Whole, const TArray<FVector4f>& Dents)
{
	if (!Whole) { return; }
	const auto Bend = [&](UMeshComponent* Shape, const FTransform& Part)
	{
		const TMap<FName, TWeakObjectPtr<UMaterialInterface>>& Wanted = Dents.Num() ? Soft : Plain;
		for (int32 m = 0; m < Shape->GetNumMaterials(); m++)
		{
			const UMaterialInterface* Now = Shape->GetMaterial(m);
			const TWeakObjectPtr<UMaterialInterface>* Other = Now ? Wanted.Find(Now->GetPackage()->GetFName()) : nullptr;
			if (Other && Other->IsValid()) { Shape->SetMaterial(m, Other->Get()); }
		}
		for (int32 i = 0; i < Most; i++)
		{
			FVector4f D(0.0f, 0.0f, 0.0f, 0.0f);
			if (Dents.IsValidIndex(i))
			{
				const FVector Way = Part.InverseTransformVectorNoScale(FVector(FMath::Cos(WayOf(Dents[i])), FMath::Sin(WayOf(Dents[i])), 0.0));
				D = Pack(Part.InverseTransformPosition(FVector(Dents[i].X, Dents[i].Y, Dents[i].Z)), FMath::Atan2(Way.Y, Way.X), DeepOf(Dents[i]), WideOf(Dents[i]));
			}
			Shape->SetCustomPrimitiveDataVector4(First + i * 4, FVector4(D));
		}
	};
	if (UStaticMeshComponent* Self = Cast<UStaticMeshComponent>(Whole)) { Bend(Self, FTransform::Identity); }
	TArray<USceneComponent*> Parts;
	Whole->GetChildrenComponents(true, Parts);
	for (USceneComponent* One : Parts)
	{
		// Only plain shapes: marks on the road, smoke and what flies off are heaps of copies.
		if (One && One->GetClass() == UStaticMeshComponent::StaticClass()) { Bend(CastChecked<UStaticMeshComponent>(One), One->GetComponentTransform().GetRelativeTransform(Whole->GetComponentTransform())); }
	}
}

void BakuDents::Load(TArray<TObjectPtr<UMaterialInterface>>& Held)
{
	Soft.Reset();
	Plain.Reset();
	// "Kit_" is a paint of the cars of the street, "Own_" one of the sports car.
	const TPair<const TCHAR*, const TCHAR*> Folders[] = { { TEXT("Kit_"), TEXT("/Game/City/Kits/Cars/") }, { TEXT("Own_"), TEXT("/Game/Vehicles/SportsCar/Materials/") } };
	TArray<FAssetData> All;
	IAssetRegistry::GetChecked().ScanPathsSynchronous({ TEXT("/Game/Dents") });
	IAssetRegistry::GetChecked().GetAssetsByPath(TEXT("/Game/Dents"), All);
	for (const FAssetData& One : All)
	{
		FString Name = One.AssetName.ToString();
		for (const auto& Folder : Folders)
		{
			if (!Name.StartsWith(Folder.Key)) { continue; }
			const FString From = Folder.Value + Name.RightChop(FCString::Strlen(Folder.Key));
			UMaterialInterface* A = LoadObject<UMaterialInterface>(nullptr, *From, nullptr, LOAD_Quiet | LOAD_NoWarn);
			UMaterialInterface* B = Cast<UMaterialInterface>(One.GetAsset());
			if (!A || !B) { continue; }
			Soft.Add(A->GetPackage()->GetFName(), B);
			Plain.Add(B->GetPackage()->GetFName(), A);
			Held.Add(A);
			Held.Add(B);
		}
	}
	UE_LOG(LogBakuDrive, Log, TEXT("Dents: %d paints can bend"), Soft.Num());
}
