#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "BakuNight.generated.h"

class ADirectionalLight;
class UMaterialInstanceDynamic;
class USpotLightComponent;
class UTexture2D;

/**
 *  Day and night go round. One hour takes two minutes, late at night one. The sun and the moon go
 *  the way they go over Baku in late April; how the city looks depends on how high the sun stands. The key T goes on to the next part of the day.
 *  `-BakuClock=17.5` starts at half past five, `-BakuDay=48` says how many minutes a day takes, 0 stops the clock. Robots and photographers (-unattended) get a clock only when they ask for one:
 *  their pictures must be alike. For them `Hour` counts looks: 0 the afternoon of BakuLight.cpp, 1 a low sun, 2 the blue hour with all lamps on, 3 the night, `-BakuHour=2` starts there.
 *  The sun goes down for real, and the sky, the windows and the lamps follow it: tools/unreal_night.py gives them their light once the sun is under the land.
 *  The lamps are no lights of the engine. 40,000 of those are too slow, and a few near the car leave a black city behind them. The game writes down where every lamp stands, and one step over
 *  the finished picture (M_Lamps) works out their light on each dot. So the whole city is lit up to the horizon, for less than a millisecond, and a lamp the car runs over goes dark.
 */
UCLASS()
class UBakuNight : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:

	virtual void OnWorldBeginPlay(UWorld& City) override;
	virtual void Tick(float Delta) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UBakuNight, STATGROUP_Tickables); }

	/** On to the next time of the day. */
	void Next();
	/** For the film camera: it is this hour, and the clock stands until the next word. */
	void Set(double Hours);
	/** 0 by day, 1 when it is dark. */
	float Dark() const { return FMath::Clamp((Hour - 1.2f) / 0.6f, 0.0f, 1.0f); }
	static float In(const UWorld* City) { const UBakuNight* Night = City ? City->GetSubsystem<UBakuNight>() : nullptr; return Night ? Night->Dark() : 0.0f; }
	/** The hour of the day, 0 to 24, or less than 0 where no clock runs. */
	double Clock() const { return bClock ? Time : -1.0; }
	/** How much of the town is on its feet at this hour: 1 by day, a quarter deep in the night. */
	static float Awake(const UWorld* City);
	/** The lamp whose foot is here was knocked over. */
	void Out(const FVector& Foot);
	/** Lamps that shine, and the most of them in one square of 16 m. */
	int32 Lamps = 0;
	int32 Fullest = 0;

private:

	struct FLook;
	struct FLamp { FVector3f At; float Strong; int32 Kind; FVector2f Foot; };
	static FLook LookAt(float Hour);
	/** Finds all lamps and writes the picture of the squares. */
	void Gather();
	/** Writes the list of one square anew. */
	void Write(int32 X, int32 Y);
	void Shine();
	/** Lets the clock run and moves the sun when it has gone far enough to be seen. */
	void Pass(float Delta);
	/** Where the sun stands, seen from the city: x east, y south, z up. `Lean`: how far north of the equator, degrees. */
	static FVector SunAt(double Time, double Lean);
	/** Gives a part of the picture to the graphics chip. */
	void Send(int32 X, int32 Y, int32 W, int32 H);
	/** Writes down where the headlights of the cars near the player are. */
	void Traffic();
	void Headlights();
public:
	/** For a film: how bright the player's own headlights are, 0 to 1. */
	float Lamp = 1.0f;
private:

	UPROPERTY()
	TObjectPtr<UTexture2D> List;
	UPROPERTY()
	TObjectPtr<UMaterialInstanceDynamic> Paint;
	UPROPERTY()
	TObjectPtr<ADirectionalLight> Moon;
	UPROPERTY()
	TArray<TObjectPtr<USpotLightComponent>> Beams;
	/** The lamps of the sports car, seen from outside: the glasses of its lamps once more, that shine. White in front, red at the back, redder when it brakes. */
	UPROPERTY()
	TObjectPtr<class UStaticMeshComponent> Glasses;
	UPROPERTY()
	TObjectPtr<UMaterialInstanceDynamic> Shining;
	/** The two round lamps at its back. */
	UPROPERTY()
	TArray<TObjectPtr<class UStaticMeshComponent>> Tails;
	TArray<FLamp> All;
	/** For each square the lamps that reach it. */
	TMap<int32, TArray<int32>> Reach;
	TArray<FFloat16Color> Dots;
	FVector2f Corner = FVector2f::ZeroVector;
	int32 Wide = 0, High = 0;
	float Hour = 0.0f, Goal = 0.0f;
	bool bGathered = false;
	bool bClock = false;
	/** Hours of the day; where T sends it, or less than 0; hours in a second on the way there and by itself. */
	double Time = 15.5, Wants = -1.0, Rush = 0.0, Runs = 0.0;
	/** Degrees the sun goes before it is moved. Each time all shadows are drawn anew, 12 ms once. Moved in each picture the game fell to 40 a second, in steps of 0.05 degrees every twentieth
	 *  picture was late; with 0.2, a step in 1.6 seconds, 99 of 100 pictures are as quick as with a sun that stands (26 Dec 2026). The soft edge of a shadow is half a degree wide and hides it. */
	float Nudge = 0.2f;
	FVector Shown = FVector::ZeroVector;
};
