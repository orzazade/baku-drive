#pragma once

#include "CoreMinimal.h"
#include "ChaosVehicleWheel.h"
#include "Components/ActorComponent.h"
#include "BakuDriving.generated.h"

class UChaosWheeledVehicleMovementComponent;

/** Wheels of a road car: both axles pull, the brakes don't lock, the tyres don't spin on the spot. */
UCLASS()
class UBakuWheelFront : public UChaosVehicleWheel
{
	GENERATED_BODY()
public:
	UBakuWheelFront();
};

UCLASS()
class UBakuWheelRear : public UChaosVehicleWheel
{
	GENERATED_BODY()
public:
	UBakuWheelRear();
};

/**
 *  Stands between the keys and the car, so a key that is only on or off can drive it.
 *  - A held steering key turns the car at a rate that depends only on its speed, quicker than a real one, and most of it is there after a tenth of a second.
 *  - Space with a steering key is a drift: the tail comes out to about 40 degrees, the wheels in front look where the car goes, the gas keeps it going. Let go and it finds its hold again.
 *  - Without gas it slows down gently, and it stands still on a hill.
 *  Start the game with -BakuPlain for Unreal's example car as it was. Measured with tools/handling-test.zsh.
 */
UCLASS()
class UBakuDriving : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuDriving();

	/** Is the help on? */
	static bool Wanted();
	/** Sets the car up, before its physics is made. */
	static void Prepare(UChaosWheeledVehicleMovementComponent* Drive);

	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

	void Steer(float Value) { SteerKey = Value; }
	void Gas(float Value) { GasKey = Value; BrakeKey = 0.0f; }
	void Brake(float Value) { BrakeKey = Value; GasKey = 0.0f; }
	void NoBrake() { BrakeKey = 0.0f; }
	void Hand(bool bValue) { bHand = bValue; }

	/** Nobody sits in it any more. */
	void LetGo() { SteerKey = GasKey = BrakeKey = 0.0f; bHand = false; }

	/** What the car the player wears is like, against the sports car: gas, how fast it turns, and how fast it goes at most in m/s. */
	struct FTemper { float Gas = 1.0f, Turn = 1.0f, Top = 1000.0f; };
	FTemper Temper;

	/** How far the front wheels are turned, degrees. */
	float WheelsTurned() const { return WheelsNow; }

	bool IsPushing() const { return GasKey > 0.5f || BrakeKey > 0.5f; }
	/** How fast a held key turns the car at this speed (m/s), in radians a second. */
	static float MostTurn(float Speed);
	/** The gas as the engine gets it, 0 to 1. */
	float GasPressed() const { return GasNow; }
	/** The brake as the wheels get it, 0 to 1, and Space. */
	float BrakePressed() const { return BrakeNow; }
	bool IsHand() const { return bHand; }
	/** The steering key as it is pressed, -1 to 1. */
	float SteerPressed() const { return SteerKey; }
	/** How far the wheels are turned now, -1 left to 1 right of what is possible at this speed. */
	float Turned() const { return Key; }
	/** The way it goes against the way it looks, in degrees. */
	float Slide = 0.0f;
	/** 0 with full hold, 1 in a drift. */
	float Drifting = 0.0f;

private:

	float SteerKey = 0.0f;
	float GasKey = 0.0f;
	float BrakeKey = 0.0f;
	bool bHand = false;
	float Key = 0.0f;
	float Held = 0.0f;
	float Angle = 0.0f, WheelsNow = 0.0f;
	float GasNow = 0.0f;
	float BrakeNow = 0.0f;
};
