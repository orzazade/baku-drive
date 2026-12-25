#include "BakuBreak.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "BakuBits.h"
#include "BakuCrash.h"
#include "BakuCrowd.h"
#include "BakuDrive.h"
#include "BakuDrivePawn.h"
#include "BakuDriving.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PlayerController.h"
#include "BakuSounds.h"
#include "BakuTyres.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "PhysicsEngine/BodySetup.h"
#include "PhysicsEngine/PhysicsAsset.h"

namespace
{
	enum class EWhat : uint8 { Tree, Bush, Lamp, Sign, Plank, Box, Stone, Glass, Arm };
	/** `Loses`: the part of its speed the car leaves there. `Wide`: from its middle to its side when the shape has no solid box of its own, centimetres. `Leaf`: the colour of its leaves. */
	struct FKind { const TCHAR* Name; EWhat What; float Loses; float Wide; FLinearColor Leaf; };
	const FLinearColor No(0, 0, 0);
	// The first name that fits counts. What is not here stays solid: walls, kiosks, garages, rails, parked cars, gate posts.
	const FKind Kinds[] = {
		{ TEXT("LightArm"), EWhat::Arm, 0.0f, -1.0f, No },	// hangs on its post and goes with it
		{ TEXT("Wire"), EWhat::Arm, 0.0f, -1.0f, No },	// tears when a pole at one of its ends goes
		{ TEXT("LampRoad"), EWhat::Lamp, 0.12f, 20.0f, No }, { TEXT("Lamp"), EWhat::Lamp, 0.09f, 18.0f, No }, { TEXT("LightPost"), EWhat::Lamp, 0.08f, 15.0f, No }, { TEXT("Lyre"), EWhat::Lamp, 0.09f, 17.0f, No },
		{ TEXT("PoleConcrete"), EWhat::Stone, 0.18f, 18.0f, No }, { TEXT("PoleWood"), EWhat::Tree, 0.14f, 18.0f, No }, { TEXT("Sign"), EWhat::Sign, 0.02f, 8.0f, No },
		{ TEXT("PlaneA"), EWhat::Tree, 0.26f, 29.0f, { 0.12f, 0.20f, 0.035f } }, { TEXT("PlaneB"), EWhat::Tree, 0.26f, 29.0f, { 0.12f, 0.20f, 0.035f } }, { TEXT("Eldar"), EWhat::Tree, 0.20f, 20.0f, { 0.055f, 0.11f, 0.035f } },
		{ TEXT("Olive"), EWhat::Tree, 0.16f, 22.0f, { 0.17f, 0.21f, 0.11f } }, { TEXT("Cypress"), EWhat::Tree, 0.16f, 20.0f, { 0.05f, 0.10f, 0.03f } }, { TEXT("Mulberry"), EWhat::Tree, 0.23f, 29.0f, { 0.10f, 0.20f, 0.03f } },
		{ TEXT("Acacia"), EWhat::Tree, 0.17f, 19.0f, { 0.13f, 0.22f, 0.05f } }, { TEXT("PalmPlanter"), EWhat::Stone, 0.18f, 45.0f, No }, { TEXT("Palm"), EWhat::Tree, 0.20f, 22.0f, { 0.11f, 0.17f, 0.045f } },
		{ TEXT("Bush"), EWhat::Bush, 0.03f, 35.0f, { 0.08f, 0.16f, 0.03f } }, { TEXT("Hedge"), EWhat::Bush, 0.012f, 40.0f, { 0.07f, 0.15f, 0.03f } },
		{ TEXT("BinYard"), EWhat::Box, 0.10f, 60.0f, No }, { TEXT("Bin"), EWhat::Box, 0.03f, 25.0f, No }, { TEXT("Bench"), EWhat::Plank, 0.06f, 55.0f, No }, { TEXT("YardBench"), EWhat::Plank, 0.06f, 55.0f, No },
		{ TEXT("YardTyre"), EWhat::Box, 0.04f, 35.0f, No }, { TEXT("YardFenceLow"), EWhat::Plank, 0.02f, 60.0f, No }, { TEXT("Bollard"), EWhat::Sign, 0.05f, 12.0f, No }, { TEXT("JunctionBox"), EWhat::Box, 0.10f, 40.0f, No },
		{ TEXT("FlowerPot"), EWhat::Stone, 0.08f, 35.0f, No }, { TEXT("PlanterStone"), EWhat::Stone, 0.14f, 55.0f, No }, { TEXT("LightBox"), EWhat::Glass, 0.09f, 45.0f, No },
	};
	constexpr double Cell = 1600.0;
	constexpr int32 MostPieces = 170;
	FIntPoint CellOf(const FVector& At) { return FIntPoint(FMath::FloorToInt32(At.X / Cell), FMath::FloorToInt32(At.Y / Cell)); }
	float Any(float A, float B) { return FMath::FRandRange(A, B); }
}

