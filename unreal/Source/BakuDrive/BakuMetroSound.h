#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "BakuMetroSound.generated.h"

class UAudioComponent;
class USoundWaveProcedural;

/**
 *  What one hears in the metro: the air of the platform, a train that comes in, doors and their chime, and the ride inside the car, louder and higher the faster it goes. Real recordings, cut by
 *  tools/metro-sounds.zsh. A train that comes in is started so that it stands in the recording when it stands on the platform.
 */
UCLASS()
class UBakuMetroSound : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:

	virtual void Tick(float Delta) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UBakuMetroSound, STATGROUP_Tickables); }

	/** For tests: how many were started. */
	int32 Played = 0;

protected:

	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override { return WorldType == EWorldType::Game || WorldType == EWorldType::PIE; }

private:

	struct FVoice { TConstArrayView<int16> Raw; double At = 0.0, Pace = 1.0; float Loud = 0.0f, Wants = 0.0f; bool bLoop = false; uint64 Whose = 0; };
	void Start(const TCHAR* Kind, float Loud, uint64 Whose, double From = 0.0);
	void Listen(float Delta);
	void Fill(TArray<int16>& Out, int32 Count);

	bool bTried = false;
	FVoice Hall, Run;
	TArray<FVoice> Once;
	TMap<uint64, double> Known;	// what was started already, and when
	UPROPERTY() TObjectPtr<USoundWaveProcedural> Wave;
	UPROPERTY() TObjectPtr<UAudioComponent> Player;
};
