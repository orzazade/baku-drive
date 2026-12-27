#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuDiary.generated.h"

/**
 *  The diary of a drive: ten lines a second with the place, the speed, the keys and what the car made of them. When the player says "it hardly turns", it shows where, how fast, and with how
 *  many wheels on the ground. It stays on this computer, beside the log: BakuDiary-<time>.csv, the last eight drives. tools/diary.py reads it. No robot writes one, and -BakuNoDiary turns it off.
 */
UCLASS()
class UBakuDiary : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuDiary();
	virtual void BeginPlay() override;
	virtual void EndPlay(EEndPlayReason::Type Why) override;
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

private:

	void Write();

	FString File, Lines;
	float Clock = 0.0f, Since = 0.0f, Longest = 0.0f, Unsaved = 0.0f;
	int32 Pictures = 0;
	float Yaw = 0.0f, Way = 0.0f;
	double Held = 0.0, Asked = -1.0;	// GB of memory, and when that was measured
};