UBakuBreak::UBakuBreak()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PrePhysics;
}

void UBakuBreak::BeginPlay()
{
	Super::BeginPlay();
	const double Began = FPlatformTime::Seconds();
	const USkeletalMeshComponent* Body = CastChecked<ABakuDrivePawn>(GetOwner())->GetMesh();
	if (const UPhysicsAsset* Solid = Body->GetPhysicsAsset())
	{
		const FBox Box = Solid->CalcAABB(Body, FTransform::Identity);
		if (Box.IsValid && Box.Max.X > 100.0) { Front = Box.Max.X; Tail = Box.Min.X; Broad = FMath::Min(FMath::Max(Box.Max.Y, -Box.Min.Y), 106.0); }	// the box of a turned hull is wider than the car, which is 2 m
	}
	for (TActorIterator<ABakuCrowd> It(GetWorld()); It; ++It)
	{
		const UStaticMesh* Shape = It->Copies->GetStaticMesh();
		if (!Shape) { continue; }
		const FString Name = Shape->GetName();
		int32 Kind = INDEX_NONE;
		for (int32 k = 0; k < UE_ARRAY_COUNT(Kinds); k++) { if (Name.StartsWith(Kinds[k].Name)) { Kind = k; break; } }
		if (Kind == INDEX_NONE) { continue; }
		const uint16 Crowd = Crowds.Add(*It);
		const double Wide = FMath::Max(Kinds[Kind].Wide, 1.0f);
		FBox2D Solid(FVector2D(-Wide, -Wide), FVector2D(Wide, Wide));
		if (const UBodySetup* Setup = Shape->GetBodySetup(); Setup && It->Copies->IsCollisionEnabled() && Setup->AggGeom.BoxElems.Num())
		{
			const FKBoxElem& Box = Setup->AggGeom.BoxElems[0];
			const FVector2D Mid(Box.Center.X, Box.Center.Y), Far(Box.X * 0.5, Box.Y * 0.5);
			Solid = FBox2D(Mid - Far, Mid + Far);
		}
		Solids.Add(Solid);
		const TArray<FInstancedStaticMeshInstanceData>& All = It->Copies->PerInstanceSMData;
		const FTransform Where = It->Copies->GetComponentTransform();
		const bool bWire = Name.StartsWith(TEXT("Wire"));
		const FBox Whole = Shape->GetBoundingBox();
		const double Tip = Whole.Max.X > -Whole.Min.X ? Whole.Max.X : Whole.Min.X;
		for (int32 i = 0; i < All.Num(); i++)
		{
			const FVector Foot = Where.TransformPosition(FVector(All[i].Transform.GetOrigin()));
			Cells.FindOrAdd(CellOf(Foot)).Add({ FVector3f(Foot), i, Crowd, uint8(Kind) });
			if (bWire)
			{
				// A wire is known at both of its ends.
				const FVector End = Where.TransformPosition(FVector(All[i].Transform.TransformPosition(FVector(Tip, 0.0, 0.0))));
				Cells.FindOrAdd(CellOf(End)).Add({ FVector3f(End), i, Crowd, uint8(Kind) });
				continue;
			}
			Breakable++;
		}
	}
	TArray<FAssetData> Found;
	FModuleManager::LoadModuleChecked<FAssetRegistryModule>(TEXT("AssetRegistry")).Get().GetAssetsByPath(TEXT("/Game/Pieces"), Found, true);
	for (const FAssetData& One : Found)
	{
		FString Name, Rest;
		if (!One.AssetName.ToString().Split(TEXT("__"), &Name, &Rest)) { continue; }
		if (UStaticMesh* Shape = Cast<UStaticMesh>(One.GetAsset())) { Shapes.Add(Shape); PiecesOf.FindOrAdd(Name).Add(Shape); }
	}
	Cut = PiecesOf.Num();
	UE_LOG(LogBakuDrive, Log, TEXT("Break: %d things of %d shapes can break, %d of them into %d pieces, made ready in %.0f ms; the car reaches %.0f cm forward, %.0f back, %.0f aside"), Breakable, Crowds.Num(), Cut, Shapes.Num(),
		(FPlatformTime::Seconds() - Began) * 1000.0, Front, -Tail, Broad);
}

bool UBakuBreak::Below(const FVector& At, double& Height) const
{
	// Other trees and lamps are no ground: whatever is in a crowd is looked through.
	FCollisionQueryParams Rule(NAME_None, false, GetOwner());
	for (int32 i = 0; i < 5; i++)
	{
		FHitResult Hit;
		if (!GetWorld()->LineTraceSingleByChannel(Hit, At + FVector(0.0, 0.0, 120.0), At - FVector(0.0, 0.0, 3000.0), ECC_Visibility, Rule)) { return false; }
		if (Hit.GetActor() && Hit.GetActor()->IsA<ABakuCrowd>()) { Rule.AddIgnoredActor(Hit.GetActor()); continue; }
		Height = Hit.ImpactPoint.Z;
		return true;
	}
	return false;
}

