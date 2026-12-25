#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "BakuTurning.generated.h"

/** Something that turns round its own middle all day, like the horses of the carousel on the boulevard. It stands still while nobody is near. */
UCLASS()
class ABakuTurning : public AActor
{
	GENERATED_BODY()

public:

	ABakuTurning();

	virtual void Tick(float Delta) override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Baku")
	TObjectPtr<class UStaticMeshComponent> Shape;

	/** Degrees in a second, against the clock as seen from above. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Baku")
	float Speed = 24.0f;
};
