#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuStreets.h"
#include "BakuHelp.generated.h"

/** Tells the player the keys at the start and how to get free when the car hangs somewhere, and knows the way back to the nearest road. */
UCLASS()
class UBakuHelp : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuHelp();

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

	/** The nearest free place on a street, looking about the way the car looks now. Places closer than Skip centimetres don't count. */
	bool RoadNear(const FVector& At, float Yaw, FTransform& Spot, float Skip = 0.0f) const;

	/** Shows a line for some seconds. */
	void Tell(const FString& Words) { Say(Words); Clock = 7.0f; }
	/** What can be done here just now; shown as long as nothing else has to be said. Empty: nothing. */
	void Offer(const FString& Words) { Offered = Words; }
	const FString& Offers() const { return Offered; }

	/** The middle lines of all streets, for the motorcycle. */
	FBakuStreets Streets;

private:

	struct FLane { FVector At; FVector Way; float Aside; bool bOneWay; float Extra; };

	void Say(const FString& Words);

	TArray<FLane> Lanes;
	TSharedPtr<class SWidget> Box;
	/** Dark until the shapes of the city have come from the disk: before that the ground has holes and the car has corners. */
	TSharedPtr<class SBorder> Curtain;
	int32 Pictures = 0;
	float Since = 0.0f;
	TSharedPtr<class STextBlock> Line;
	TSharedPtr<class FBakuKeys> Keys;
	FVector Was = FVector::ZeroVector;
	float Clock = 0.0f;
	bool bStuck = false;	// it says so just now
	float Trying = 0.0f;
	FString Offered;
};