void UBakuBreak::Drop(int32 Which)
{
	if (Drawn[Which]) { Drawn[Which]->DestroyComponent(); }
	Drawn.RemoveAt(Which); Pieces.RemoveAt(Which);
}

int32 UBakuBreak::Loose(ABakuCrowd* Crowd, int32 Copy, int32& Number)
{
	Number = 0;
	UInstancedStaticMeshComponent* Copies = Crowd->Copies;
	FTransform At;
	if (!Copies->GetInstanceTransform(Copy, At, true) || At.GetScale3D().IsNearlyZero()) { return INDEX_NONE; }
	UStaticMesh* Whole = Copies->GetStaticMesh();
	TArray<UStaticMesh*> Parts;
	if (const TArray<UStaticMesh*>* Made = PiecesOf.Find(Whole->GetName())) { Parts = *Made; } else { Parts.Add(Whole); }
	while (Pieces.Num() + Parts.Num() > MostPieces)
	{
		// The oldest go first; stumps last, one sees that they are missing.
		int32 Old = Pieces.IndexOfByPredicate([](const FPiece& P) { return !P.bStays; });
		Drop(Old == INDEX_NONE ? 0 : Old);
	}
	const int32 First = Pieces.Num(), Numbers = Copies->NumCustomDataFloats;
	const bool bColours = Numbers > 0 && Copies->PerInstanceSMCustomData.IsValidIndex((Copy + 1) * Numbers - 1);
	const TArray<FStaticMaterial>& Paints = Whole->GetStaticMaterials();
	for (UStaticMesh* Part : Parts)
	{
		UInstancedStaticMeshComponent* Piece = NewObject<UInstancedStaticMeshComponent>(GetOwner());
		Piece->SetupAttachment(GetOwner()->GetRootComponent());
		Piece->SetUsingAbsoluteLocation(true); Piece->SetUsingAbsoluteRotation(true); Piece->SetUsingAbsoluteScale(true);
		Piece->SetStaticMesh(Part);
		// The paint of the whole thing, found by its name.
		const TArray<FStaticMaterial>& Slots = Part->GetStaticMaterials();
		for (int32 m = 0; m < Slots.Num(); m++)
		{
			int32 Same = Paints.IndexOfByPredicate([&](const FStaticMaterial& P) { return P.MaterialSlotName == Slots[m].MaterialSlotName; });
			Piece->SetMaterial(m, Copies->GetMaterial(Same == INDEX_NONE ? FMath::Min(m, Paints.Num() - 1) : Same));
		}
		Piece->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Piece->SetCanEverAffectNavigation(false);
		Piece->SetNumCustomDataFloats(Numbers);
		Piece->SetWorldTransform(At);
		Piece->AddInstance(FTransform::Identity);
		if (bColours) { Piece->SetCustomData(0, MakeArrayView(&Copies->PerInstanceSMCustomData[Copy * Numbers], Numbers), false); }
		Piece->RegisterComponent();
		Drawn.Add(Piece);

		const FBoxSphereBounds Box = Part->GetBounds();
		FPiece& P = Pieces.AddDefaulted_GetRef();
		P.From = At;
		P.Mid = Box.Origin * At.GetScale3D();
		P.Reach = Box.BoxExtent * At.GetScale3D().GetAbs();
		P.Turned = At.GetRotation();
		P.At = At.GetLocation() + P.Turned.RotateVector(P.Mid);
		P.bStays = Part->GetName().EndsWith(TEXT("s"));
	}
	Number = Parts.Num();
	// Without a new start of all copies: some shapes have a hundred thousand.
	Copies->UpdateInstanceTransform(Copy, FTransform(At.GetRotation(), At.GetLocation(), FVector::ZeroVector), true, false, true);
	return First;
}

int32 UBakuBreak::Tied(const FVector& Foot) const
{
	int32 Number = 0;
	const FIntPoint Here = CellOf(Foot);
	for (int32 x = -1; x <= 1; x++)
	{
		for (int32 y = -1; y <= 1; y++)
		{
			const TArray<FThing>* In = Cells.Find(Here + FIntPoint(x, y));
			for (int32 i = 0; In && i < In->Num(); i++)
			{
				const FThing& Wire = (*In)[i];
				const UInstancedStaticMeshComponent* Copies = Crowds[Wire.Crowd]->Copies;
				FTransform At;
				Number += Kinds[Wire.Kind].What == EWhat::Arm && FVector::Dist2D(Foot, FVector(Wire.Foot)) <= 60.0 && Copies->GetStaticMesh()->GetName().StartsWith(TEXT("Wire"))
					&& Copies->GetInstanceTransform(Wire.Copy, At, true) && !At.GetScale3D().IsNearlyZero();
			}
		}
	}
	return Number;
}

