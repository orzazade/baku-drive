#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuTraffic.generated.h"

class ABakuCrowd;
class UBoxComponent;
class UInstancedStaticMeshComponent;
class UMeshComponent;

/**
 *  The other cars on the road. They are the same shapes that stand parked at the kerbs, and follow the lanes that tools/traffic made out of the streets.
 *  Only some dozens are there at a time, around the player; who falls behind comes back further ahead. They keep their distance, slow down for bends,
 *  let each other pass at crossings, wait at red lights, stop for the player, blow the horn, and drive round who stands in the way. Run into one and it is a car of iron: both take their share of the blow.
 *  Cars that stand parked at the kerb are nobody's wall either: hit one and it becomes one of these, a lump of iron that slides away. Its place is filled again when the player is far off.
 *  Robots and cameras drive an empty city, unless they ask for the cars with -BakuTraffic. -BakuEmpty takes them away for everybody.
 */
UCLASS()
class UBakuTraffic : public UActorComponent
{
	GENERATED_BODY()

public:

	/** What a car looks like: which kind it is, and its paint. The player's own sports car is no kind. */
	struct FLook { int32 Kind = INDEX_NONE; TArray<float, TInlineAllocator<4>> Paint; TArray<FVector4f> Dents; };

	/** One car. Metres and metres per second, but for what the engine is told. */
	struct FCar
	{
		TObjectPtr<UBoxComponent> Body;
		TObjectPtr<UMeshComponent> Shape;
		FLook Look;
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
		float Hops = 0.0f;						// s until a pushed one looks for the next kerb
		uint32 Who = 0;							// a number for life
		float Aside = 0.0f, Lean = 0.0f;		// metres to the right of its lane while it drives round something, and how much that grows with every metre
		float AsideTo = 0.0f;
		bool bMakesWay = false;					// it moves over for the player, who comes up fast
		float Way = 0.0f;						// s it still stays there
		float Patience = 2.0f, Quiet = 0.0f;	// s it stands before it blows the horn, and until it may again
		int32 Blows = 0;
		float Turned = 0.0f, Stops = 0.0f, Steers = 0.0f, Tyre = 0.0f;	// how far its wheels have gone round, how hard it brakes (0 to 1), how far the front ones are turned (radians), radius of the tyre in cm
		bool bParked = false;					// it stood at the kerb until somebody ran into it
		bool bLeft = false;						// the player got out of it: it waits for him
		bool bActs = false;						// it plays in a film: nobody drives it, the film says where it is until something hits it
		bool bDark = false;						// it stands parked in a film, or drives there without lamps
		float Alarm = 0.0f;						// s its alarm still goes
		bool bBlocks = false;					// a wreck behind which others have waited too long
		bool bRed = false;						// the light at the end of its lane tells it to wait
		bool bLets = false;						// it brakes for somebody on foot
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
	float Strike(const UPrimitiveComponent* Theirs, const FVector& Where, const FVector& Out, const FVector& Before, FVector& After, float Heavy = 0.0f);
	/** How one of ours moves, cm/s. */
	FVector MovesOf(const UPrimitiveComponent* Theirs) const;

	/** Is this the crowd of parked cars of one kind? */
	bool Parks(const UPrimitiveComponent* What) const;
	/** Takes the parked car at this spot out of its crowd and gives it a body of its own, which `Strike` can throw. `Item` is the copy that was touched, if that is known. Nothing when there is none. */
	UPrimitiveComponent* Unpark(const UPrimitiveComponent* Theirs, int32 Item, const FVector& Where);

