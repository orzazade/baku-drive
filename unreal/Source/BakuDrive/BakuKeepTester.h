#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuKeepTester.generated.h"

/**
 *  What must still be there after a while of playing (`tools/keep-test.zsh`): start the game with -BakuKeepTest and -BakuReport=<file>, not -unattended, or there is no sound.
 *  After sixty bangs, doors and lamps the engine, the street and the city are still heard, and the car feels a wall after every change to another one.
 */
UCLASS()
class UBakuKeepTester : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuKeepTester();

	virtual void BeginPlay() override;
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

private:

	/** The long sounds that play now: those without an end. */
	int32 Long() const;
	/** Puts the car on the empty square, looking at the wall. */
	void Set();
	void Finish();

	int32 Bangs = 0, Had = 0, Turn = -1, Felt = 0;
	float Clock = 0.0f, Then = 0.0f;
	FString Text;
	int32 Gear = 0;
	TArray<int32> Seen;
	bool bGood = true, bHeard = false, bLast = false;
};
