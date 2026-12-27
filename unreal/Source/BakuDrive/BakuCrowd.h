#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "BakuCrowd.generated.h"

/**
 *  Thousands of copies of one shape, drawn in one go: windows, balconies, trees, lamps, parked cars.
 *  tools/unreal_city.py puts one in the city for every kind and calls Fill.
 */
UCLASS()
class ABakuCrowd : public AActor
{
	GENERATED_BODY()

public:

	ABakuCrowd();

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Baku")
	TObjectPtr<class UInstancedStaticMeshComponent> Copies;

	/** Lamps, trees, signs: solid, but only where the player is. */
	bool bNearOnly = false;

	/** Reads copies from target/city/copies.bin: 12 numbers each, in metres and degrees: x, y (north), z, turn, pitch, roll, size x y z, colour r g b. Gives how many now stand here. */
	UFUNCTION(BlueprintCallable, Category = "Baku")
	int32 Fill(const FString& File, int64 First, int32 Count);

	/** Gives a shape one solid box: its size and the middle of it, in centimetres. Replaces what was solid before. */
	UFUNCTION(BlueprintCallable, Category = "Baku")
	static void MakeSolid(class UStaticMesh* Shape, FVector Size, FVector Middle);

	/** Lifts the underside of a car's solid body to this height in centimetres, so it clears a kerb. Only what is solid changes, not what one sees. Gives how many corners moved. */
	UFUNCTION(BlueprintCallable, Category = "Baku")
	static int32 LiftBelly(class UPhysicsAsset* Car, float Height);

	/**
	 *  How far away these copies are still drawn: until they are smaller than about a dot and a half on the screen. The factor is metres for each metre of the shape, 0 is without end.
	 *  Going through the lists of eight million copies cost more than drawing them.
	 */
	void SetFar(float Factor);

	virtual void PreRegisterAllComponents() override;

protected:

	virtual void BeginPlay() override;
};
