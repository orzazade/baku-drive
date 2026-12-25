#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "BakuLight.generated.h"

/**
 *  The light and the colours of the city: sun, sky and what the eye makes of it. tools/unreal_city.py only puts the lamps there, the values are here,
 *  so a new light needs a minute (tools/app.zsh code) and not a new city. To try others without building: -BakuSet, see BakuPhotographer.cpp, it comes after this.
 */
UCLASS()
class UBakuLight : public UWorldSubsystem
{
	GENERATED_BODY()

public:

	virtual void OnWorldBeginPlay(UWorld& City) override;
};