	/** A car that stands. `bDriven`: somebody sits in it, at a light or in a jam. `Who` is one of ours, else it is copy `Copy` of the parked ones of its kind. `Stands`: x ahead, on the ground below its middle. */
	struct FFound { int32 Kind = INDEX_NONE, Copy = INDEX_NONE; uint32 Who = 0; FTransform Stands; FVector Half = FVector::ZeroVector; double Far = 1.0e9; bool bDriven = false; };
	/** The nearest one that somebody on foot at this spot can get into, with its side no further off than so many centimetres. Of two that are about as near he means the one he looks at. */
	bool Nearest(const FVector& At, double Far, FFound& Found, const FVector& Sees = FVector::ZeroVector) const;
	/** Takes it off the street, as the player drives away with it. */
	FLook Take(const FFound& Found);
	/** The player got out: the car stands there and waits. Without a kind it is his own. */
	void Leave(const FLook& Look, const FTransform& Stands);
	/** For a film: a car that goes where `Act` puts it. `Dents`: metres ahead, right and up, the way into the car as an angle (180 from the front), cm deep, how wide. Its number, 0 when there is no such kind. */
	struct FHurt { FVector At; float Way = 180.0f, Deep = 20.0f; int32 Wide = 1; };
	uint32 Cast(const FString& Name, int32 Model, const TArray<FHurt>& Hurts, bool bDriven = true, bool bLamps = true);
	/** Puts it on the ground at `At` (its height is a guess, the ground is looked for), nose along `Yaw`, leaning by `Roll` and `Pitch` degrees; false once it is hit. */
	bool Act(uint32 Who, const FVector& At, float Yaw, float Roll, float Pitch, float V, float Stops, float Steers, float Delta, FVector* Foot = nullptr);
	/** Lets go of it: from here on it flies and rolls by itself. */
	void Fling(uint32 Who, const FVector& Moves, const FVector& Spin);
	/** Where a spot of it is, in cm from its middle: ahead, right, up. */
	FVector Where(uint32 Who, const FVector& Spot) const;
	/** How far its wheels are over the street, cm: the lowest and the highest of the four. Below zero is in the street. */
	FVector2D Over(uint32 Who) const;
	/** The shape of a car with wheels that can roll and steer, not yet placed or registered. */
	UMeshComponent* Dress(AActor* Of, const FLook& Look, bool bRolls) const;
	/** Puts a driver behind the glass of a shape that can roll, or takes him out. `Pick`, 0 to 1: what he wears, and whether somebody sits beside him. */
	static void Seat(UMeshComponent* Shape, const FString& Name, bool bSits, float Pick = 0.0f);
	/** How the car number `Model` of the kind with this name looks. No such kind: his own. */
	FLook LookNamed(const FString& Name, int32 Model) const;
	/** 0: no bus, 1: a bus on a small street, 2: a bus on a big one. */
	int32 BusOn(const FCar& Car) const;
	/** The mesh of a kind, by whose name everything about it is found. */
	FString NameOf(const FLook& Look) const;
	/** Where the axles of a kind are, before the middle of its shape: front and rear, and the radius of the tyre, cm. */
	static bool AxlesOf(const FString& Name, FVector& FrontRearRadius);
	/** The player's own car stands somewhere while he drives another. */
	const FTransform* OwnCar() const { return bOwnLeft ? &OwnStands : nullptr; }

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
	/** Fewer new cars come while he drives against the clock: 1 is the usual number. */
	float Calm = 1.0f;
	/** For tests: do the cars that wait before this crossing have green? Only after somebody asked for it with `MayCross`. */
	bool Green(int32 Which) const { const TArray<int32>* Known = LightsAt.Find(Which); return Known && Known->ContainsByPredicate([this](int32 i) { return Shows(Paths[i]) == 2; }); }
	/** Is a car that is on the road, or was knocked off it, at this spot or nearer to it than `Room` centimetres? */
	bool Stands(const FVector& At, double Room, bool bDrives = false) const;	// `bDrives`: only one that moves
	/** The noses of the driving cars within `Room` centimetres, and where they look: that is where their headlights are. */
	void Noses(const FVector& Eye, double Room, TArray<TPair<FVector, FVector>>& Out) const;
	/** May somebody walk from A to B over the stripes of crossing `Which`, so many seconds long? Where a light stands it must be red for the cars, else they must have time to stop. */
	bool MayCross(int32 Which, const FVector& A, const FVector& B, float Time) const;
	/** The light a path leads to: 0 red, 1 amber, 2 green; INDEX_NONE without one. */
	int32 Light(int32 Path) const { return Shows(Paths[Path]); }
	/** For how many seconds it has been red there. */
	float RedFor(int32 Path) const { return Shows(Paths[Path]) ? 0.0f : (float(FMath::Frac(GetWorld()->GetTimeSeconds() / Round + Paths[Path].Shift)) - Paths[Path].Green) * Round - Amber; }
	/** How far its nose is from the line where it would wait for that light. */
	float ToLine(const FCar& Car) const { return Paths[Car.Route[0]].Wait - Car.S - Car.Long * 0.5f; }

