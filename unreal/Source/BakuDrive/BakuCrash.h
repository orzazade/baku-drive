#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuCrash.generated.h"

/**
 *  What happens when the car hits something. Unreal throws it back like a ball; a real car crumples: it keeps about a tenth of its speed, scrapes along the wall,
 *  stays on the ground, and the driver is shaken. Measured with tools/ram-test.zsh.
 */
UCLASS()
class UBakuCrash : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuCrash();

	virtual void BeginPlay() override;
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

	/** Where the driver's eye is thrown now, for the camera. */
	FVector Thrown = FVector::ZeroVector;
	FRotator Rattled = FRotator::ZeroRotator;
	/** Something gave way, a tree or a lamp: the driver is shaken, the car goes on. */
	void Shake(float Hard) { Knock = Hard; SinceKnock = 0.0f; }
	/** Hits so far. */
	int32 Count = 0;
	/** The last hit: the way off that wall, and how fast the car went square into it, m/s. */
	FVector OffWall() const { return Away; }
	float Square = 0.0f;

	/** How much of its speed a car keeps when it bounces off a wall. At walking speed the bumper springs back, at 50 km/h the metal folds. */
	static float KeptSpeed(float Hit) { return 0.08f + 0.17f * FMath::Exp(-Hit / 4.0f); }

private:

	UFUNCTION()
	void OnHit(UPrimitiveComponent* Mine, AActor* Other, UPrimitiveComponent* Theirs, FVector Push, const FHitResult& Hit);

	/** Speed before the last step of the physics, in cm/s. */
	FVector Before = FVector::ZeroVector;
	/** Away from the wall that was hit. */
	FVector Away = FVector::ZeroVector;
	float Allowed = 0.0f;
	float Since = 100.0f;
	float Hardness = 0.0f;
	float Knock = 0.0f;
	float SinceKnock = 100.0f;
};
