#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "BakuBarrier.generated.h"

/** The arm of an automatic barrier. It lifts when the player's car comes, and goes down when it is gone. Its post is a copy like all other street things. */
UCLASS()
class ABakuBarrier : public AActor
{
	GENERATED_BODY()

public:

	ABakuBarrier();

	virtual void BeginPlay() override;
	virtual void Tick(float Delta) override;

	/** 0 is down, 1 is up. */
	float GetOpen() const { return Open; }

	/** Its zero is where the arm turns, the arm lies along +X. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Baku")
	TObjectPtr<class UStaticMeshComponent> Arm;

private:

	float Open = 0.0f;
	float Alone = 10.0f;
	/** The middle of the way it closes. */
	FVector Middle = FVector::ZeroVector;
};
