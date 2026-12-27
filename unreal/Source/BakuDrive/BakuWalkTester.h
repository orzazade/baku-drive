#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuWalkTester.generated.h"

/** For tests: gets out of the car, walks, gets into parked cars of many kinds, drives them, leaves them, and goes back to its own. Start with -BakuWalkTest. */
UCLASS()
class UBakuWalkTester : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuWalkTester();
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

private:

	enum class EStep { Settle, Out, Walk, Seek, In, Drive, Stop, Leave, Home, HomeIn, End, Light, Taken };
	void Go(EStep To) { Step = To; Clock = 0.0f; }
	void Check(bool bFine, const FString& What);
	void Picture(const TCHAR* What);
	/** A parked car of a kind that was not tried yet, with room on its left and before it. */
	bool Next();
	/** Does R ever put a car on top of a parked one? */
	void Roads();
	void Finish();

	EStep Step = EStep::Settle;
	float Clock = 0.0f, Top = 0.0f, Turned = 0.0f;
	double Nearest = 1.0e9;	// cm from the eye to the middle of the car, while he gets in
	int32 Bad = 0, Tried = 0, Refused = 0;
	bool bOther = false;
	FVector From = FVector::ZeroVector, Goal = FVector::ZeroVector, Way = FVector::ForwardVector;
	FTransform Stood, Own;
	FString Name;
	TSet<FString> Done;
	TArray<FString> Notes;
	bool bDone = false;
};
