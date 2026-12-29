#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "PhysicalMaterials/PhysicalMaterial.h"
#include "UObject/StrongObjectPtr.h"
#include "BakuCrash.generated.h"

/**
 *  What happens when the car hits something. Unreal throws it back like a ball; a real car crumples: it keeps a few hundredths of its speed, scrapes along the wall,
 *  stays on the ground, and the driver is shaken. Measured with tools/ram-test.zsh.
 */
UCLASS()
class UBakuCrash : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuCrash();

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override { Metal.Reset(); Super::EndPlay(Reason); }
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

	/** Where the driver's eye is thrown now, for the camera. */
	FVector Thrown = FVector::ZeroVector;
	FRotator Rattled = FRotator::ZeroRotator;
	/** Something gave way, a tree or a lamp: the driver is shaken, the car goes on. */
	void Shake(float Hard) { Knock = Hard; SinceKnock = 0.0f; }
	/** Seconds since the last bang. */
	float SinceBang() const { return Since; }
	/** Hits so far. */
	int32 Count = 0;

	/** The body tells of its bangs, and takes the speed out of them. Unreal forgets this with every new body, so it is said again to each. */
	void Feel();
	/** The last hit: the way off that wall, and how fast the car went square into it, m/s. */
	FVector OffWall() const { return Away; }
	float Square = 0.0f;

	/** How much of its speed a car keeps when it bounces off a wall. At walking speed the bumper springs back, at 50 km/h the metal folds. */
	static float KeptSpeed(float Hit) { return 0.03f + 0.12f * FMath::Exp(-Hit / 3.0f); }

private:

	UFUNCTION()
	void OnHit(UPrimitiveComponent* Mine, AActor* Other, UPrimitiveComponent* Theirs, FVector Push, const FHitResult& Hit);

	/** Speed before the last step of the physics, in cm/s. */
	FVector Before = FVector::ZeroVector;
	/** Away from the wall that was hit. */
	FVector Into = FVector::ZeroVector, Away = FVector::ZeroVector;
	float Allowed = 0.0f;
	bool bWall = false;	// the last thing hit was a wall, not another car
	/** Not a UPROPERTY: this part lies in the packed city, and there a new one is read wrong. */
	TStrongObjectPtr<class UPhysicalMaterial> Metal;
	float Since = 100.0f;
	float Hardness = 0.0f;
	float Knock = 0.0f;
	/** Seconds since it last touched another car. */
	float SinceCar = 100.0f;
	/** Seconds since he was stopped hard by a wall, minus: not. And how often he was told about R. */
	float Stopped = -1.0f;
	int32 Told = 0;
	float SinceKnock = 100.0f;
};
