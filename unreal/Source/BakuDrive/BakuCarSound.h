#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuCarSound.generated.h"

/** What one hears of the car: six recordings, a V8 that stands and a racing engine at five speeds, stretched to what the motor does right now and laid over each other; recorded tyres that slide; and wind that grows with the speed, made from numbers. */
struct FBakuCarVoice
{
	static constexpr int32 Rate = 48000;

	/** `Rpm` of the engine, `Load` 0 foot off to 1 full gas, `Skid` 0 to 1, `Speed` in m/s. Changes go in smoothly. */
	void Fill(TArray<int16>& Out, int32 Count, float Rpm, float Load, float Skid, float Speed);

private:

	/** A recording that goes round and round, read at any speed. */
	struct FLoop
	{
		TConstArrayView<int16> Sound;
		double At = 0.0;
		float Next(float Pace);
	};

	FRandomStream Dice = FRandomStream(6);
	static constexpr int32 Steps = 9;
	FLoop Engines[Steps], Tyres[2];
	bool bRead = false;
	float Dark = 0.0f, Air = 0.0f;
	float RpmNow = 900.0f, LoadNow = 0.0f, SkidNow = 0.0f, SpeedNow = 0.0f;
};

UCLASS()
class UBakuCarSound : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuCarSound();

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

private:

	FBakuCarVoice Voice;

	UPROPERTY()
	TObjectPtr<class USoundWaveProcedural> Wave;

	UPROPERTY()
	TObjectPtr<class UAudioComponent> Player;
	bool bOn = true;
};
