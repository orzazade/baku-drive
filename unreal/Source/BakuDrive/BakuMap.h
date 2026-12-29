#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuMap.generated.h"

/**
 *  The round map in the corner and the blue street plate above it. What it looks like and why: DESIGN.md.
 *  Picture and street names come from tools/citygen (map.png, map.json).
 */
UCLASS()
class UBakuMap : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuMap();

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

	/** The street the car is on, in Azerbaijani. Empty when no street with a name is near. */
	const FString& GetStreet() const { return Street; }

	/** Where the story wants him, metres east and north: a red cross on the map, on its rim when it is far. */
	TOptional<FVector2D> Goal;
	/** The way he drives after his father, metres east and north. Empty: none. */
	TArray<FVector2D> Route;

private:

	bool ReadStreets();
	/** The name of the nearest street that goes about the way the car goes. */
	FString StreetAt(const FVector2D& At, const FVector2D& Way) const;

	struct FPart { FVector2D A; FVector2D B; int32 Name; };
	TArray<FString> Names;
	TArray<FPart> Parts;
	/** Which parts lie in each square of 50 m. */
	TMultiMap<FIntPoint, int32> Squares;

	FString Street;
	FString Next;
	float Since = 0.0f;
	float Around = 130.0f;
	FVector2D Corner = FVector2D::ZeroVector;
	FVector2D Whole = FVector2D(1.0, 1.0);

	UPROPERTY(Transient)
	TObjectPtr<class UTexture2D> Picture;

	TSharedPtr<class SBakuMap> Disc;
	TSharedPtr<class SWidget> Shown;
	TSharedPtr<class SWidget> Plate;
	TSharedPtr<class STextBlock> Words, Clock;
	int32 Told = -1;
	bool bBelow = false;
};
