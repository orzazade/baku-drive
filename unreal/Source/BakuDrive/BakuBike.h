#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "ProjectRide/physics.hpp"
#include "BakuBike.generated.h"

class ABakuDrivePawn;
class ABakuWalker;
class UBakuBikeBody;
class UBoxComponent;
class UCameraComponent;
class UStaticMeshComponent;

/**
 *  The motorcycle. How it rides is Project Ride (folder ProjectRide, MIT): that works out speed, lean, springs and gears 240 times a second and knows nothing of a city. What stands here joins
 *  it to Baku: the ground under both wheels, the street that helps it along, walls and cars, getting on and off, falling. All numbers of the feel are in ProjectRide/BikeNumbers.h, which
 *  tools/bike-numbers.mjs writes. To try others without building: -BakuBikeTune="leanSpring=16,maxLean=42".
 *  W gas, S brake and push back, A D lean, Space lifts the nose, Tab the other view, F off, R back to the road.
 */
UCLASS()
class ABakuBike : public APawn
{
	GENERATED_BODY()

public:

	ABakuBike();
	virtual void BeginPlay() override;
	virtual void Tick(float Delta) override;
	virtual void SetupPlayerInputComponent(class UInputComponent* Keys) override;
	virtual FVector GetVelocity() const override { return Moves; }

	/** The car that holds all the parts of the game. */
	TWeakObjectPtr<ABakuDrivePawn> Car;

	enum EDoes { Parked, Ridden, Lies };
	EDoes Does() const { return State; }
	bool IsRidden() const { return State == Ridden; }
	/** Somebody sits on it, or has just fallen off and is not on his feet again. */
	bool HasPlayer() const { return State == Ridden || (State == Lies && bThrown); }
	/** A car runs into it while nobody sits on it: it falls over, or slides on if it lies. `Speed`: what it is given, cm/s. False: that was the same bang still. */
	bool Knock(const FVector& Speed);
	bool IsParked() const { return State == Parked; }

	/** He sits down on it. The controller comes with him. */
	void Mount();
	/** F: off again. Not while it rolls. */
	void Door();
	/** R: on the nearest road, whole. */
	void Renew();
	/** Puts it on the ground at `At`, nose along `Yaw`. */
	void StandAt(const FVector& At, float Yaw);
	/** Where it stands: x ahead, on the ground between the wheels. */
	FTransform Stands() const { return FTransform(FRotator(0.0, FMath::RadiansToDegrees(Yaw), 0.0), At); }

	/** For robots: gas, brake and lean from here on, until the next word; -1 to 1 for the lean. */
	void Told(float GasTo, float BrakeTo, float LeanTo, bool bPulls = false) { bTold = true; ToldGas = GasTo; ToldBrake = BrakeTo; ToldLean = LeanTo; bToldPull = bPulls; }
	/** For tests: it rolls already, in the gear that fits. */
	void Launch(double Speed);
	void Eyes(bool bOn) { bEyes = bOn; bJump = true; }
	FVector EyeAt() const;
	/** For tests: it falls now, by itself; and nobody finds room to get up. */
	void Topple() { Fall(1); }
	bool bNoRoom = false;
	FVector Lying() const;
	void SpoilYaw(double Degrees) { Yaw += FMath::DegreesToRadians(Degrees); }
	bool OnStreet() const { return On != INDEX_NONE; }
	/** cm to the right of the middle of its street. */
	double StreetAside() const { return Aside_; }
	const UBoxComponent* GetHull() const { return Hull; }
	const UBakuBikeBody* GetBody() const { return Body; }
	/** For tests. */
	const Bike& Physics() const { return Now; }
	double YawNow() const { return FMath::RadiansToDegrees(Yaw); }
	double HelpNow() const { return Along; }
	float GasNow() const { return float(Gas); }
	/** How deep the lower edge of each wheel is in the ground, cm; minus: over it. */
	double DeepFront = 0.0, DeepRear = 0.0;
	/** What it touched last, how hard (m/s), and how often. */
	FString Touched;
	float Blow = 0.0f;
	int32 Bumps = 0;
	/** The longest step of its own work, ms. */
	float Slowest = 0.0f;
	double Worked = 0.0, Spent[4] = {};
	int64 Ticks = 0;

private:

