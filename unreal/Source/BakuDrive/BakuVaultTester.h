#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuVaultTester.generated.h"

/** For tests (`-BakuVaultTest`): on an empty floor high over the city he runs at a bench, a garden wall, a thick wall, a platform and a wall that is too high, and jumps before each. */
UCLASS()
class UBakuVaultTester : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuVaultTester();

	virtual void BeginPlay() override;
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

private:

	void Finish();

	int32 Part = -1, Had = 0, Shots = 0;
	float Clock = 0.0f, Jumped = -1.0f, Top = 0.0f, Still = 0.0f;
	bool bGood = true;
	FString Text;
};
