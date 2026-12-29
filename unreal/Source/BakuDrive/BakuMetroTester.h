#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "BakuMetroTester.generated.h"

class ABakuMetroTrain;
class ACharacter;

/**
 *  For tests: a robot goes by metro. It walks in at one station, down the moving stairs, into a train, out at the next station and up into the street there, and writes down numbers.
 *  -BakuMetroTest -BakuReport=<file> [-BakuShots=<folder>] [-BakuMetroFrom=<station>] [-BakuMetroTo=<station>]
 *  On an empty map it begins and ends inside the gates. To see it fail: -BakuMetroSpoil=stop (trains stand half a metre off), =doors (they stay shut), =city (the walls of the city are in his way).
 *  -BakuMetroWalls puts walls through both stations, as houses of the city stand in them.
 */
UCLASS()
class UBakuMetroTester : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:

	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float Delta) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UBakuMetroTester, STATGROUP_Tickables); }

private:

	void Check(bool bFine, const FString& What);
	void Picture(const TCHAR* What);
	void Next(const TCHAR* What);
	void Finish();
	void Watch(float Delta);
	/** Walks towards a place; true when he is there. Fails when he gets no nearer for ten seconds. */
	bool Go(const FVector& To, bool bFast, double Room = 60.0);
	void Stand();
	/** The way from door to door of a station, and across to a train. */
	void Down(int32 Station, const FVector& At);
	void Up(int32 Station);
	FVector Feet() const;
	FVector InHall(int32 Station, const FVector& Local) const;
	int32 Named(const FString& Name) const;

	int32 Part = 0, Bad = 0, Shot = 0, From = 0, To = 0, Point = 0;
	float Clock = 0.0f, Whole = 0.0f, Stuck = 0.0f, Aside = 0.0f, Rest = 0.0f;
	double Turn = 1.0;
	double Best = 1.0e12;
	bool bCity = false, bDone = false, bRode = false;
	TArray<FString> Notes;
	TArray<FVector> Way;
	/** On his way to the first of them: the end of a railing he has to go round. */
	FVector Round = FVector::ZeroVector;
	TWeakObjectPtr<ACharacter> He;
	TWeakObjectPtr<ABakuMetroTrain> Train;
	int32 Car = 0;
	double Off = 0.0, Rode = 0.0, Fastest = 0.0;
	double Slip = 0.0, SlipWas = 0.0;
	FVector InCar = FVector::ZeroVector;
	int32 Opened = 0;
	double Frames = 0.0, Sum = 0.0, Worst = 0.0;
	FString WorstAt;
	int32 FallsWanted = 0;
};
