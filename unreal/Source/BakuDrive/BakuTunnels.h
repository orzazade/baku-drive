#pragma once

#include "Components/ActorComponent.h"
#include "CoreMinimal.h"
#include "BakuTunnels.generated.h"

class UPointLightComponent;

/** The lamps in the roof of a tunnel shine by themselves, but light up nothing. The nearest ones get a real light each, that moves on with the car. */
UCLASS()
class UBakuTunnels : public UActorComponent
{
	GENERATED_BODY()

public:
	UBakuTunnels();
	virtual void BeginPlay() override;
	virtual void TickComponent(float DeltaSeconds, ELevelTick Kind, FActorComponentTickFunction* Function) override;

private:
	struct FLamp { FVector3f At; FColor Colour; };
	TMap<FIntPoint, TArray<FLamp>> Lamps;
	UPROPERTY()
	TArray<TObjectPtr<UPointLightComponent>> Lights;
	/** Which lamp each light stands at, so that one that stays does not flicker. */
	TArray<FVector3f> Held;
};