int32 UBakuBreak::Tear(const FVector& Foot)
{
	int32 Gone = 0;
	const FIntPoint Here = CellOf(Foot);
	for (int32 x = -1; x <= 1; x++)
	{
		for (int32 y = -1; y <= 1; y++)
		{
			TArray<FThing>* In = Cells.Find(Here + FIntPoint(x, y));
			for (int32 i = In ? In->Num() - 1 : -1; i >= 0; i--)
			{
				const FThing Wire = (*In)[i];
				UInstancedStaticMeshComponent* Copies = Crowds[Wire.Crowd]->Copies;
				if (Kinds[Wire.Kind].What != EWhat::Arm || FVector::Dist2D(Foot, FVector(Wire.Foot)) > 60.0 || !Copies->GetStaticMesh()->GetName().StartsWith(TEXT("Wire"))) { continue; }
				In->RemoveAtSwap(i);
				FTransform At;
				// Its other end may have gone before.
				if (!Copies->GetInstanceTransform(Wire.Copy, At, true) || At.GetScale3D().IsNearlyZero()) { continue; }
				Copies->UpdateInstanceTransform(Wire.Copy, FTransform(At.GetRotation(), At.GetLocation(), FVector::ZeroVector), true, false, true);
				Gone++;
			}
		}
	}
	return Gone;
}

