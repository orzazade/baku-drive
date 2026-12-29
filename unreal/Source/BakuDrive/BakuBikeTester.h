#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuBikeTester.generated.h"

/**
 *  For tests: a robot rides the motorcycle through the real city for about two minutes and writes down numbers. -BakuBikeTest -BakuReport=<file> [-BakuShots=<folder>]
 *  To see it fail: -BakuBikeSpoil=yaw (the nose jumps once).
 */
UCLASS()
class UBakuBikeTester : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuBikeTester();
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

private:

	void Check(bool bFine, const FString& What);
	void Picture(const TCHAR* What);
	void Finish();
	/** The next part: its clock starts at 0. */
	void Next() { Part++; Clock = 0.0f; Mark = 0; }
	/** Puts the bike there, rolling already. Metres, y north, as on the map. */
	void Put(const FVector& At, double Yaw, double Kmh);
	void Watch(float Delta);
	bool FindKerb(FVector& Low, double& Yaw, double& High);
	bool FindSea(FVector& At);
	bool FindStair(FVector& Low, double& Yaw, double& Rises);
	void From(const FVector& Eye, float Wide);
	void His();
	bool FindWall(FVector& Spot, double& Along, double& Side);

	int32 Part = 0, Bad = 0, Mark = 0;
	float Clock = 0.0f, All = 0.0f;
	TArray<FString> Notes;
	// What is watched all the time.
	bool bFresh = true;
	double YawWas = 0.0, HeightWas = 0.0, HelpLeast = 1.0, Deepest = 0.0, DeepTime = 0.0, HighestStep = 0.0;
	double Best_ = 0.0, YawStep = 0.0, YawRate = 0.0, YawJump = 0.0;
	FString YawWhere, JumpWhere, FrameWhere;
	bool bWhole = true;
	double Frames = 0.0, FrameSum = 0.0, FrameWorst = 0.0, Seconds = 0.0;
	double Ridden = 0.0;
	FVector AtWas = FVector::ZeroVector;
	// Of the part that runs.
	FVector Spot = FVector::ZeroVector;
	double Aim = 0.0, Best = 0.0, Side = 1.0, High = 0.0;
	double Rise = 0.0, Kerb = 0.0;
	int32 Bumps = 0, Round = 0, Walks = 0;
	UPROPERTY() TObjectPtr<class ACameraActor> View;
};
