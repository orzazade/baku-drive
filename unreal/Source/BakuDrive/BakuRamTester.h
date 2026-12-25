#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuRamTester.generated.h"

/**
 *  Drives the car into house walls on purpose: start the game with -BakuRam=<number of walls>.
 *  For each wall it asks: did the car end up inside the house, how fast did it bounce back, and can it drive away again?
 *  With -BakuRails the walls are the crash rails and middle walls of the big roads: the car may not get through or over them.
 *  In turns: straight at 50 km/h, straight at 90, slanting at 70, backwards at 35, and pressed along the wall at 30. The answer goes to the file given with -BakuReport=.
 */
UCLASS()
class UBakuRamTester : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuRamTester();

	virtual void BeginPlay() override;
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

private:

	/** Way: square to the street, how the car comes. Face: square into the wall itself, which may stand a little askew to the street. */
	struct FWall { FVector From; FVector Way; float Far = 0.0f; FString Name; FVector Face; };
	struct FStyle { const TCHAR* Name; float Speed; float Turn; bool bBackwards; };
	static const FStyle Styles[5];
	const FStyle& Style() const { return Styles[Now % 5]; }
	/** Which way the car goes at the wall. */
	FVector Course() const { return Walls[Now].Way.RotateAngleAxis(Style().Turn, FVector::UpVector); }

	void FindWalls(int32 Wanted);
	void Place();
	void Judge();
	FString Around() const;
	/** Is this spot inside the outline of a house? */
	bool InHouse(const FVector& At) const;
	bool InRecess(const FVector& At, const FVector& Way) const;
	void TryKeys();
	void Finish();

	TArray<FWall> Walls;
	TArray<FString> Notes;
	int32 Now = 0;
	int32 Phase = 0;
	float Clock = 0.0f;
	int32 Crashes = 0;
	bool bBounceGood = true;
	float Fast = 0.0f;
	float Back = 0.0f;
	FVector Rest = FVector::ZeroVector;
	TArray<TArray<FVector2D>> Houses;
	/** With -BakuRails it rams the crash rails and middle walls of the big roads instead of houses. */
	bool bRails = false;
	int32 Least = 0;
	FString Keys;
	bool bKeysGood = true;
	int32 Hits = 0, Inside = 0, Held = 0, ByThing = 0, Lost = 0, Rolled = 0, Missed = 0;
	TArray<float> Bounce;
	/** How fast it went square into the wall it really hit, m/s; 0 when the car did not notice a hit. */
	float Square = 0.0f;
	bool bDone = false;
};
