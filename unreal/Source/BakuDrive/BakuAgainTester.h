#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuAgainTester.generated.h"

/**
 *  For tests: R means "again". Drives up a street, is turned round there as after a crash, presses R twice, and asks each time: the same street, the same direction, a few seconds back?
 *  On the way up it looks where the camera looks: along the street, not down on the roof. `-BakuAgainTest -BakuStart="x y z x y" -BakuReport=<file>`.
 */
UCLASS()
class UBakuAgainTester : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuAgainTester();
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

private:

	struct FWas { float When; FVector At; float Yaw; };
	/** What the car stands on now of the way it drove: when it was there, how far off, how much it looks another way. */
	void Pressed(const TCHAR* Which);

	TArray<FWas> Way;
	int32 Phase = 0, Good = 0, Bad = 0, Looks = 0;
	float Clock = 0.0f, Drove = 0.0f, Turned = 0.0f, LastAge = 0.0f;
	FVector Line = FVector::ZeroVector, From = FVector::ZeroVector;
	double Down = 0.0, Steep = 0.0;
	FString Text;
};
