#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuGhostTester.generated.h"

/**
 *  For tests: drives a road that was really driven once more, with the same speed, through today's traffic, and touches nobody: how often would it have run into another car, and was
 *  there a way past it? `-BakuGhost=<file with a line "second,x,y" for each tenth of a second, metres, y north>`. `-BakuOldTraffic` for the traffic of before 28 Dec 2026.
 */
UCLASS()
class UBakuGhostTester : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuGhostTester();

	virtual void BeginPlay() override;
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

private:

	void Finish();

	TArray<FVector> Way;	// x and y in cm, and the second
	int32 At = 0;
	float Clock = 0.0f, Fast = 0.0f, Metres = 0.0f, High = 0.0f;
	FVector Moves = FVector::ZeroVector;
	/** Who was run into, and when. */
	TMap<uint32, float> Into;
	int32 Same = 0, Towards = 0, Across = 0, Shut = 0, Near = 0;
	TArray<float> Over;
	FString Text;
};
