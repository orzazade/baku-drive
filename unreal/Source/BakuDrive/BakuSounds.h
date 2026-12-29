#pragma once

#include "CoreMinimal.h"

/** Short sounds out of Content/Sounds, mixed by tools/sounds.py from real recordings: tree, lamp, sign, plank, box, stone, glass, bush, bump, knock, crash, door, step. Another one of its kind each time, never twice the same pitch. */
namespace BakuSounds
{
	/** Plays one now. `Loud` 0 to 1, `Deep` below 1 is a lower voice, for bigger things. */
	void Play(const UObject* World, const FString& Kind, float Loud, float Deep = 1.0f);

	/** From so many m/s on a window goes, with its glass. */
	constexpr float Breaks = 9.0f;

	/** A car is hit, so hard (m/s): a bumper, a pressed door, or metal that folds, and glass only when it breaks. */
	void Hit(const UObject* World, float Hard, float Loud, float Deep = 1.0f);

	/** A sound made in memory, played once, `Seconds` long. Unreal plays silence for ever after such a sound and keeps its place, so it is stopped here. */
	void Once(const UObject* World, class USoundWave* Wave, float Loud, float Deep, float Seconds);

	/** A sound that has no end, called with every picture: starts it, and again if Unreal ever drops it. True when it was started now. */
	bool Keep(const UObject* World, class USoundWave* Wave, TObjectPtr<class UAudioComponent>& Player);

	/** One of a kind as it lies in its file: 48,000 numbers a second. Empty when there is none. */
	TConstArrayView<int16> Raw(const FString& Kind, int32 Which);

	/** How many sounds of a kind are there. */
	int32 Number(const FString& Kind);

	/** Played so far, for tests. */
	extern int32 Played;
}
