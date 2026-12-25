#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuTraffic.generated.h"

class ABakuCrowd;
class UBoxComponent;
class UInstancedStaticMeshComponent;

/**
 *  The other cars on the road. They are the same shapes that stand parked at the kerbs, and follow the lanes that tools/traffic made out of the streets.
 *  Only some dozens are there at a time, around the player; who falls behind comes back further ahead. They keep their distance, slow down for bends,
 *  let each other pass at crossings, wait at red lights, stop for the player, blow the horn, and drive round who stands in the way. Run into one and it is a car of iron: both take their share of the blow.
 *  Robots and cameras drive an empty city, unless they ask for the cars with -BakuTraffic. -BakuEmpty takes them away for everybody.
 */
UCLASS()
class UBakuTraffic : public UActorComponent
{
	GENERATED_BODY()

public:

	/** One car. Metres and metres per second, but for what the engine is told. */
	struct FCar
	{
		TObjectPtr<UBoxComponent> Body;
		TObjectPtr<UInstancedStaticMeshComponent> Shape;
		FVector Half = FVector::ZeroVector;		// of its box, cm
		float Long = 4.4f;
		float Mass = 1350.0f;
		float Taste = 1.0f;						// some hurry, some don't
		TArray<int32, TInlineAllocator<12>> Route;	// where it is, and where it goes next: lane, turn, lane, ...
		int32 Past = INDEX_NONE;				// where its rear may still be
		float S = 0.0f;							// how far along the first of its route
		float V = 0.0f;
		float Waits = 0.0f, Stands = 0.0f;		// s it has stood: without the time at red lights, and all of it
		float Lift[2] = { 0.0f, 0.0f };			// the ground under its axles against the lane, cm
		FVector Moves = FVector::ZeroVector;	// cm/s
		bool bHit = false;						// it has left its lane: from here on it belongs to the physics
		float Since = 0.0f;						// s on the road, or since it was hit
		uint32 Who = 0;							// a number for life
		float Aside = 0.0f, Lean = 0.0f;		// metres to the right of its lane while it drives round something, and how much that grows with every metre
		float AsideTo = 0.0f;
		float Patience = 2.0f, Quiet = 0.0f;	// s it stands before it blows the horn, and until it may again
		int32 Blows = 0;
		float Turned = 0.0f, Stops = 0.0f, Tyre = 0.0f;	// how far its wheels have gone round, how hard it brakes (0 to 1), radius of the tyre in cm
		bool bRed = false;						// the light at the end of its lane tells it to wait
	};

	UBakuTraffic();

	virtual void BeginPlay() override;
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

	/** Is this one of ours? */
	bool Owns(const UPrimitiveComponent* What) const;
	/**
	 *  The player's car ran into one of ours, or the other way round. `Out`: away from it. `Before`: how the player's car moved, cm/s.
	 *  Gives how hard it was in m/s, 0 when they only touch, and in `After` how the player's car moves now.
	 */
	float Strike(const UPrimitiveComponent* Theirs, const FVector& Where, const FVector& Out, const FVector& Before, FVector& After);

	const TArray<FCar>& All() const { return Cars; }
	/** Why the last one that wanted to drive round something could not. */
	mutable FString No;
	/** In words why it stands, for tests. */
	FString Why(int32 Me) const { FString Text; Say = &Text; int32 Cause; Want(Me, Cause); Say = nullptr; return Text; }
	/** For tests: takes all cars away and fills the streets again, as at the start. */
	void Again();
	/** Takes away who stands within so many centimetres of a spot: the player is put there. */
	void Clear(const FVector& At, double Far);
	bool IsOn() const { return bOn; }
	/** The light a path leads to: 0 red, 1 amber, 2 green; INDEX_NONE without one. */
	int32 Light(int32 Path) const { return Shows(Paths[Path]); }
	/** How far its nose is from the line where it would wait for that light. */
	float ToLine(const FCar& Car) const { return Paths[Car.Route[0]].Wait - Car.S - Car.Long * 0.5f; }

