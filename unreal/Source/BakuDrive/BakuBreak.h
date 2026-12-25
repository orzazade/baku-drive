#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuBreak.generated.h"

class ABakuCrowd;
class UInstancedStaticMeshComponent;
class UStaticMesh;

/**
 *  Trees, lamps, signs, benches and bins burst when the car hits them: they do not just fall over.
 *  A moment before the car touches one, its copy leaves the crowd and the pieces it was cut into (art/pieces/pieces.py) stand in the same place. The blow throws them: a trunk goes in logs,
 *  a stump stays, the crown comes down in parts, leaves, splinters, sparks and glass fly. The car goes on and loses a part of its speed, more for a thick tree than for a sign.
 *  Below walking speed all is as solid as before, unless the car pushes on.
 */
UCLASS()
class UBakuBreak : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuBreak();
	virtual void BeginPlay() override;
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

	/** Things broken so far, and what the last one was. */
	int32 Count = 0;
	FString Last;
	/** Things that can break in the whole city, and the shapes there are pieces for. */
	int32 Breakable = 0;
	int32 Cut = 0;
	/** The longest a break took, in milliseconds. */
	float Slowest = 0.0f;

	/** For tests: where the things of a kind stand, by the beginning of its name. */
	TArray<FTransform> Find(const FString& Name) const;
	/** For tests: is there still something solid or drawn at this spot? */
	bool Stands(const FString& Name, const FVector& Foot) const;
	/** For tests: half the solid length and depth of a shape, centimetres. */
	FVector2D Half(const FString& Name) const;
	/** How many wires hang at the pole at `Foot`. */
	int32 Tied(const FVector& Foot) const;
	/** For tests: pieces that hang in the air or lie under the ground. */
	int32 Lost() const;
	int32 Flying() const { return Pieces.Num(); }

private:

	struct FThing { FVector3f Foot; int32 Copy; uint16 Crowd; uint8 Kind; };
	struct FPiece
	{
		FTransform From; FVector Mid, At, Moves = FVector::ZeroVector, Axis = FVector::UpVector, Reach; FQuat Turned = FQuat::Identity;
		float Spin = 0.0f, Age = 0.0f, Look = 0.0f, Soft = 1.0f; double Floor = -1e9; bool bRests = false, bStays = false, bFloor = false;
	};

	void Break(const FThing& Thing, const FVector& Moves);
	/** Takes the copy out of the crowd and puts its pieces there. Gives the first of them, or -1 when it was gone already. */
	int32 Loose(ABakuCrowd* Crowd, int32 Copy, int32& Number);
	/** Takes the wires away that are tied to the pole at `Foot`; gives how many. */
	int32 Tear(const FVector& Foot);
	void Move(float Delta);
	bool Below(const FVector& At, double& Height) const;
	bool Meets(const FThing& Thing, const FVector& At, const FVector& Nose, const FVector& Side, double More) const;
	void Drop(int32 Which);

	UPROPERTY()
	TArray<TObjectPtr<ABakuCrowd>> Crowds;
	UPROPERTY()
	TArray<TObjectPtr<UInstancedStaticMeshComponent>> Drawn;
	/** All cut shapes, so they stay loaded. */
	UPROPERTY()
	TArray<TObjectPtr<UStaticMesh>> Shapes;
	TMap<FString, TArray<UStaticMesh*>> PiecesOf;
	/** Of each crowd: the middle and half the size of what is solid, seen from above. */
	TArray<FBox2D> Solids;
	TArray<FPiece> Pieces;
	TMap<FIntPoint, TArray<FThing>> Cells;
	float Pushing = 0.0f;
	/** From the car's zero to its nose, its tail and its side, centimetres. */
	double Front = 240.0, Tail = -240.0, Broad = 102.0;
};
