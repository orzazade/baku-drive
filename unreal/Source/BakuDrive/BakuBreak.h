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
	virtual void EndPlay(const EEndPlayReason::Type Why) override;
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
	/** Whether a shape is one that breaks, by its name and its folder: then it is solid only near the player, see `Near`. */
	static bool Breaks(const FString& Name, const FString& Folder) { return KindOf(Name, Folder) != INDEX_NONE; }
	/** No lamp, tree or sign stands within `Wide` centimetres of this line, but for the one whose foot is at `But`. Far from the player the physics does not know them. */
	bool Clear(const FVector& From, const FVector& To, double Wide, const FVector* But = nullptr) const;

	/** How many trees, and how many tea tables and chairs, stand within `Room` centimetres. */
	void Around(const FVector& At, double Room, int32& Trees, int32& Tables) const;

private:

	struct FThing { FVector3f Foot; int32 Copy; uint16 Crowd; uint8 Kind; };
	struct FPiece
	{
		FTransform From; FVector Mid, At, Moves = FVector::ZeroVector, Axis = FVector::UpVector, Reach; FQuat Turned = FQuat::Identity;
		float Spin = 0.0f, Age = 0.0f, Look = 0.0f, Soft = 1.0f, Shut = 0.0f; double Floor = -1e9; bool bRests = false, bStays = false, bFloor = false;
	};

	void Break(const FThing& Thing, const FVector& Moves);
	/** Takes the copy out of the crowd and puts its pieces there. Gives the first of them, or -1 when it was gone already. */
	int32 Loose(uint16 Crowd, int32 Copy, int32& Number);
	/** Takes the wires away that are tied to the pole at `Foot`; gives how many. */
	int32 Tear(const FVector& Foot);
	void Move(float Delta);
	bool Below(const FVector& At, double& Height) const;
	bool Meets(const FThing& Thing, const FVector& At, const FVector& Nose, const FVector& Side, double More) const;
	void Drop(int32 Which);
	static int32 KindOf(const FString& Name, const FString& Folder);
	/**
	 *  Gives everything that breaks and stands near `At` a solid box, and takes it from what is far. Half a million of them, solid all the time, held the game up for six seconds twice at every
	 *  start (26 Dec 2026): the engine's list of solid things takes four times as long when there are twice as many.
	 */
	void Near(const FVector& At);
	static uint64 Key(uint16 Crowd, int32 Copy) { return uint64(Crowd) << 32 | uint32(Copy); }
	/** Takes the solid box of one thing away. */
	void Soften(uint16 Crowd, int32 Copy);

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
	/** Of each crowd: its solid box, nothing where one drives through. */
	TArray<FBox> Blocks;
	/** The boxes near the player, their things, and those that wait for the next one. They belong to a crowd of their own: whoever looks for the ground looks through crowds. */
	UPROPERTY()
	TObjectPtr<ABakuCrowd> Guard;
	UPROPERTY()
	TArray<TObjectPtr<class UBoxComponent>> Spare;
	UPROPERTY()
	TMap<uint64, TObjectPtr<class UBoxComponent>> Boxes;
	FIntPoint NearCell = FIntPoint(MAX_int32, MAX_int32);
	TArray<FPiece> Pieces;
	TMap<FIntPoint, TArray<FThing>> Cells;
	float Pushing = 0.0f;
	/** From the car's zero to its nose, its tail and its side, centimetres. */
	double Front = 240.0, Tail = -240.0, Broad = 102.0;
};
