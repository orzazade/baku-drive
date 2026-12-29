#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "CollisionQueryParams.h"
#include "PrimitiveComponentId.h"
#include "BakuMetroApart.generated.h"

class ACharacter;
class UPrimitiveComponent;

/**
 *  The metro and the city lie in the same place: a hall stands inside a house of the map, a passage crosses its cellars. So whoever is below belongs to the metro alone:
 *  his body and the camera meet only its pieces, only they are drawn, and there is no daylight. In the street it is the other way round, there the halls are not in the world at all.
 */
UCLASS()
class UBakuMetroApart : public UWorldSubsystem
{
	GENERATED_BODY()

public:

	/** What a piece of the metro is, for whoever bumps into it, and what a camera below looks with. Both have their names in DefaultEngine.ini. */
	static constexpr ECollisionChannel Piece = ECC_GameTraceChannel2;
	/** An app with new code and the settings of before does not know the channel of the camera; there Epic's "Traversable" serves, which the city lets through as well. */
	static ECollisionChannel Looks();
	/** To be called before a piece is registered. */
	static void Mark(UPrimitiveComponent* Part);
	/** For a question to the world about what he can touch now. */
	static FCollisionResponseParams Meets(const UObject* Who);
	static bool IsOurs(const AActor* Thing);

	static UBakuMetroApart* Of(const UObject* Who);
	/** Below or not, from this moment on. `bSky`: a station in the open, there the city is seen. */
	void Keep(bool bBelow, bool bSky);
	bool IsApart() const { return bApart; }
	/** How many of Epic's camera parts look with our channel now. */
	int32 Cameras() const { return Nodes.Num(); }
	void Shown(TSet<FPrimitiveComponentId>& Out) const;
	bool Hides() const { return bApart && !bAir; }
	/** Shapes of the street that are drawn below as well: the people of the film. */
	TArray<TWeakObjectPtr<UPrimitiveComponent>> Guests;
	/** How strong the lamps of the metro burn. Below there is an eye made for them; in the open the eye of the street looks, which takes in some ten times as much. */
	float Burn() const;

	/** For tests: another brightness of the eye below, or "off". */
	FString Eye;
	/** For tests: walls of a city that go straight through a station. */
	void Walls(int32 Station);
	/** A box as the city has them; one metre each way at scale 1. */
	void Block(const FTransform& Where);
	/** Many of them, in one thing. */
	void Blocks(const TArray<FTransform>& Where);

	virtual void Initialize(FSubsystemCollectionBase& All) override;
	virtual void Deinitialize() override;
	virtual void OnWorldBeginPlay(UWorld& World) override;

protected:

	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override { return WorldType == EWorldType::Game || WorldType == EWorldType::PIE; }

private:

	void Body(ACharacter* Who);
	void Eyes(bool bBelow);
	void Day(bool bOn);

	bool bApart = false, bAir = false;
	TWeakObjectPtr<ACharacter> Whose;
	FCollisionResponseContainer Was;
	struct FNode { TWeakObjectPtr<UObject> What; uint8* Where = nullptr; uint8 Had = 0; };
	TArray<FNode> Nodes;
	TArray<TWeakObjectPtr<AActor>> Darkened;
	TSharedPtr<class FBakuMetroSight, ESPMode::ThreadSafe> Sight;
};