void UBakuBreak::Break(const FThing& Thing, const FVector& Moves)
{
	const double Began = FPlatformTime::Seconds();
	const FKind& Kind = Kinds[Thing.Kind];
	ABakuCrowd* Crowd = Crowds[Thing.Crowd];
	const FVector Foot(Thing.Foot);
	int32 Number = 0;
	int32 First = Loose(Crowd, Thing.Copy, Number);
	if (First == INDEX_NONE) { return; }
	const FString Name = Crowd->Copies->GetStaticMesh()->GetName();
	if (FCString::Strcmp(Kind.Name, TEXT("LightPost")) == 0)
	{
		// The arms of a traffic light are shapes of their own.
		const FIntPoint Here = CellOf(Foot);
		for (int32 x = -1; x <= 1; x++)
		{
			for (int32 y = -1; y <= 1; y++)
			{
				TArray<FThing>* In = Cells.Find(Here + FIntPoint(x, y));
				for (int32 i = In ? In->Num() - 1 : -1; i >= 0; i--)
				{
					const FThing Arm = (*In)[i];
					if (Kinds[Arm.Kind].What != EWhat::Arm || FVector::Dist2D(Foot, FVector(Arm.Foot)) > 60.0) { continue; }
					int32 More = 0;
					const int32 Was = Pieces.Num();
					if (Loose(Crowds[Arm.Crowd], Arm.Copy, More) != INDEX_NONE) { Number += More; First = Pieces.Num() - Number; }
					In->RemoveAtSwap(i);
				}
			}
		}
	}

	const int32 Torn = FCString::Strncmp(Kind.Name, TEXT("Pole"), 4) == 0 ? Tear(Foot) : 0;

	const FVector Way = Moves.GetSafeNormal2D(), Side(-Way.Y, Way.X, 0.0), Up = FVector::UpVector;
	const float Speed = Moves.Size2D() / 100.0f, Hard = FMath::Clamp(Speed / 22.0f, 0.25f, 1.3f);
	double Floor = Foot.Z;
	Below(Foot + FVector(0.0, 0.0, 20.0), Floor);
	const FVector Tips = FVector::CrossProduct(Way, Up);	// round this the low end goes forward and the top comes back over the car
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	UBakuBits* Bits = Car->GetBits();
	FVector Crown = Foot; double Highest = 0.0;
	for (int32 i = First; i < First + Number; i++)
	{
		FPiece& P = Pieces[i];
		P.Floor = Floor; P.bFloor = true;
		const double High = P.At.Z - Foot.Z;
		if (High > Highest) { Highest = High; Crown = P.At; }
		if (P.bStays) { P.bRests = true; continue; }
		const FVector Out = (P.At - Foot).GetSafeNormal2D();
		P.Axis = (Tips + FMath::VRand() * 0.45).GetSafeNormal();
		if (High < 220.0 || Kind.What == EWhat::Plank || Kind.What == EWhat::Box || Kind.What == EWhat::Glass || Kind.What == EWhat::Stone || Kind.What == EWhat::Bush)
		{
			// Where the car hits: thrown ahead of it and to the sides, turning over.
			P.Moves = Moves * Any(0.65f, 1.2f) + Side * Any(-0.32f, 0.32f) * Moves.Size2D() + Out * Any(60.0f, 260.0f) + Up * (Any(160.0f, 420.0f) + 9.0f * Speed);
			P.Spin = Any(3.0f, 9.0f) * FMath::Max(Hard, 0.5f);
		}
		else
		{
			// Above the blow: it lags behind, breaks apart and comes down, some of it over the car.
			P.Moves = Moves * Any(0.12f, 0.42f) + Out * Any(80.0f, 300.0f) * Hard + Up * Any(20.0f, 260.0f) * Hard;
			P.Spin = Any(0.5f, 2.4f) * Hard + (Kind.What == EWhat::Lamp ? 0.6f : 0.0f);
		}
		P.Soft = Kind.What == EWhat::Tree && P.Reach.GetMin() > 45.0 ? 0.35f : Kind.What == EWhat::Bush ? 0.4f : 0.85f;
	}

	// What flies about, the dust and the sound, each to its stuff.
	const FVector Blow = Foot + Up * 55.0;
	const FLinearColor Wood(0.46f, 0.30f, 0.16f), Grey(0.33f, 0.32f, 0.30f), Hot(1.0f, 0.55f, 0.16f), Pane(0.72f, 0.80f, 0.80f);
	const float Loud = FMath::Clamp(0.35f + Speed / 26.0f, 0.4f, 1.0f);
	int32 Dust = 0;
	switch (Kind.What)
	{
	case EWhat::Tree:
		Bits->Throw(UBakuBits::Splinter, int32(45 + 45 * Hard), Blow, FVector(22, 22, 40), Moves * 0.75, 420.0f * Hard + 120.0f, Floor, Wood);
		if (Kind.Leaf.G > 0.0f)
		{
			for (int32 i = First; i < First + Number; i++)
			{
				const FPiece& P = Pieces[i];
				if (P.At.Z - Foot.Z > 200.0 && P.Reach.GetMin() > 30.0) { Bits->Throw(UBakuBits::Leaf, 26, P.At, P.Reach * 0.9, Moves * 0.35, 300.0f * Hard + 60.0f, Floor, Kind.Leaf); }
			}
		}
		Dust = 5;
		BakuSounds::Play(this, TEXT("tree"), Loud, Highest > 700.0 ? 0.85f : 1.05f);
		break;
	case EWhat::Bush:
		Bits->Throw(UBakuBits::Leaf, 34, Foot + Up * 60.0, FVector(50, 50, 40), Moves * 0.5, 380.0f * Hard + 80.0f, Floor, Kind.Leaf);
		Bits->Throw(UBakuBits::Splinter, 7, Foot + Up * 40.0, FVector(30, 30, 20), Moves * 0.6, 260.0f, Floor, Wood * 0.6f);
		BakuSounds::Play(this, TEXT("bush"), Loud * 0.8f);
		break;
	case EWhat::Lamp:
		Bits->Throw(UBakuBits::Spark, int32(40 + 60 * Hard), Blow, FVector(12, 12, 25), Moves * 0.8, 620.0f * Hard + 160.0f, Floor, Hot);
		Bits->Throw(UBakuBits::Glass, 75, Crown, FVector(70, 70, 25), Moves * 0.3, 300.0f, Floor, Pane);
		Bits->Throw(UBakuBits::Spark, 26, Crown, FVector(40, 40, 15), Moves * 0.2, 260.0f, Floor, FLinearColor(0.7f, 0.85f, 1.0f));
		Dust = 2;
		BakuSounds::Play(this, TEXT("lamp"), Loud, Highest > 700.0 ? 0.9f : 1.05f);
		break;
	case EWhat::Sign:
		Bits->Throw(UBakuBits::Spark, 22, Foot + Up * 30.0, FVector(8, 8, 15), Moves * 0.8, 380.0f, Floor, Hot);
		BakuSounds::Play(this, TEXT("sign"), Loud * 0.8f);
		break;
	case EWhat::Plank:
		Bits->Throw(UBakuBits::Splinter, 60, Foot + Up * 40.0, FVector(60, 60, 25), Moves * 0.8, 420.0f * Hard + 100.0f, Floor, Wood);
		Dust = 1;
		BakuSounds::Play(this, TEXT("plank"), Loud);
		break;
	case EWhat::Box:
		Bits->Throw(UBakuBits::Spark, 34, Foot + Up * 40.0, FVector(30, 30, 30), Moves * 0.8, 460.0f, Floor, Hot);
		Bits->Throw(UBakuBits::Splinter, 14, Foot + Up * 50.0, FVector(30, 30, 30), Moves * 0.8, 320.0f, Floor, Grey);
		BakuSounds::Play(this, TEXT("box"), Loud);
		break;
	case EWhat::Stone:
		Bits->Throw(UBakuBits::Splinter, 80, Foot + Up * 45.0, FVector(35, 35, 35), Moves * 0.75, 420.0f * Hard + 100.0f, Floor, Grey);
		Dust = 6;
		BakuSounds::Play(this, TEXT("stone"), Loud);
		break;
	default:
		Bits->Throw(UBakuBits::Glass, 150, Foot + Up * 130.0, FVector(70, 70, 70), Moves * 0.7, 460.0f * Hard + 120.0f, Floor, Pane);
		Bits->Throw(UBakuBits::Spark, 30, Foot + Up * 110.0, FVector(50, 50, 50), Moves * 0.6, 380.0f, Floor, FLinearColor(0.7f, 0.85f, 1.0f));
		Dust = 1;
		BakuSounds::Play(this, TEXT("glass"), Loud);
	}
	if (Torn)
	{
		// The wires snap: blue sparks rain from the top of the pole.
		const FLinearColor Blue(0.55f, 0.8f, 1.0f);
		Bits->Throw(UBakuBits::Spark, 90, Foot + Up * 760.0, FVector(60, 60, 20), Moves * 0.15, 420.0f, Floor, Blue);
		Bits->Throw(UBakuBits::Spark, 40, Foot + Up * 640.0, FVector(20, 20, 40), Moves * 0.3, 260.0f, Floor, Blue);
	}
	if (Dust) { Car->GetTyres()->Burst(Blow, Moves, Dust); }

	const FVector Now = Car->GetMesh()->GetPhysicsLinearVelocity();
	Car->GetMesh()->SetPhysicsLinearVelocity(FVector(Now.X * (1.0 - Kind.Loses), Now.Y * (1.0 - Kind.Loses), Now.Z));
	if (Kind.Loses > 0.025f) { Car->GetCrash()->Shake(FMath::Clamp(Speed * Kind.Loses * 3.2f, 1.0f, 12.0f)); }
	Count++;
	Last = Name;
	const float Took = (FPlatformTime::Seconds() - Began) * 1000.0;
	Slowest = FMath::Max(Slowest, Took);
	UE_LOG(LogBakuDrive, Log, TEXT("Break: %s at %.0f km/h, x %.0f y %.0f, %d pieces, %.1f ms"), *Last, Speed * 3.6f, Foot.X / 100.0, -Foot.Y / 100.0, Number, Took);
}

