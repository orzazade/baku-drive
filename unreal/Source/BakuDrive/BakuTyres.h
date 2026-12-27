#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuTyres.generated.h"

class UInstancedStaticMeshComponent;

/**
 *  What a tyre leaves behind when it slides: black marks on the road and white smoke. One sees that the car is at its limit, and where it was.
 *  Both are flat pieces of the engine's plane with paints from tools/unreal_tyres.py, drawn in one go each. The oldest piece is used again, so nothing grows.
 */
UCLASS()
class UBakuTyres : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuTyres();
	virtual void BeginPlay() override;
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

	/** Dust where something broke. */
	void Burst(const FVector& Spot, const FVector& Moves, int32 Puffs);

	/** How much each wheel slides now, 0 to 1: left and right in front, left and right behind. */
	float Slides[4] = {};
	int32 MarksLaid = 0;
	int32 PuffsBlown = 0;

private:

	struct FPuff { FVector At = FVector::ZeroVector, Moves = FVector::ZeroVector; float Age = 1.0f, Life = 0.0f, Size = 1.0f, Turn = 0.0f, Spin = 0.0f, Thick = 0.0f, Seed = 0.0f; };

	UInstancedStaticMeshComponent* Pieces(class UMaterialInterface* Paint, int32 Numbers);
	void Mark(int32 Wheel, const FVector& Spot, const FVector& Up, float Dark);
	void Blow(const FVector& Spot, const FVector& Moves, float Thick);
	void MovePuffs(float Delta);
	void MakeShade(const FVector2D& Axles);
	void MoveShade(const class UChaosWheeledVehicleMovementComponent* Drive);

	UPROPERTY()
	TObjectPtr<class UStaticMesh> Flat;
	UPROPERTY()
	TObjectPtr<class UMaterialInterface> MarkPaint;
	UPROPERTY()
	TObjectPtr<class UMaterialInterface> SmokePaint;
	UPROPERTY()
	TObjectPtr<UInstancedStaticMeshComponent> Marks;
	UPROPERTY()
	TObjectPtr<UInstancedStaticMeshComponent> Smoke;
	/** The dark under the car, where hardly any light of the sky gets. Without it a car in the shade of a house seems to float. */
	UPROPERTY()
	TObjectPtr<UInstancedStaticMeshComponent> Shade;

	TArray<FPuff> Puffs;
	int32 NextPuff = 0, NextMark = 0;
	FVector Last[4];
	bool bOn[4] = {};
	float Saved[4] = {};
	bool bSmoking = false;
};
