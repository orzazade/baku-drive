#pragma once

#include "CoreMinimal.h"

class ABakuDrivePawn;
class UChaosWheeledVehicleMovementComponent;

/**
 *  Epic's own driving in our cars: engine, gears, tyres, springs, weight and steering of the cars of Epic's City Sample, as Epic set them (`tools/epic-driving.zsh`), and none of
 *  the helping forces of `UBakuDriving`. Only the size of the wheels is ours. Each of our kinds drives like the car of Epic's that is nearest to it.
 *  V tries another one. Without Epic's files, or with `-BakuOwnDrive`, the car drives the old way.
 */
namespace BakuEpicDrive
{
	/** Before the car is made: the settings of car `Which` (Epic's number). False when they are not there. */
	bool Put(UChaosWheeledVehicleMovementComponent* Drive, int32 Which);

	/** The same for a car that is there already. */
	void Change(ABakuDrivePawn* Car, int32 Which);

	/** Epic's car for one of our kinds, an empty name is the sports car. */
	int32 For(const FString& Kind);

	/** The key: the next one to try. */
	void Next(ABakuDrivePawn* Car);

	/** Epic's number of what it drives like now, 0 the old way. */
	int32 Now();

	/** What is left of the grip of the rear tyres while Space is held. */
	float Loose();
}
