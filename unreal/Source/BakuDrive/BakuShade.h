#pragma once

#include "CoreMinimal.h"
#include "Components/StaticMeshComponent.h"
#include "BakuShade.generated.h"

/** The dark patch on the road under the sports car. The cars of the street have theirs in their shape (tools/car_shade.py); in the shade of a house nothing else shows that the wheels touch the road. */
UCLASS()
class UBakuShade : public UStaticMeshComponent
{
	GENERATED_BODY()

public:

	UBakuShade();

	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

private:

	bool bPainted = false;
};
