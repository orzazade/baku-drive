#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuBreakTester.generated.h"

/** Drives into trees, lamps and other things that must give way: -BakuBreakTest, answer in -BakuReport=<file>, pictures of each hit in -BakuShots=<folder>. See tools/break-test.zsh. */
UCLASS()
class UBakuBreakTester : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuBreakTester();
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

private:

	void Next();
	bool Place(const FString& Name);

	int32 Part = -1, Shot = 0, Good = 0, CrashesThen = 0, CrashesCame = 0, BrokenThen = 0, SoundsThen = 0;
	float Clock = 0.0f, Slowest = 0.0f, Top = 0.0f, Waited = 0.0f;
	bool bStarted = false, bPlaced = false, bWaits = false, bTight = false;	// bTight: little room behind the thing
	FVector Stood = FVector::ZeroVector, Foot = FVector::ZeroVector, Way = FVector::ZeroVector, From = FVector::ZeroVector;
	/** Where it was and how fast, every half second, for a try that goes wrong. */
	FString Trail;
	FString Text, Shots;
};
