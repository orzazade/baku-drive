#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuBits.generated.h"

class UInstancedStaticMeshComponent;
class UMaterialInterface;

/**
 *  The small things that fly when something breaks: splinters of wood, leaves that sail down, sparks, glass. Hundreds at once, each kind drawn in one go.
 *  Every kind has a fixed number of copies; the oldest is used again.
 */
UCLASS()
class UBakuBits : public UActorComponent
{
	GENERATED_BODY()

public:

	enum EKind { Splinter, Leaf, Spark, Glass, Kinds };

	UBakuBits();
	virtual void BeginPlay() override;
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

	/** `Number` bits out of a box round `At` (centimetres), thrown along `Moves` and apart with `Apart` (cm/s). `Floor`: the height they fall on. */
	void Throw(EKind Kind, int32 Number, const FVector& At, const FVector& Box, const FVector& Moves, float Apart, float Floor, const FLinearColor& Colour);

	/** All bits thrown so far. */
	int32 Thrown = 0;

private:

	struct FBit { FVector At = FVector::ZeroVector, Moves = FVector::ZeroVector, Axis = FVector::UpVector; FQuat Turned = FQuat::Identity; FVector3f Size = FVector3f::ZeroVector; float Spin = 0.0f, Age = 1.0f, Life = 0.0f, Floor = 0.0f, Phase = 0.0f; bool bLies = false; };

	UPROPERTY()
	TArray<TObjectPtr<UInstancedStaticMeshComponent>> Drawn;
	UPROPERTY()
	TArray<TObjectPtr<UMaterialInterface>> Paints;
	UPROPERTY()
	TArray<TObjectPtr<class UStaticMesh>> Shapes;
	TArray<FBit> Bits[Kinds];
	int32 Next[Kinds] = {};
	bool bAny[Kinds] = {};
};
