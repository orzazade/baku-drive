#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "BakuMetroData.h"
#include "BakuMetroTrain.generated.h"

class UInstancedStaticMeshComponent;
class UStaticMeshComponent;
class UMaterialInstanceDynamic;
class UPointLightComponent;

/**
 *  One train of five cars that somebody can see. It holds nothing of its own: every moment it asks the timetable where it is and what its doors do.
 *  Who stands in it is carried by Unreal's own walking on moving floors.
 */
UCLASS()
class ABakuMetroTrain : public AActor
{
	GENERATED_BODY()

public:

	ABakuMetroTrain();
	virtual void Tick(float Delta) override;

	void Be(const TSharedPtr<const FBakuMetroData>& All, int32 Service, int32 Train);
	int32 GetService() const { return Which; }
	int32 GetNumber() const { return Number; }

	/** The car a point is in, or -1. */
	int32 CarAt(const FVector& At) const;
	FTransform CarPlace(int32 Car) const;
	const FBakuMetroData::FCar& CarKind(int32 Car) const;
	const FBakuMetroData::FWhen& Now() const { return When; }
	/** How far the doors are open, 0 to 1, and on which side of car k: +1 its own left. */
	double Open() const { return Opened; }
	double OpenSide(int32 Car) const;

	static constexpr int32 Cars = 5;

private:

	void Place();
	void MoveDoors();

	TSharedPtr<const FBakuMetroData> Data;
	int32 Which = 0, Number = 0;
	FBakuMetroData::FWhen When;
	double Opened = 0.0, Shown = -1.0, Rolled = 0.0;
	bool bLeft = true, bLit = false, bSolid = true;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Bodies;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Doors;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Under;
	UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> Lights;
	/** The signs over the doors, and the one on the nose. */
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> NextSign;
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> FrontSign;
	int32 Says = -1;
	void Say();
};
