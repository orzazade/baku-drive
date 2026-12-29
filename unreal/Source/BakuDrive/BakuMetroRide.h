#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "BakuMetroRide.generated.h"

class ACharacter;
class ABakuMetroTrain;
class ABakuWalker;
class UBakuMetro;

/**
 *  The player in the metro: through the gates between city and station with a short fade, carried by moving stairs, never caught in a door, back on the platform when he falls on the track, and told where
 *  he is and what comes next. How he walks, and that a train carries him, is Unreal's own.
 */
UCLASS()
class UBakuMetroRide : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:

	/** F: goes through the gate that is near. False when there is none. */
	static bool Use(ABakuWalker* Who);
	/** He is on his way through a gate: until he stands again, no key may take him anywhere else. */
	static bool Busy(const ABakuWalker* Who);
	/** R below the street: up to the door of the station he is in. True when the metro has dealt with the key, also when it only told him something. */
	static bool Rescue(ABakuWalker* Who);
	/** Says on the screen what F does here, when there is a gate. */
	static void Offer(const ABakuWalker* Who);
	/** The line for somebody in the street who has a way into the metro close by: which station, and how one gets in. Empty when there is none. */
	static FString Hint(const AActor* Who, bool bDrives);
	/** Nobody gets up into the street there yet. */
	bool Shut(int32 Station) const;
	/** Does F lead in there, and out again? */
	bool Opens(int32 Gate) const;
	/** Where he can stand outside of a gate, the nearest first; empty when the gate stays shut. */
	const TArray<FVector>& Street(int32 Gate) const;
	/** The gate he left by last. */
	int32 WentBy = -1;

	virtual void Tick(float Delta) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UBakuMetroRide, STATGROUP_Tickables); }

	/** For robots and pictures. */
	bool Enter(ACharacter* Who, int32 Gate);
	bool Leave(ACharacter* Who, int32 Station, int32 Door);
	bool IsBusy() const { return Step != None; }
	int32 Falls = 0, Freed = 0;
	/** Where each of the falls was. */
	TArray<FString> Fell;
	const FString& Sign() const { return Says; }
	/** What stands on the plate of the small map below: the next station in a train, else the one he is in. */
	FString Place() const;

protected:

	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override { return WorldType == EWorldType::Game || WorldType == EWorldType::PIE; }

private:

	enum EStep { None, Darkens, Waits, Lightens };
	struct FNear { int32 Gate = INDEX_NONE, Station = INDEX_NONE, Door = INDEX_NONE; bool bOut = false; };
	FNear Find(const FVector& Feet) const;
	bool Go(ACharacter* Who, const FVector& To, double Yaw, int32 Station, bool bUnder);
	void Pass(float Delta);
	void Carry(ACharacter* Who, float Delta);
	void Guard(ACharacter* Who, float Delta);
	void Tell(ACharacter* Who);
	static FVector FeetOf(const ACharacter* Who);
	void Dark(const ACharacter* Who, bool bOn) const;

	EStep Step = None;
	float Clock = 0.0f, Low = 0.0f;
	TWeakObjectPtr<ACharacter> Walker;
	FVector Aim = FVector::ZeroVector, Safe = FVector::ZeroVector, Home = FVector::ZeroVector;
	bool bReturns = false;
	/** The station whose floor he stood on last, -1 after a ride: where two lie over one another only this one counts. */
	int32 Ground = -1;
	double AimYaw = 0.0, SafeYaw = 0.0;
	int32 AimStation = INDEX_NONE;
	/** The gate he came in by, -1 after a ride. */
	int32 CameBy = -1;
	mutable TMap<int32, TArray<FVector>> Streets;
public:
	/** For each gate that stays shut: what its places failed on. */
	mutable TMap<int32, FString> Why;
	bool bAimUnder = false;
	FString Says;
	int32 Told = -1;
	bool bToldStands = false;
};
