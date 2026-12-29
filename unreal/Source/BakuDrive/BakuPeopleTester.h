#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuPeopleTester.generated.h"

/** Looks after the people on the pavements by itself (-BakuPeopleTest, tools/people-test.zsh): are there any, do they stand on the ground and not in walls, and does nobody get run over when a car drives right at them. */
UCLASS()
class UBakuPeopleTester : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuPeopleTester();
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

private:

	void Place();
	void Look();
	void Finish();
	/** With traffic: the player hangs over a crossing, and people go over the street between the cars. */
	void Hang();
	void Count();

	enum class EStep { Settle, Watch, Meet, Aim, Charge, Cross, End };
	EStep Step = EStep::Settle;
	float Clock = 0.0f;
	int32 Spot = 0, Seen = 0, Floats = 0, Walled = 0, Few = 0, Charges = 0, Bad = 0;
	FVector Way = FVector::ForwardVector;
	bool bFull = false, bNear = false;
	float Top = 0.0f, Nearest = 1.0e6f;
	double Gap = 0.0;
	FVector Began = FVector::ZeroVector;
	UPROPERTY() TObjectPtr<class ACameraActor> Eye;
	TArray<FString> Notes;
	bool bCross = false;
	int32 Run = 0, Sprung = 0, Stood = 0, Braked = 0, Talked = 0, Most = 0, Shots_ = 0;	// somebody under a car, cars that stood for somebody, that braked for somebody, people in groups, most on one street
	int32 Number = 0, Through = 0, Late = 0, Had = 0, Before = 0, Empty_ = 0;	// the crossing; somebody inside a car; went on green; how many on the street a picture ago; crossed before this one; crossings nobody used
	FVector Stripe = FVector::ZeroVector;
	TSet<uint32> Kind;
};
