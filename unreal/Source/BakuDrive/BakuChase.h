#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuChase.generated.h"

/**
 *  The camera behind the car. The car fills about a quarter of the picture and stands in its lower part, so one sees the street and the houses.
 *  Faster: further back and a wider view. In a bend it looks where the car will go. Up and down hills it leans with the street. A wall behind it pushes it closer.
 *  Hold C to look back, move the mouse to look around. The numbers for a check: Distance, Share, Pushed.
 */
UCLASS()
class UBakuChase : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuChase();

	virtual void BeginPlay() override;
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

	/** The mouse: to the side, and up over the car or down to the road. The height stays as it was set, the side comes back while driving. */
	void Look(float Degrees) { Around += Degrees; Still = 0.0f; }
	void LookUp(float Degrees) { Height = FMath::Clamp(Height + Degrees, -13.0f, 60.0f); Still = 0.0f; }
	/** The wheel of the mouse: nearer or farther. */
	void Nearer(float Steps) { Room = FMath::Clamp(Room * FMath::Pow(0.9f, Steps), 0.55f, 2.6f); }
	float GetHeight() const { return Height; }
	float GetAround() const { return Around; }
	void LookBack(bool bValue) { bBack = bValue; }
	/** At once behind the car, after it was put somewhere else. */
	void Jump() { bJump = true; }

	/** Metres from the car's middle to the camera, and how much of the picture's width the car fills. */
	float Distance = 0.0f;
	float Share = 0.0f;
	/** Does a wall hold the camera closer than it wants? */
	bool bPushed = false;

private:

	float Yaw = 0.0f;
	float Slope = 0.0f;
	float Reach = 0.0f;
	float Fast = 0.0f;
	float Around = 0.0f;
	float Height = 0.0f;
	float Room = 1.0f;
	float Still = 0.0f;
	bool bBack = false;
	bool bJump = true;
};