void UBakuBreak::Move(float Delta)
{
	Delta = FMath::Min(Delta, 0.05f);
	const USkeletalMeshComponent* Body = CastChecked<ABakuDrivePawn>(GetOwner())->GetMesh();
	const FVector Car = Body->GetComponentLocation(), Goes = Body->GetPhysicsLinearVelocity();
	const bool bFast = Goes.Size2D() > 350.0;
	const APlayerController* Player = GetWorld()->GetFirstPlayerController();
	const FVector Eye = Player && Player->PlayerCameraManager ? Player->PlayerCameraManager->GetCameraLocation() : Car + FVector(0.0, 0.0, 1.0e5);
	for (int32 i = Pieces.Num() - 1; i >= 0; i--)
	{
		FPiece& P = Pieces[i];
		P.Age += Delta;
		if (P.bRests)
		{
			if (P.bStays) { continue; }
			// Gone when it is old and far away. The car kicks what still lies there.
			const double Far = FVector::Dist2D(P.At, Car);
			if (P.Age > 25.0f && Far > 5000.0) { Drop(i); continue; }
			if (!bFast || P.Age < 1.0f || Far > 150.0 + P.Reach.GetMin() || FMath::Abs(P.At.Z - Car.Z) > 200.0) { continue; }
			P.Moves = Goes * Any(0.55f, 0.95f) + (P.At - Car).GetSafeNormal2D() * Any(80.0f, 260.0f) + FVector(0.0, 0.0, Any(120.0f, 300.0f));
			P.Axis = FMath::VRand(); P.Spin = Any(3.0f, 8.0f); P.bRests = false; P.Look = 0.0f;
		}
		if (P.Age > 60.0f && !P.bStays) { Drop(i); continue; }
		P.Look -= Delta;
		if (P.Look <= 0.0f)
		{
			P.Look = 0.08f;
			double Height = 0.0;
			P.bFloor = Below(P.At, Height);
			if (P.bFloor) { P.Floor = Height; }
			// A house in the way throws it back a little.
			FHitResult Wall;
			const FCollisionQueryParams Rule(NAME_None, false, GetOwner());
			if (P.Moves.SizeSquared2D() > 90000.0 && GetWorld()->LineTraceSingleByChannel(Wall, P.At, P.At + P.Moves * 0.1, ECC_Visibility, Rule) && FMath::Abs(Wall.ImpactNormal.Z) < 0.5 && !(Wall.GetActor() && Wall.GetActor()->IsA<ABakuCrowd>()))
			{
				const double In = FVector::DotProduct(P.Moves, Wall.ImpactNormal);
				if (In < 0.0) { P.Moves -= Wall.ImpactNormal * In * 1.3; P.Moves *= 0.7; }
			}
		}
		P.Moves.Z -= 980.0 * Delta;
		P.Moves *= FMath::Exp(-0.12f * Delta);
		P.At += P.Moves * Delta;
		P.Turned = (FQuat(P.Axis, P.Spin * Delta) * P.Turned).GetNormalized();
		if (!P.bFloor && P.Age > 8.0f) { Drop(i); continue; }
		// How far down it reaches as it is turned now.
		const FVector X = P.Turned.GetAxisX(), Y = P.Turned.GetAxisY(), Z = P.Turned.GetAxisZ();
		const double Down = (FMath::Abs(X.Z) * P.Reach.X + FMath::Abs(Y.Z) * P.Reach.Y + FMath::Abs(Z.Z) * P.Reach.Z) * P.Soft;
		if (P.bFloor && P.At.Z - Down < P.Floor)
		{
			P.At.Z = P.Floor + Down;
			const double Hits = -P.Moves.Z;
			P.Moves = FVector(P.Moves.X * FMath::Exp(-3.5f * Delta) * (Hits > 150.0 ? 0.75 : 1.0), P.Moves.Y * FMath::Exp(-3.5f * Delta) * (Hits > 150.0 ? 0.75 : 1.0), Hits > 150.0 ? Hits * 0.28 * P.Soft : 0.0);
			P.Spin *= Hits > 150.0 ? 0.6f : FMath::Exp(-5.0f * Delta);
			// It comes to lie: its longest side goes down flat.
			const FVector Long = P.Reach.X >= P.Reach.Y && P.Reach.X >= P.Reach.Z ? X : P.Reach.Y >= P.Reach.Z ? Y : Z;
			const FVector Flat = Long.GetSafeNormal2D();
			if (!Flat.IsNearlyZero()) { P.Turned = FQuat::Slerp(FQuat::Identity, FQuat::FindBetweenNormals(Long, Flat), FMath::Min(1.0f, 5.0f * Delta)) * P.Turned; }
			if (P.Moves.SizeSquared() < 900.0 && FMath::Abs(P.Spin) < 0.25f && FMath::Abs(Long.Z) < 0.06) { P.bRests = true; }
			if (P.Age > 6.0f && P.Moves.SizeSquared() < 2500.0) { P.bRests = true; }
		}
		Drawn[i]->SetWorldLocationAndRotationNoPhysics(P.At - P.Turned.RotateVector(P.Mid), P.Turned.Rotator());
		// A trunk that flies at the camera would fill the picture: right before it a piece is not drawn.
		const FVector From = P.Turned.UnrotateVector(Eye - P.At).GetAbs() - P.Reach;
		const bool bClear = P.bRests || FVector(FMath::Max(From.X, 0.0), FMath::Max(From.Y, 0.0), FMath::Max(From.Z, 0.0)).SizeSquared() > FMath::Square(180.0);
		if (Drawn[i]->GetVisibleFlag() != bClear) { Drawn[i]->SetVisibility(bClear); }
	}
}