	/** How many were hit so far, and how many of them by another of ours that flew into them. How often a horn was blown, how often one drove round something. */
	int32 Struck = 0, Knocked = 0, Horns = 0, Rounds = 0;
	/** The longest time one picture took, ms. */
	float Slowest = 0.0f;

private:

	/** `Wait`: how far along it cars stand at a red light, or -1. `Shift` and `Green` say when it is green, as parts of a round. */
	struct FPath { int32 First, Num, FirstNext, Nexts, FirstClash, Clashes, Rank; float Speed, Wait, Shift, Green; };
	struct FKind { ABakuCrowd* Crowd; FVector Size; float Mass; int32 Share; };

	bool Read();
	int32 Shows(const FPath& Path) const;
	/** Must one with its nose `Far` metres before the line of this path wait there? */
	bool Red(const FPath& Path, float Far, float V) const;
	/** Does a red light on its way tell it to wait within so many metres of its nose? */
	bool RedAhead(const FCar& Car, float To) const;
	float LongOf(int32 Path) const { const FPath& P = Paths[Path]; return Run[P.First + P.Num - 1]; }
	/** The spot `S` metres along a path, and which way it goes there. */
	FVector On(int32 Path, float S, FVector* Way = nullptr) const;
	/** The spot so far ahead of the middle of the car on its route, behind it for less than 0. */
	FVector Ahead(const FCar& Car, float Far, FVector* Way = nullptr) const;
	void Extend(FCar& Car) const;
	/** May the car drive onto the turn that begins `Far` metres before it? */
	bool Free(int32 Me, int32 At, float Far) const;
	/** How it wants to speed up, m/s2. `Cause`: 1 the player is in its way, 2 a wreck is, and `At` how many metres before its nose. */
	float Want(int32 Me, int32& Cause, float* CauseAt = nullptr) const;
	/** Can it drive on `To` metres beside its lane: nothing stands there, nobody comes, no kerb? For 0 only what lies on the road is asked. */
	bool Passes(int32 Me, float To) const;
	/** Is this spot before the eyes of the player, and no house between? */
	bool Seen(const FVector& At) const;
	/** From here on it is a lump of iron. `Push` in kg cm/s, at `Where`. */
	void Loosen(FCar& Car, const FVector& Push, const FVector& Where);
	/** One that was knocked off its lane flies into something. */
	UFUNCTION() void OnKnock(UPrimitiveComponent* Mine, AActor* Other, UPrimitiveComponent* Theirs, FVector Push, const FHitResult& Hit);
	void Place(FCar& Car, bool bNear, float Delta);
	bool Add(bool bFirst);
	void Remove(int32 Which);

	mutable FString* Say = nullptr;
	bool bOn = false;
	int32 Lanes = 0;
	/** The lights of the city: one round, and amber, in seconds. The material of the lamps counts from the same clock with the same numbers. */
	float Round = 44.0f, Amber = 3.0f;
	TArray<FPath> Paths;
	TArray<FVector3f> Points;
	TArray<float> Run;
	TArray<TPair<int32, float>> Nexts;
	TArray<int32> Clash;
	/** Where lanes are, in squares of 100 m. */
	TMap<FIntPoint, TArray<TPair<int32, float>>> Squares;
	TArray<FKind> Kinds;
	int32 Shares = 0;
	TArray<FCar> Cars;
	UPROPERTY() TObjectPtr<AActor> Road;
	/** The paint of wheels and lamps that can turn and shine, made by tools/unreal_city.py. */
	UPROPERTY() TObjectPtr<class UMaterialInterface> Moving;
	UPROPERTY() TObjectPtr<class UPhysicalMaterial> Iron;
	uint32 Pictures = 0, LastWho = 0;
	float SinceHorn = 0.0f, Pushing = 0.0f;
	FRandomStream Dice;
};
