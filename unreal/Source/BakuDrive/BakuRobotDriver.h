#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuRobotDriver.generated.h"

class ABakuDrivePawn;

/**
 *  Drives the car along a line of points, for tests: start the game with -BakuRobot.
 *  It drives with gas, brake and wheel only, like a person, and writes what happened to the file given with -BakuReport=.
 *  -BakuHuman lets it use the keys like a person. -BakuShots=<folder> also saves a picture every few seconds. -BakuMetres=<n> stops after that many metres.
 */
UCLASS()
class UBakuRobotDriver : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuRobotDriver();

	virtual void BeginPlay() override;
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

private:

	void Finish(const FString& Problem);
	/** Fastest safe speed here, in m/s, looking ahead far enough to brake in time. */
	float SafeSpeed(float Speed) const;

	/** Points of the way, in Unreal's centimetres, and how far along the way each one is, in metres. */
	TArray<FVector> Way;
	TArray<float> Along;
	TArray<float> Limit;

	/** With -BakuHuman it drives like a person at a keyboard: keys are down or up, and it answers a quarter of a second late. */
	void Press(ABakuDrivePawn* Car, float Bend, float Speed, float Want);
	bool bHuman = false;
	struct FSeen { float Time; float Bend; float Speed; float Want; float Turned; };
	TArray<FSeen> Seen;
	float Turned = 0.0f, PressedAt = 0.0f;
	int32 Side = 0;
	int32 Foot = 0;
	int32 Presses = 0;
	/** How long each picture took, in seconds. */
	TArray<float> Pictures;
	int32 Resets = 0;

	/** Moves the way to the middle of what is free between parked cars, posts and walls, as anybody would drive. */
	void KeepClear();
	void Plan();
	float Narrowest = 99.0f;
	float TightShare = 0.0f;
	TArray<float> Free;
	float Late = 0.25f;
	double OffSum = 0.0;
	double OffTime = 0.0;
	double PushedTime = 0.0;

	int32 Next = 0;
	float Clock = 0.0f;
	float LastMove = 0.0f;
	float BackUntil = 0.0f;
	int32 BackedUp = 0;
	float LastShot = -100.0f;
	float WorstOff = 0.0f;
	float TopSpeed = 0.0f;
	float InAir = 0.0f;
	float LongestInAir = 0.0f;
	float Metres = 0.0f;
	int32 Shots = 0;
	bool bDone = false;
	FString ShotFolder;
};