bool UBakuBreak::Meets(const FThing& Thing, const FVector& At, const FVector& Nose, const FVector& Side, double More) const
{
	// Two boxes seen from above, the car and the thing. They touch when no side of either lies between them.
	FTransform Stands;
	if (!Crowds[Thing.Crowd]->Copies->GetInstanceTransform(Thing.Copy, Stands, true)) { return false; }
	const FVector Scale = Stands.GetScale3D();
	const FBox2D& Box = Solids[Thing.Crowd];
	const FVector2D Mid = Box.GetCenter(), Half = Box.GetExtent();
	const FVector Middle = Stands.TransformPosition(FVector(Mid.X, Mid.Y, 0.0));
	const FVector U = Stands.GetUnitAxis(EAxis::X).GetSafeNormal2D(), V(-U.Y, U.X, 0.0);
	const double Hu = Half.X * FMath::Abs(Scale.X), Hv = Half.Y * FMath::Abs(Scale.Y);
	const FVector Own = At + Nose * (Front + Tail) * 0.5, To = Middle - Own;
	const double Length = (Front - Tail) * 0.5 + More, Width = Broad + More;
	auto Apart = [&](const FVector& Axis) { return FMath::Abs(FVector::DotProduct(To, Axis)) > FMath::Abs(FVector::DotProduct(Nose, Axis)) * Length + FMath::Abs(FVector::DotProduct(Side, Axis)) * Width + FMath::Abs(FVector::DotProduct(U, Axis)) * Hu + FMath::Abs(FVector::DotProduct(V, Axis)) * Hv; };
	return !Apart(Nose) && !Apart(Side) && !Apart(U) && !Apart(V);
}

