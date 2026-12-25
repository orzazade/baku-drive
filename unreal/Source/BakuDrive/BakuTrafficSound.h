#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuTrafficSound.generated.h"

/** What one hears of the other cars, left and right: the nearest ones roll by (a real car at 50 km/h, faster and slower, higher when it comes and lower when it goes), and horns. */
struct FBakuTrafficVoice
{
	static constexpr int32 Rate = 48000, Most = 6;

	/** One car as the ear has it: who (any number that stays the same), metres away, -1 left to 1 right, its speed and how fast it comes nearer, m/s. */
	struct FHeard { uint32 Who = 0; float Far = 0.0f, Side = 0.0f, Speed = 0.0f, Comes = 0.0f; };

	void Horn(float Far, float Side, uint32 Who);
	/** Left and right in turns, `Count` pairs. */
	void Fill(TArray<int16>& Out, int32 Count, TConstArrayView<FHeard> Cars);

private:

	struct FRolling { uint32 Who = 0; double At = 0.0; float Loud = 0.0f, Side = 0.0f, Pace = 1.0f, ToLoud = 0.0f, ToSide = 0.0f, ToPace = 1.0f; };
	struct FBlow { TConstArrayView<int16> Sound; double At = 0.0; float Loud = 0.0f, Side = 0.0f, Pace = 1.0f; };

	FRolling Rolling[Most];
	TArray<FBlow, TInlineAllocator<4>> Blows;
	TConstArrayView<int16> Road;
};

UCLASS()
class UBakuTrafficSound : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuTrafficSound();

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

	/** The car with this number blows its horn, at this place. */
	void Horn(const FVector& At, uint32 Who);

private:

	/** Metres away and left or right, for who sits behind the camera. */
	void Hear(const FVector& At, float& Far, float& Side) const;

	FBakuTrafficVoice Voice;

	UPROPERTY()
	TObjectPtr<class USoundWaveProcedural> Wave;

	UPROPERTY()
	TObjectPtr<class UAudioComponent> Player;
};
