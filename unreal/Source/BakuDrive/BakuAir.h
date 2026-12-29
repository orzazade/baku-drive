#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuAir.generated.h"

class UAudioComponent;
class USoundWaveProcedural;

/**
 *  The sound of the city itself: far traffic, the sea at the Boulevard, wind on the hills, sparrows and leaves in a park, crickets there at night, the murmur where people are, cups at the tea
 *  tables, a fountain, the hum under the street. Loops of real recordings (Content/Sounds/air*.wav, two channels, made by tools/sounds.py) that swell and fade with where one is; twice a second
 *  it looks around. Between them single ones, now and then and from some side: a gull, a crow, a dog far away.
 */
UCLASS()
class UBakuAir : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuAir();
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

	enum EWhat { City, CityNight, Sea, Wind, Park, Crickets, Crowd, Cafe, Fountain, Under, Kinds };
	/** How loud each of them should be where `At` is, 0 to 1. For tests too. */
	bool IsBridge(const FVector& At, const struct FCollisionQueryParams& Rule) const;
	void Listen(const FVector& At, bool bInCar, float (&Loud)[Kinds]) const;
	static const TCHAR* NameOf(int32 What);

private:

	struct FLoop { TConstArrayView<int16> Raw; int64 At = 0; float Loud = 0.0f, Wants = 0.0f; };
	void Fill(TArray<int16>& Out, int32 Count);
	void Single();

	FLoop Loops[Kinds];
	/** Where the fountains stand. */
	TArray<FVector> Jets;
	UPROPERTY()
	TObjectPtr<USoundWaveProcedural> Wave;
	UPROPERTY()
	TObjectPtr<UAudioComponent> Player;
	float Next = 0.0f, Alone = 9.0f;
	bool bCar = true, bClosed = false;
	/** How much of the engine the walls give back here (BakuEcho). */
	float Echo = 0.0f;
};
