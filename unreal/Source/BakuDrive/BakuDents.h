#pragma once

#include "CoreMinimal.h"

class USceneComponent;
class UMaterialInterface;

/**
 *  Bent metal. A car that hit something keeps the mark: up to six dents, each a place on the skin, the way into the car, how deep and how wide. The paint does the bending
 *  (tools/unreal_dents.py makes a soft copy of every car paint in /Game/Dents); a car without a dent wears its plain paint and costs nothing more.
 */
namespace BakuDents
{
	constexpr int32 Most = 6;	// as in tools/unreal_dents.py
	constexpr int32 First = 12;	// the first of 24 numbers of the primitive

	/** What was hit: a post, the corner or nose of another car, a wall. */
	enum class EWide : uint8 { Post, Car, Wall };

	/** cm that the metal gives way when it is hit at so many m/s. */
	float Depth(float Speed, EWide Wide);
	/** Adds a dent, or makes one close by deeper. `At` and `Into` in the frame of the car's shape (cm). */
	void Add(TArray<FVector4f>& Dents, const FVector& At, const FVector& Into, float Deep, EWide Wide, bool bLong);
	/** Bends a shape and all plain shapes that hang on it. The dents are written in the frame of `Whole`. No dents make it new again. */
	void Show(USceneComponent* Whole, const TArray<FVector4f>& Dents);
	/** The soft paints, loaded once so that the first crash does not wait for the disk. Whoever asks holds them. */
	void Load(TArray<TObjectPtr<UMaterialInterface>>& Held);
}