	/** How many were hit so far, and how many of them by another of ours that flew into them. How often a horn was blown, how often one drove round something, how often one moved over for the fast player. */
	int32 Unparked = 0;	// parked cars that were hit
	int32 Struck = 0, Knocked = 0, Horns = 0, Rounds = 0, Alarms = 0, Yielded = 0;
	/** The longest time one picture took, ms. */
	float Slowest = 0.0f;
	/** Pictures in which it took more than 6 ms. One now and then is another program of the computer. */
	int32 Slow = 0;
	float SlowShare() const { return Pictures ? float(Slow) / Pictures : 0.0f; }

private:

	/** `Wait`: how far along it cars stand at a red light, or -1. `Shift` and `Green` say when it is green, as parts of a round. */
	struct FPath { int32 First, Num, FirstNext, Nexts, FirstClash, Clashes, Rank; float Speed, Wait, Shift, Green; };
	/** `Share`: how many there are of those that drive; 0 for a kind that only stands parked. */
	struct FKind { ABakuCrowd* Crowd; FVector Size, Middle; float Mass; int32 Share; };
	/** The city bus among the kinds. It keeps to the big streets. */
	int32 Bus = INDEX_NONE;
	/** The place of a parked car that was shoved away. */
	struct FSpace { ABakuCrowd* Crowd; int32 Copy; FTransform Stood; };

	/** The player comes up fast: who is in his line moves over as far as there is room, so that there is a way through. */
	void MakeWay(int32 Me, const FVector& At, const FVector& Moves, float Delta);
	/** Is there room `To` metres beside its lane on the next part of its way: no kerb, no parked car, no lamp, nobody else? */
	bool RoomBeside(int32 Me, float To) const;
	/** Would this turn take it right before the fast player? */
	bool CutsIn(const FCar& Car, int32 Turn) const;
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
	/** Keeps a car that was hit on its wheels. */
	void Hold(FCar& Car);
	void Loosen(FCar& Car, const FVector& Push, const FVector& Where);
	/** Those that were hit slide into the next ones, parked or not, and push them on. */
	void Climb(FCar& Car);
	/** The alarm of a parked car that was hit hard: its horn and its lamps, on and off. */
	void Wail(FCar& Car, float Delta);
	void Jostle();
	void Place(FCar& Car, bool bNear, float Delta);
	bool Add(bool bFirst);
	/** Its solid body, and its shape. `Stood`: where it stood parked. */
	void Build(FCar& Car, const FLook& Look, const FTransform* Stood);
	/** The paint of copy `Model` of the parked ones of a kind. */
	FLook LookOf(int32 Kind, int32 Model) const;
	/** Takes its body off the rails: from here on the physics moves it. */
	void Unbolt(FCar& Car);
	/** Who the player is now: his car, or he himself on foot. */
	const AActor* Player() const;
	/** The nearest spot of a car's sides, seen from above, to a point: how far off, cm. */
	static double ToSide(const FTransform& Stands, const FVector& Half, const FVector& At);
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
	mutable TMap<int32, TArray<int32>> LightsAt;	// for each crossing somebody asked about: the lanes that wait before it
	TArray<FCar> Cars;
	TArray<FSpace> Spaces;
	UPROPERTY() TObjectPtr<AActor> Road;
	/** The paint of wheels and lamps that can turn and shine, made by tools/unreal_city.py. */
	UPROPERTY() TObjectPtr<class UMaterialInterface> Moving;
	UPROPERTY() TObjectPtr<class UPhysicalMaterial> Iron;
	FTransform OwnStands;
	bool bOwnLeft = false;
	/** The dents of the own car while it stands somewhere: it is taken away when the player is far off. */
	TArray<FVector4f> OwnDents;
	uint32 Pictures = 0, LastWho = 0;
	float SinceHorn = 0.0f, Pushing = 0.0f;
	FRandomStream Dice;
};