void UBakuBreak::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	Move(Delta);
	const ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	const USkeletalMeshComponent* Body = Car->GetMesh();
	const FVector Moves = Body->GetPhysicsLinearVelocity(), At = Body->GetComponentLocation();
	const FVector Nose = Body->GetForwardVector().GetSafeNormal2D(), Side(-Nose.Y, Nose.X, 0.0);
	const double Fast = Moves.Size2D();
	Pushing = Fast < 330.0 && Car->GetDriving()->IsPushing() ? Pushing + Delta : 0.0f;
	const bool bPushes = Pushing > 0.5f;
	if (Fast < 330.0 && !bPushes) { return; }
	// Where the car will be two and a half pictures from now, so the way is free before the physics gets there.
	const double Reach = FMath::Min(Fast * Delta * 2.5, 400.0);
	const FVector Way = Fast > 50.0 ? Moves.GetSafeNormal2D() : Nose * (Car->GetDriving()->GasPressed() > 0.5f ? 1.0 : -1.0);
	const FIntPoint Here = CellOf(At);
	TArray<FThing, TInlineAllocator<8>> Hit;
	for (int32 x = -1; x <= 1; x++)
	{
		for (int32 y = -1; y <= 1; y++)
		{
			TArray<FThing>* In = Cells.Find(Here + FIntPoint(x, y));
			for (int32 i = In ? In->Num() - 1 : -1; i >= 0; i--)
			{
				const FThing& Thing = (*In)[i];
				const FVector To = FVector(Thing.Foot) - At;
				if (Kinds[Thing.Kind].Wide < 0.0f || FMath::Abs(To.Z) > 170.0 || To.SizeSquared2D() > FMath::Square(900.0)) { continue; }
				// Now, and on every half metre of the next stretch.
				bool bMeets = false;
				for (double d = 0.0; d <= Reach + 49.0 && !bMeets; d += 50.0) { bMeets = Meets(Thing, At + Way * FMath::Min(d, Reach), Nose, Side, bPushes ? 25.0 : 5.0); }
				if (bMeets) { Hit.Add(Thing); In->RemoveAtSwap(i); }
			}
		}
	}
	const FVector Push = Fast < 330.0 ? Way * 330.0 : FVector(Moves.X, Moves.Y, 0.0);
	for (const FThing& Thing : Hit) { Break(Thing, Push); }
}

TArray<FTransform> UBakuBreak::Find(const FString& Name) const
{
	TArray<FTransform> All;
	for (const TPair<FIntPoint, TArray<FThing>>& In : Cells)
	{
		for (const FThing& Thing : In.Value)
		{
			FTransform At;
			if (Crowds[Thing.Crowd]->Copies->GetStaticMesh()->GetName().StartsWith(Name) && Crowds[Thing.Crowd]->Copies->GetInstanceTransform(Thing.Copy, At, true)) { All.Add(At); }
		}
	}
	return All;
}

FVector2D UBakuBreak::Half(const FString& Name) const
{
	for (int32 i = 0; i < Crowds.Num(); i++) { if (Crowds[i]->Copies->GetStaticMesh()->GetName().StartsWith(Name)) { return Solids[i].GetExtent(); } }
	return FVector2D::ZeroVector;
}

bool UBakuBreak::Stands(const FString& Name, const FVector& Foot) const
{
	for (const ABakuCrowd* Crowd : Crowds)
	{
		if (!Crowd->Copies->GetStaticMesh()->GetName().StartsWith(Name)) { continue; }
		for (int32 i = 0; i < Crowd->Copies->GetInstanceCount(); i++)
		{
			FTransform At;
			if (!Crowd->Copies->GetInstanceTransform(i, At, true) || FVector::DistSquared2D(At.GetLocation(), Foot) > 400.0) { continue; }
			if (!At.GetScale3D().IsNearlyZero()) { return true; }
			const TArray<FBodyInstance*>& Bodies = Crowd->Copies->GetInstanceBodies();
			if (Bodies.IsValidIndex(i) && Bodies[i] && Bodies[i]->IsValidBodyInstance()) { return true; }
		}
	}
	return false;
}

int32 UBakuBreak::Lost() const
{
	int32 Number = 0;
	for (const FPiece& P : Pieces)
	{
		double Height = 0.0;
		if (P.bStays || !P.bRests) { continue; }
		const bool bGood = Below(P.At, Height) && P.At.Z - Height > -30.0 && P.At.Z - Height < P.Reach.GetMax() + 40.0;
		Number += bGood ? 0 : 1;
	}
	return Number;
}
