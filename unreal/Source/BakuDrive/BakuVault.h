#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuVault.generated.h"

/**
 *  Over walls, benches and bonnets, up on kiosks and low roofs. The moves and all that chooses them are Epic's (AC_TraversalLogic of the Game Animation Sample, on Space); Epic marks by hand
 *  what can be climbed. Baku has too many walls for that: this one looks where he goes, measures what stands in his way and lays one of Epic's marks over it, unseen.
 */
UCLASS()
class UBakuVault : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuVault();

	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

	/** What stands before him: the middle of its upper edge on his side, which way that side looks, how high above his feet, how deep to the other edge (0: no other edge near), cm. */
	struct FFound { FVector Edge, Out; float High = 0.0f, Deep = 0.0f; TWeakObjectPtr<UPrimitiveComponent> What; };
	bool Look(const FVector& Feet, const FVector& Way, FFound& Found) const;

	/** How often he went over or up something, for tests. */
	int32 Done = 0;

private:

	void Mark(const FFound& Found);
	void Unmark();

	UPROPERTY()
	TObjectPtr<AActor> Block;
	/** What he goes over does not stop his body while he does. */
	TWeakObjectPtr<UPrimitiveComponent> Under;
	bool bOver = false;
	float Next = 0.0f;
	FFound Last;
};
