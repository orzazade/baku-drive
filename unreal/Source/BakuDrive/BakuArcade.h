#pragma once

#include "CoreMinimal.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "BakuArcade.generated.h"

/**
 *  The driving of ArcadeCarPhysics by Sergey Makeev in our cars: https://github.com/SergeyMakeev/ArcadeCarPhysics, made for the fun of driving with keys, "for games like GTA".
 *  How the tyres hold, how the wheels turn under a held key, the engine as a plain curve of speed, Space, the hold back after a brake or a jump, and his own numbers.
 *  The body, the springs, the crashes, the gears (for the sound) and the spinning wheels stay Unreal's.
 *
 *  ArcadeCarPhysics is under the MIT licence:
 *
 *  Copyright (c) 2018 Sergey Makeev
 *
 *  Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software
 *  without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit
 *  persons to whom the Software is furnished to do so, subject to the following conditions:
 *
 *  The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
 *
 *  THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR
 *  PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
 *  OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
 */
namespace BakuArcade
{
	/** Does the player's car drive like this now? */
	bool On();
	void Set(bool bOn);

	/** The keys, from the picture's side to the car's sum: -1 to 1, gas less brake, and Space. */
	void Keys(float Steer, float Gas, bool bHand);

	/** How strong the car is against the sports car, and how fast it goes at most. */
	void Temper(float Pull, float Top);

	/** After a hit the tyres hold little for a moment, or they would stop the car's spin at once. */
	void Jolt(float Seconds);

	/** 0 with full hold, 1 while Space lets it slide. */
	float Loose();
	/** How far the front wheels are turned, degrees, right is more than 0. */
	float Turned();
}

/** Unreal's car with a place for other tyres. */
UCLASS()
class UBakuWheels : public UChaosWheeledVehicleMovementComponent
{
	GENERATED_BODY()
public:
	virtual TUniquePtr<Chaos::FSimpleWheeledVehicle> CreatePhysicsVehicle() override;
};
