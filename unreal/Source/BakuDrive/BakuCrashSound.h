#pragma once

#include "CoreMinimal.h"

/** The sound of a car hitting a wall, made from numbers: a thump, folding metal, a panel that rings, and glass when it was hard. */
namespace BakuCrashSound
{
	constexpr int32 Rate = 48000;

	/** `Hit`: speed into the wall in m/s. The same seed gives the same sound. */
	TArray<int16> Make(float Hit, int32 Seed);

	/** Plays it now. */
	void Play(const UObject* World, float Hit);

	/** For checks: writes a wav file. */
	bool Save(const TArray<int16>& Sound, const FString& File);
}
