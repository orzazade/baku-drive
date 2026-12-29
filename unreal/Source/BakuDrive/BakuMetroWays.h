#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "BakuMetroWays.generated.h"

class ACharacter;

/**
 *  For tests: is any way of any station blocked, by the city or by the metro itself? The player is put through every gate, and from there his capsule goes everywhere it can get, over the whole station.
 *  -BakuMetroWays -BakuReport=<file> [-BakuMetroFrom=<station>, only this one] [-BakuMetroWalls, walls through all stations] [-BakuMetroStreet, a street with things in it at the gates of an empty map] [-BakuMetroSpoil=city]
 */
UCLASS()
class UBakuMetroWays : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:

	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float Delta) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UBakuMetroWays, STATGROUP_Tickables); }

private:

	void Check(bool bFine, const FString& What);
	void Finish();
	/** Everywhere he can get from here. */
	void Flood(int32 Station, const FVector& Feet);
	void Spread(int32 Station, const TArray<FVector>& From, double Pace, bool bAll);
	void Tell(int32 Station);
	void Pave();
	FVector Feet() const;

	enum EStep { Begins, GoesIn, IsIn, GoesOut };
	EStep Step = Begins;
	int32 Gate = 0, Last = -1, Bad = 0, Stations = 0, Gates = 0, Crossed = 0;
	float Clock = 0.0f, Whole = 0.0f;
	bool bCity = false, bStreet = false, bDone = false;
	TArray<FString> Notes;
	TWeakObjectPtr<ACharacter> He;
	TSet<FIntVector> Seen;
	int32 Platform = 0, Eyes = 0, Cameras = 0;
	TSet<int32> Shut, NoStreet, Dead;
	int32 Spares = 0;
	/** By name: what of the city is in his way, what the camera bumps into, and what only stands in the same place. */
	TMap<FString, int32> InWay, InSight, Crosses;
	TMap<FString, FVector> WayAt;
	/** Where he got no farther and why, and the place nearest to the platform he came to. */
	TArray<TPair<FVector, FString>> Ends;
	FVector Best = FVector::ZeroVector;
	/** A place on the platform he came to. */
	FVector Reached = FVector::ZeroVector;
	double Nearest = 1.0e12;
};
