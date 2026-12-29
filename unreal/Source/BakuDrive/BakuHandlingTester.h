#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuHandlingTester.generated.h"

/**
 *  Measures how the car answers to keys, on an empty square far above the city: start the game with -BakuHandling and -BakuReport=<file>.
 *  How quick, how it brakes, and at 30, 50, 80 and 120 km/h: a steering key held for 2.5 s, and one short tap. Add -BakuPlain for the car as it was.
 */
UCLASS()
class UBakuHandlingTester : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuHandlingTester();

	virtual void BeginPlay() override;
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

private:

	void Next();
	void Finish();

	int32 Part = -1, Shot = -1;
	float Clock = 0.0f;
	float Speed = 0.0f;
	float First = 0.0f;
	FVector Start = FVector::ZeroVector;
	float WorstSlide = 0.0f;
	float SideSum = 0.0f;
	int32 SideCount = 0;
	float Rate = 0.0f;
	float Settled = 0.0f;
	float InOne = 0.0f;
	/** Which way it went when the key came, how far that way had come round after a second and at the end, and how far the car leaned. */
	float WayThen = 0.0f, WayInOne = 0.0f, WayCame = 0.0f, Leans = 0.0f;
	float OutAfter = -1.0f, SpeedAfter = 0.0f, Came = 0.0f;
	/** One lane over and back: what the late eyes saw (time, metres aside, degrees), the key, how often it went down, how far too far, and when each move was over. */
	TArray<FVector3f> Seen;
	int32 Finger = 0, Presses = 0;
	float FingerAt = 0.0f, Pressed = 0.0f, PerPress = 0.0f, NoseThen = 0.0f, TooFar = 0.0f, There[2] = { 0.0f, 0.0f };
	bool bSpun = false;
	bool bGood = true;
	FString Text;
};
