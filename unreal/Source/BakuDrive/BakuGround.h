#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "BakuGround.generated.h"

/**
 *  Brings the pieces of the city's ground and houses (Ground_0, Ground_1, ...) into the city when the game opens it.
 *  The main level does not name them: whoever makes the app would then open the whole city at once, and that took 30 GB of memory.
 */
UCLASS()
class UBakuGround : public UWorldSubsystem
{
	GENERATED_BODY()

public:

	virtual void PostInitialize() override;

protected:

	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override { return WorldType == EWorldType::Game || WorldType == EWorldType::PIE; }
};
