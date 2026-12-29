#pragma once

#include "CoreMinimal.h"

/**
 *  The streets as lines, to ask along which one something moves. The motorcycle needs it: the street straightens it and leads it through bends, and a square does not.
 */
class FBakuStreets
{
public:

	/** The middle line of one street, cm, and its width, cm. */
	void Add(const TArray<FVector>& Line, double Width);
	/** After the last one. */
	void Ready();
	bool IsEmpty() const { return Cells.IsEmpty(); }

	/** A place on a street. `Yaw`: the way it goes there, degrees, seen the way one rides. `Bend`: 1 / metres, plus to the right. `Aside`: cm to the right of its middle. */
	struct FSpot { int32 Street = INDEX_NONE; double Yaw = 0.0, Bend = 0.0, Aside = 0.0, Half = 0.0; };
	/** The street on which somebody at `At` rides who looks along `Yaw`. The one he was on (`Was`) is kept until another one fits clearly better. False on squares and off the road. */
	bool On(const FVector& At, double Yaw, int32 Was, FSpot& Spot) const;
	/** Does another street go off to this side (1 right, -1 left) of one that leads along `Along`, not further ahead than so many cm? */
	bool Leaves(const FVector& At, double Along, double Side, double Ahead) const;

private:

	struct FStreet { int32 First, Num; float Half; };
	double YawAt(int32 Point) const;
	template <class T> void Near(const FVector& At, int32 Round, T&& Each) const;

	TArray<FVector3f> Points;
	TArray<int32> Of;				// the street of each point
	TArray<FStreet> Streets;
	TArray<TPair<uint64, int32>> Cells;	// the square a piece begins in, and its first point; sorted
};
