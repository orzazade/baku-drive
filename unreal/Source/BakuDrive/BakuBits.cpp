#include "BakuBits.h"
#include "BakuDrive.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
	const int32 Most[UBakuBits::Kinds] = { 320, 620, 220, 260 };
}

UBakuBits::UBakuBits()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube")), Plane(TEXT("/Engine/BasicShapes/Plane.Plane"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Chip(TEXT("/Game/Pieces/M_BitChip.M_BitChip")), Green(TEXT("/Game/Pieces/M_BitLeaf.M_BitLeaf")), Hot(TEXT("/Game/Pieces/M_BitSpark.M_BitSpark")), Clear(TEXT("/Game/Pieces/M_BitGlass.M_BitGlass"));
	Shapes = { Cube.Object, Plane.Object, Cube.Object, Plane.Object };
	Paints = { Chip.Object, Green.Object, Hot.Object, Clear.Object };
}

void UBakuBits::BeginPlay()
{
	Super::BeginPlay();
	for (int32 k = 0; k < Kinds; k++)
	{
		if (!Shapes[k] || !Paints[k]) { UE_LOG(LogBakuDrive, Warning, TEXT("Bits: no paints, run tools/unreal_pieces.py")); SetComponentTickEnabled(false); Drawn.Reset(); return; }
		UInstancedStaticMeshComponent* One = NewObject<UInstancedStaticMeshComponent>(GetOwner());
		One->SetupAttachment(GetOwner()->GetRootComponent());
		One->SetUsingAbsoluteLocation(true); One->SetUsingAbsoluteRotation(true); One->SetUsingAbsoluteScale(true);
		One->SetStaticMesh(Shapes[k]); One->SetMaterial(0, Paints[k]);
		One->SetNumCustomDataFloats(4);
		One->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		One->SetCanEverAffectNavigation(false);
		One->SetCastShadow(k == Splinter);
		One->bAffectDistanceFieldLighting = false;
		One->RegisterComponent();
		TArray<FTransform> None;
		None.Init(FTransform(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector), Most[k]);
		One->AddInstances(None, false, true);
		// While nothing flies they are not there at all: a thousand moving copies cost the shadows something in every picture.
		One->SetVisibility(false);
		Drawn.Add(One);
		Bits[k].SetNum(Most[k]);
	}
}

void UBakuBits::Throw(EKind Kind, int32 Number, const FVector& At, const FVector& Box, const FVector& Moves, float Apart, float Floor, const FLinearColor& Colour)
{
	if (!Drawn.IsValidIndex(Kind)) { return; }
	auto Any = [](float A, float B) { return FMath::FRandRange(A, B); };
	for (int32 i = 0; i < Number; i++)
	{
		const int32 Which = Next[Kind];
		Next[Kind] = (Which + 1) % Most[Kind];
		FBit& B = Bits[Kind][Which];
		const FVector Off(Any(-1, 1), Any(-1, 1), Any(-1, 1));
		B.At = At + Off * Box;
		B.At.Z = FMath::Max(B.At.Z, Floor + 4.0);
		// Away from the middle, along with the blow, and up: some fast, most slow.
		B.Moves = Moves * Any(0.25f, 1.15f) + (Off.GetSafeNormal() + FVector(0.0, 0.0, 0.5)) * Apart * FMath::Square(Any(0.45f, 1.25f));
		B.Turned = FRotator(Any(0, 360), Any(0, 360), Any(0, 360)).Quaternion();
		B.Axis = FMath::VRand();
		B.Age = 0.0f; B.Floor = Floor; B.Phase = Any(0.0f, 6.28f); B.bLies = false;
		float Light = Any(0.65f, 1.35f), Extra = FMath::FRand();
		switch (Kind)
		{
		case Splinter: { const float Long = FMath::Square(Any(0.32f, 0.85f)); B.Size = FVector3f(Long * 0.7f, Any(0.012f, 0.045f), Any(0.008f, 0.03f)); B.Spin = Any(6.0f, 26.0f); B.Life = Any(6.0f, 10.0f); break; }
		case Leaf: { const float Big = Any(0.09f, 0.2f); B.Size = FVector3f(Big * 0.7f, Big, 1.0f); B.Spin = Any(3.0f, 9.0f); B.Life = Any(7.0f, 12.0f); break; }
		case Spark: B.Size = FVector3f(1.0f, 0.007f, 0.007f); B.Spin = 0.0f; B.Life = Any(0.25f, 0.95f); Light = 1.0f; Extra = 1.0f; break;
		default: { const float Big = Any(0.02f, 0.075f); B.Size = FVector3f(Big, Big * Any(0.6f, 1.4f), 1.0f); B.Spin = Any(8.0f, 30.0f); B.Life = Any(5.0f, 9.0f); break; }
		}
		const float Numbers[4] = { Colour.R * Light, Colour.G * Light, Colour.B * Light, Extra };
		Drawn[Kind]->SetCustomData(Which, MakeArrayView(Numbers, 4), false);
		Thrown++;
	}
	if (!bAny[Kind]) { Drawn[Kind]->SetVisibility(true); }
	bAny[Kind] = true;
}

