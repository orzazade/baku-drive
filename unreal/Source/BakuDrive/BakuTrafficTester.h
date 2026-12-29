#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuTrafficTester.generated.h"

/**
 *  Watches the other cars: -BakuTraffic -BakuTrafficTest. At some places of the city it stands beside the road and looks: do they drive, does one go through
 *  another, through a house or a parked car, does one stand for ever? Then it stands in a lane: do they stop? Last it runs into some of them.
 */
UCLASS()
class UBakuTrafficTester : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuTrafficTester();
	virtual void BeginPlay() override;
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

private:

	void Go(const FVector& Where, const FVector& Way);
	void Look();
	/** A car that drives alone on its lane, for running into. */
	int32 Victim() const;
	/** Into one that comes the other way, or on into one from behind, half beside it, the foot on the gas: do both stay on the ground? True when it is over. */
	bool Front(int32 Which);
	void Finish();

	int32 Part = -1;
	float Clock = 0.0f, Next = 0.0f;
	bool bRan = false;
	int32 Looks = 0, Seen = 0, Moving = 0, Through = 0, Walls = 0, Air = 0, Stuck = 0, Ran = 0, AtRed = 0, Rams = 0, Good = 0;
	double Speeds = 0.0;
	TArray<float> Paces;
	int32 Buses = 0, BusesAside = 0;	// looks at a bus, and at one in a small street
	int32 StruckThen = 0;
	const class UPrimitiveComponent* Hit = nullptr;
	int32 Fewest[5] = { 1000, 1000, 1000, 1000, 1000 };	// cars at each place
	bool bWreck = false;
	TArray<FVector> Wrecks;
	FString HitName, HighAt;
	FVector HitAt = FVector::ZeroVector, Began = FVector::ZeroVector;
	int32 FrontsGood = 0;
	float Theirs = 0.0f, TheirTip = 0.0f;
	float Came = 0.0f, Left = 0.0f, Highest = 0.0f, Tipped = 0.0f, Pushed = 0.0f;
	TArray<FString> Notes;
	/** Where each car was before its line at the last look, and what the light showed. */
	struct FLine { int32 Path, Light; float Far; float Since = 0.0f; };
	TMap<uint32, FLine> Lines;
	TSet<uint32> Told;
	/** When each car last stood beside or behind a queue that stood itself, in seconds of the game. */
	TMap<uint32, double> Queued;
	/** Who drove behind the one that became a wreck, and since when it lies there. */
	uint32 Behind = 0;
	float Lies = 0.0f, Tells = 0.0f;
};
