#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "BakuPeople.h"
#include "BakuMetroCrowd.generated.h"

class ABakuMetroTrain;
class UInstancedStaticMeshComponent;

/**
 *  The passengers: they come down to the platform, wait, get in when the doors are open, ride a few stops and leave again. Like the trains they are a rule and no memory: who stands where depends on the
 *  clock alone, so nobody has to be moved while nobody looks. The figures are the ones of the pavements (BakuPeople). They walk straight and do not see each other; a real crowd can take their place:
 *  it needs, for everybody, where he comes from, his door, his place in the car and the two times, and that is what Trip holds.
 */
UCLASS()
class UBakuMetroCrowd : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:

	virtual void Tick(float Delta) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UBakuMetroCrowd, STATGROUP_Tickables); }

	/** For tests: how many are seen now, how many of them go through a door just now, and how many stood in a shut door. */
	/** For the film: nobody stands closer to the camera than this, in cm. */
	float Room = 0.0f;
	int32 Seen = 0, InDoors = 0, Hidden = 0, Caught = 0, MostSeen = 0, MostInDoors = 0;

protected:

	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override { return WorldType == EWorldType::Game || WorldType == EWorldType::PIE; }

private:

	struct FShown { FTransform At; float Numbers[4]; };
	/** One passenger at one stop: the way he goes and when. */
	struct FTrip { TArray<FVector, TInlineAllocator<6>> Way; double Starts = 0.0, Pace = 130.0; };
	static bool Along(const FTrip& Trip, double Time, FVector& At, double& Yaw, double& Gone);
	void Show(uint32 Who, const FVector& At, double Yaw, bool bWalks, double Gone);
	/** One train at its next stop: who stays, who gets out, who gets in. */
	void Train(int32 Which, int32 Number);

	TWeakObjectPtr<const UBakuPeople> People;
	/** The figures alone, on a map without the car. */
	UPROPERTY() TObjectPtr<UBakuPeople> Own;
	TArray<TArray<FShown>> Now;	// by figure
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Copies;
	UPROPERTY() TObjectPtr<AActor> Holder;
	/** The player, when the camera follows him. */
	TOptional<FVector> Him;
};
