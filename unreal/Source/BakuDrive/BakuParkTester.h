#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuParkTester.generated.h"

/**
 *  Runs into cars that stand parked at the kerb: -BakuParkTest. Does each come loose and slide away, does the player's car go on or stand instead of flying back,
 *  does nothing jump or tip over, and is its place filled again when the player was far away? The answer goes to the file given with -BakuReport=.
 */
UCLASS()
class UBakuParkTester : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuParkTester();
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

private:

	/** Puts the player before a parked car that has room around it. */
	bool Place();
	void Judge();
	void Finish();

	int32 Part = 0, Good = 0, Freed = 0, Filled = 0;
	float Clock = -1.0f;
	bool bGoes = false, bAway = false, bDone = false;
	FVector Way = FVector::ForwardVector, Foot = FVector::ZeroVector, First = FVector::ZeroVector;
	FString Name;
	FString Rises;	// how high the car stood while it settled
	float Came = 0.0f, Least = 0.0f, Back = 0.0f, Pushed = 0.0f, Highest = 0.0f, Tipped = 0.0f, Up = 0.0f;
	const UPrimitiveComponent* Aimed = nullptr;	// only compared, never used
	int32 Then = 0;
	double Ground = 0.0;
	TArray<FVector> Feet;
	TArray<FString> Notes;
	FRandomStream Dice{ 11 };
};