	void Street(float Delta);
	void Feel(float Delta);
	void Step();
	void Place();
	void Walls(const FVector& From, float Delta);
	void Fall(int32 How);
	/** Out of a fall: it stands there, and he beside it, or on it where there is no room. */
	void Rescue(const FTransform& Where);
	UFUNCTION() void OnHit(UPrimitiveComponent* Mine, AActor* Other, UPrimitiveComponent* Theirs, FVector Push, const FHitResult& Hit);
	void Fallen(float Delta);
	void See(float Delta);
	void Heights();
	double Under(double Ahead) const;
	void Nearest(const FVector& From);
	void SeaCheck();
	void MouseAside(float Value);
	void MouseUp(float Value);
	void OtherView() { bEyes = !bEyes; }

	static constexpr double Tick240 = 1.0 / 240.0;
	static constexpr float GetsUp = 1.8f;	// s he lies on the road. Three were too long to want to go again

	/** The box by which others feel it, and which tumbles when it falls. Everything that is seen hangs on it. */
	UPROPERTY() TObjectPtr<UBoxComponent> Hull;
	UPROPERTY() TObjectPtr<UCameraComponent> Eye;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Shapes;
	/** The six rounded pieces of the model, for tumbling: the box is wider at the wheels and thinner at the bars than it is. */
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Rough;
	UPROPERTY() TObjectPtr<UBakuBikeBody> Body;
	class UPrimitiveComponent* Tumbles() const;

	EDoes State = Parked;
	Config Cfg;
	Bike Now, Before;
	double Left = 0.0;						// s not yet worked out
	/** The spot on the ground between the wheels, cm, and where the nose points, radians. The physics knows neither: it has only the angle to the street. */
	FVector At = FVector::ZeroVector, Was = FVector::ZeroVector, Moves = FVector::ZeroVector;
	double Yaw = 0.0, YawWas = 0.0;
	double Pushed = 0.0;					// m/s backwards, by the feet

	// The street it is on.
	int32 On = INDEX_NONE;
	double Aside_ = 0.0, StreetYaw = 0.0, Bend = 0.0, Along = 0.0, HelpWanted = 0.0, Held = 0.0, AtLimit = 0.0;
	bool bTurns = false;

	/** The ground along its way, cm, a sample every `Grain` cm, the first one `Rear` cm behind its middle. */
	static constexpr double Grain = 8.0;
	TArray<double, TInlineAllocator<96>> Floor;
	double Rear = 0.0;
	FVector FloorAt = FVector::ZeroVector, FloorWay = FVector::ForwardVector;

	// The hands.
	double Gas = 0.0, Brake = 0.0, Lean = 0.0;
	bool bPull = false;
	bool bTold = false, bToldPull = false;
	float ToldGas = 0.0f, ToldBrake = 0.0f, ToldLean = 0.0f;

	double WallTurn = 0.0;					// radians a second, how fast a wall turns it
	double Settles = 0.0;					// s it stands and nothing moves any more
	double Rolled = 0.0, Slipped = 0.0;
	float Down = 0.0f;						// s since it fell
	int32 FellBy = 0, NoPlace = 0;			// how often he found no room to get up
	bool bThrown = false;					// somebody sat on it when it fell, and he is not on his feet yet
	float Scraped = 0.0f, Asked = 0.0f;
	TArray<FTransform> Dry;
	float DryClock = 0.0f;
	FVector LastPlace = FVector::ZeroVector;
	double LastReset = -100.0, LastKnock = -100.0;
	int32 Tries = 0;

	// The view.
	bool bEyes = false, bJump = true;
	double Follow = 0.0, Head = 0.0, Dip = 0.0, Buzz = 0.0, Clock = 0.0, Hill = 0.0, Around = 0.0, Above = 0.0, Still = 0.0, Reach = 0.0;
};
