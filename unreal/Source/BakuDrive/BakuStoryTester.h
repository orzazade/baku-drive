#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuStoryTester.generated.h"

/**
 *  A robot plays the first mark of the story (`tools/story-test.zsh`): start with -BakuStoryTest -BakuStory=1 and -BakuReport=<file>. It talks to Rena, is seen and caught, follows a man unseen,
 *  runs away from both, takes the box, runs back to the car and drives off. With -BakuShots=<folder> it takes pictures on the way.
 */
UCLASS()
class UBakuStoryTester : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuStoryTester();

	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

private:

	void Next() { Part++; Clock = 0.0f; At = 0; bFirst = true; }
	void Check(bool bIs, const FString& What) { Text += FString::Printf(TEXT("  %s  %s\n"), bIs ? TEXT("good") : TEXT("BAD "), *What); bGood &= bIs; }
	/** Goes along the way; true at its end. */
	bool Along(const TArray<FVector>& Way, bool bFast);
	void Put(const FVector& Feet);
	void Shot(const TCHAR* Name);
	void Finish();

	int32 Part = 0, At = 0, Had = 0;
	float Clock = 0.0f, Whole = 0.0f, Most = 0.0f, Stuck = 0.0f;
	bool bGood = true, bFirst = true, bShot = false;
	float After = -1.0f;	// s: when they came after him
	TArray<FVector> Flight;
	FVector Was = FVector::ZeroVector;
	FString Text;
};
