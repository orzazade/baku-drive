#pragma once

#include "CoreMinimal.h"

/** The street answers: engines, tyres and crashes come back from the walls of a tunnel, from under a bridge and from houses that stand close on both sides. The echo itself is
	Unreal's own reverb; here is only which room it is and how much of it one hears. */
namespace BakuEcho
{
	/** This sound comes back from the walls. Call it before the sound is played. */
	void Give(class USoundWave* Wave);

	/** How much comes back at `At`, 0 to 1: `Side` points to the right of the street, `bClosed` in a tunnel or a hall, `bBridge` under a bridge. */
	float Much(const UWorld* World, const FVector& At, const FVector& Side, bool bClosed, bool bBridge, const struct FCollisionQueryParams& Rule);

	/** With every picture: goes to that much within half a second, in the room that fits. */
	void Go(const UObject* World, float Much, bool bClosed, float Delta);

	/** What one hears of it now. */
	float Now();
}
