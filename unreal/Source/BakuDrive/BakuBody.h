#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuDents.h"
#include "BakuTraffic.h"
#include "BakuBody.generated.h"

/**
 *  Which car the player drives. There is one car that can be driven: its wheels, its physics and the help with the keys are always the same. Here it puts on the shape
 *  and the paint of any car of the street, and gets the temper of that car: an old saloon is slow and wallows, a big German one pulls. So getting into a parked car costs nothing.
 */
UCLASS()
class UBakuBody : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuBody();

	/** From now on it looks and drives like this. Without a kind it is the sports car again. */
	void Wear(const UBakuTraffic::FLook& Look);
	const UBakuTraffic::FLook& Worn() const { return Now; }
	/** It was hit there: the metal gives way so many cm. `Into`: the way from the thing into the car. */
	void Dent(const FVector& Where, const FVector& Into, float Deep, BakuDents::EWide Wide);
	/** As new. */
	void Repair();
	/** The place on the ground below the middle of the shape it wears, x ahead. */
	FTransform Stands() const;
	/** The ground below the sports car, in its own measure, cm. */
	double GroundOfOwn() const { return Middle.Z; }
	/** Puts the car so that its shape stands there. */
	void StandAt(const FTransform& Place);

	virtual void BeginPlay() override;
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

private:

	void Measure();
	/** Shows the dents on what is to be seen of the car. */
	void Bend();

	UBakuTraffic::FLook Now;
	UPROPERTY() TArray<TObjectPtr<UMaterialInterface>> Paints;
	UPROPERTY() TObjectPtr<UMeshComponent> Shape;
	/** What of the sports car was to be seen, and is hidden while it wears another shape. */
	UPROPERTY() TArray<TObjectPtr<USceneComponent>> Hidden;
	/** The middle between the axles of the sports car, and the ground below it, in its own measure, cm. */
	FVector Middle = FVector::ZeroVector;
	/** How far the middle of the worn shape is before the middle of its own axles. */
	double Ahead = 0.0;
	float Rolled = 0.0f, Tyre = 32.0f, Steered = 0.0f;
	bool bMeasured = false, bSits = false;
};