void UBakuBits::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	Delta = FMath::Min(Delta, 0.05f);
	TArray<FTransform> All;
	for (int32 k = 0; k < Drawn.Num(); k++)
	{
		if (!bAny[k]) { continue; }
		bool bLeft = false;
		All.Reset(Most[k]);
		for (FBit& B : Bits[k])
		{
			B.Age += Delta;
			if (B.Age >= B.Life) { All.Emplace(FQuat::Identity, B.At, FVector::ZeroVector); continue; }
			bLeft = true;
			if (!B.bLies)
			{
				if (k == Leaf)
				{
					// Light: the air stops it soon, then it sinks and swings.
					B.Moves *= FMath::Exp(-2.6f * Delta);
					B.Moves.Z -= 330.0 * Delta;
					B.At += FVector(FMath::Sin(B.Age * 4.0f + B.Phase), FMath::Cos(B.Age * 3.3f + B.Phase), 0.0) * 55.0 * Delta;
				}
				else { B.Moves *= FMath::Exp((k == Spark ? -1.1f : -0.35f) * Delta); B.Moves.Z -= 980.0 * Delta; }
				B.At += B.Moves * Delta;
				if (B.Spin > 0.0f) { B.Turned = FQuat(B.Axis, B.Spin * Delta) * B.Turned; }
				if (B.At.Z < B.Floor + 1.5)
				{
					B.At.Z = B.Floor + 1.5;
					if (k == Leaf || FMath::Abs(B.Moves.Z) < 90.0)
					{
						B.bLies = true;
						B.Turned = FQuat(FVector::UpVector, B.Phase) * FQuat(FVector::ForwardVector, 0.12f);
					}
					else { B.Moves = FVector(B.Moves.X * 0.6, B.Moves.Y * 0.6, FMath::Abs(B.Moves.Z) * (k == Spark ? 0.45 : 0.3)); B.Spin *= 0.6f; }
				}
			}
			const float Ends = FMath::Min(1.0f, (B.Life - B.Age) / (B.Life * 0.2f));
			if (k == Spark)
			{
				// A line of light, as long as it flies in a fiftieth of a second.
				const double Fast = B.Moves.Size();
				All.Emplace(FRotationMatrix::MakeFromX(Fast > 1.0 ? B.Moves : FVector::ForwardVector).ToQuat(), B.At, FVector(FMath::Clamp(Fast * 0.02 / 100.0, 0.02, 0.45), B.Size.Y * Ends, B.Size.Z * Ends));
			}
			else { All.Emplace(B.Turned, B.At, FVector(B.Size) * FVector(Ends, Ends, k == Splinter ? Ends : 1.0f)); }
		}
		Drawn[k]->BatchUpdateInstancesTransforms(0, All, true, true, true);
		bAny[k] = bLeft;
		if (!bLeft) { Drawn[k]->SetVisibility(false); }
	}
}
