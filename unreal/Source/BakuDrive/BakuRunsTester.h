#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuRunsTester.generated.h"

/** Carries the car along the first way of BakuRuns three times: a little faster than his father, faster than itself, and off the way. Are the times, the winner and the kept file right? tools/runs-test.zsh */
UCLASS()
class UBakuRunsTester : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuRunsTester();
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

private:

	void Check(bool bGood, const FString& Words);

	int32 Round = 0, Bad = 0;
	float Clock = -3.0f, WorstGap = 0.0f;
	double At = -3000.0;
	bool bWent = false, bOut = false;
	FString Text;
};
