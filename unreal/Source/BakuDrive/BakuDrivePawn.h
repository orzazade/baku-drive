// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "WheeledVehiclePawn.h"
#include "BakuDrivePawn.generated.h"

class UCameraComponent;
class USpringArmComponent;
class UInputAction;
class UChaosWheeledVehicleMovementComponent;
struct FInputActionValue;

/**
 *  Vehicle Pawn class
 *  Handles common functionality for all vehicle types,
 *  including input handling and camera management.
 *  
 *  Specific vehicle configurations are handled in subclasses.
 */
UCLASS(abstract)
class ABakuDrivePawn : public AWheeledVehiclePawn
{
	GENERATED_BODY()

	/** Spring Arm for the front camera */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category ="Components", meta = (AllowPrivateAccess = "true"))
	USpringArmComponent* FrontSpringArm;

	/** Front Camera component */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category ="Components", meta = (AllowPrivateAccess = "true"))
	UCameraComponent* FrontCamera;

	/** Spring Arm for the back camera */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category ="Components", meta = (AllowPrivateAccess = "true"))
	USpringArmComponent* BackSpringArm;

	/** Back Camera component */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category ="Components", meta = (AllowPrivateAccess = "true"))
	UCameraComponent* BackCamera;

	/** Cast pointer to the Chaos Vehicle movement component */
	TObjectPtr<UChaosWheeledVehicleMovementComponent> ChaosVehicleMovement;

protected:

	/** Steering Action */
	UPROPERTY(EditAnywhere, Category="Input")
	UInputAction* SteeringAction;

	/** Throttle Action */
	UPROPERTY(EditAnywhere, Category="Input")
	UInputAction* ThrottleAction;

	/** Brake Action */
	UPROPERTY(EditAnywhere, Category="Input")
	UInputAction* BrakeAction;

	/** Handbrake Action */
	UPROPERTY(EditAnywhere, Category="Input")
	UInputAction* HandbrakeAction;

	/** Look Around Action */
	UPROPERTY(EditAnywhere, Category="Input")
	UInputAction* LookAroundAction;

	/** Toggle Camera Action */
	UPROPERTY(EditAnywhere, Category="Input")
	UInputAction* ToggleCameraAction;

	/** Reset Vehicle Action */
	UPROPERTY(EditAnywhere, Category="Input")
	UInputAction* ResetVehicleAction;

	UPROPERTY()
	TObjectPtr<class UBakuCrash> Crash;
	UPROPERTY()
	TObjectPtr<class UBakuHelp> Help;
	UPROPERTY()
	TObjectPtr<class UBakuDriving> Driving;
	UPROPERTY()
	TObjectPtr<class UBakuTyres> Tyres;
	UPROPERTY()
	TObjectPtr<class UBakuBreak> Breaks;
	UPROPERTY()
	TObjectPtr<class UBakuBits> Bits;
	// Not a UPROPERTY on purpose: the packed city knows the fields of this class by their order, and this one came after the last pack. The actor itself keeps its components alive.
	class UBakuDiary* Diary = nullptr;
	UPROPERTY()
	TObjectPtr<class UBakuChase> Chase;

	/** The map in the corner and the name of the street */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Components", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<class UBakuMap> Map;

	/** Keeps track of which camera is active */
	bool bFrontCameraActive = false;

	/** Keeps track of whether the car is flipped. If this is true for two flip checks, resets the vehicle automatically */
	bool bPreviousFlipCheck = false;

	/** Where and when R was used last, and how often in a row */
	FVector LastPlace = FVector::ZeroVector;
	double LastReset = -100.0;
	int32 Tries = 0;

	// Where the car drove well in the last seconds: R puts it back there.
	struct FMark { double When; FVector At; FRotator Looks; float Pace; };
	TArray<FMark> Trail;
	FVector WasAt = FVector::ZeroVector;
	double LastRewind = -100.0, LastBack = 0.0;
	bool Rewind();

	/** Time between automatic flip checks */
	UPROPERTY(EditAnywhere, Category="Flip Check", meta = (Units = "s"))
	float FlipCheckTime = 3.0f;

	/** Minimum dot product value for the vehicle's up direction that we still consider upright */
	UPROPERTY(EditAnywhere, Category="Flip Check")
	float FlipCheckMinDot = -0.2f;

	/** Flip check timer */
	FTimerHandle FlipCheckTimer;

	/** The last spots where the car stood on dry land, newest last. After a drive into the sea it comes back to the oldest. */
	TArray<FTransform> DrySpots;
	FTimerHandle SeaCheckTimer;
	float SeaLevel = -1000000.0f;

public:
	ABakuDrivePawn(const FObjectInitializer& Made = FObjectInitializer::Get());

	// Begin Pawn interface

	/** After the settings of the Blueprint are in, before the physics of the car is made. */
	virtual void PreRegisterAllComponents() override;

	virtual void SetupPlayerInputComponent(UInputComponent* InputComponent) override;

	// End Pawn interface

	// Begin Actor interface

	/** Initialization */
	virtual void BeginPlay() override;

	/** Cleanup */
	virtual void EndPlay(EEndPlayReason::Type EndPlayReason) override;

	/** Update */
	virtual void Tick(float Delta) override;

	// End Actor interface

protected:

	/** The camera: the mouse, the right stick, the wheel of the mouse */
	bool MouseCounts(float Value) const;
	void MouseAside(float Value);
	void MouseUp(float Value);
	void StickAside(float Value);
	void StickUp(float Value);
	void Nearer();
	void Farther();

	/** Handles steering input */
	void Steering(const FInputActionValue& Value);

	/** Handles throttle input */
	void Throttle(const FInputActionValue& Value);

	/** Handles brake input */
	void Brake(const FInputActionValue& Value);

	/** Handles brake start/stop inputs */
	void StartBrake(const FInputActionValue& Value);
	void StopBrake(const FInputActionValue& Value);

	/** Handles handbrake start/stop inputs */
	void StartHandbrake(const FInputActionValue& Value);
	void StopHandbrake(const FInputActionValue& Value);

	/** Handles look around input */
	void LookAround(const FInputActionValue& Value);

	/** Handles toggle camera input */
	void ToggleCamera(const FInputActionValue& Value);

	/** Handles reset vehicle input */
	void ResetVehicle(const FInputActionValue& Value);

public:

	/** Handle steering input by input actions or mobile interface */
	UFUNCTION(BlueprintCallable, Category="Input")
	void DoSteering(float SteeringValue);

	/** Handle throttle input by input actions or mobile interface */
	UFUNCTION(BlueprintCallable, Category="Input")
	void DoThrottle(float ThrottleValue);

	/** Handle brake input by input actions or mobile interface */
	UFUNCTION(BlueprintCallable, Category="Input")
	void DoBrake(float BrakeValue);

	/** Handle brake start input by input actions or mobile interface */
	UFUNCTION(BlueprintCallable, Category="Input")
	void DoBrakeStart();

	/** Handle brake stop input by input actions or mobile interface */
	UFUNCTION(BlueprintCallable, Category="Input")
	void DoBrakeStop();

	/** Handle handbrake start input by input actions or mobile interface */
	UFUNCTION(BlueprintCallable, Category="Input")
	void DoHandbrakeStart();

	/** Handle handbrake stop input by input actions or mobile interface */
	UFUNCTION(BlueprintCallable, Category="Input")
	void DoHandbrakeStop();

	/** Handle look input by input actions or mobile interface */
	UFUNCTION(BlueprintCallable, Category="Input")
	void DoLookAround(float YawDelta);

	/** Handle toggle camera input by input actions or mobile interface */
	UFUNCTION(BlueprintCallable, Category="Input")
	void DoToggleCamera();

	/** Handle reset vehicle input by input actions or mobile interface */
	UFUNCTION(BlueprintCallable, Category="Input")
	void DoResetVehicle();

	/** Key R: back on the road, and the dents are gone. */
	void Renew();

	/** V: like another of Epic's cars. */
	void OtherDriving();

private:

	class UBakuTraffic* Traffic = nullptr;	// one of the parts of this car, which holds it
	class UBakuBody* Body = nullptr;		// the same
	class UBakuPeople* People = nullptr;	// the same
	class UBakuStory* Story = nullptr;		// the same; none in tests and films
	class UBakuRuns* Runs = nullptr;		// the same: his father's ways
	TWeakObjectPtr<class ABakuWalker> Walker;	// the player, while he is out of the car
	TWeakObjectPtr<class ABakuBike> Bike;	// the player's motorcycle, wherever it stands
	TSharedPtr<struct FStreamableHandle> WalkerComes;	// what he needs, fetched at the start and kept
	void Door();
	friend class UBakuMetroTester;
	friend class UBakuMetroWays;
	friend class UBakuMetroSigns;
	class ABakuWalker* PutOut(class APlayerController* Hand, const FVector& Place, float Yaw, float Sees);

protected:

	/** Called when the brake lights are turned on or off */
	UFUNCTION(BlueprintImplementableEvent, Category="Vehicle")
	void BrakeLights(bool bBraking);

	void LookBack();
	void LookAhead();

	/** Checks if the car is flipped upside down and automatically resets it */
	UFUNCTION()
	void FlippedCheck();

	/** Called twice a second: brings the car back when it is in the sea or fell off the world. */
	void SeaCheck();

public:
	class UBakuCrash* GetCrash() const { return Crash; }
	class UBakuHelp* GetHelp() const { return Help; }
	class UBakuDriving* GetDriving() const { return Driving; }
	class UBakuTyres* GetTyres() const { return Tyres; }
	class UBakuBreak* GetBreaks() const { return Breaks; }
	class UBakuBits* GetBits() const { return Bits; }
	class UBakuChase* GetChase() const { return Chase; }
	class UBakuMap* GetMap() const { return Map; }
	/** The other cars. None before the game has begun. */
	class UBakuTraffic* GetTraffic() const { return Traffic; }
	/** Who walks on the pavements. */
	class UBakuPeople* GetPeople() const { return People; }
	/** The missions. None in tests and films. */
	class UBakuStory* GetStory() const { return Story; }
	class UBakuRuns* GetRuns() const { return Runs; }
	/** Stands there at once, whole and still. Only the car he drives. */
	bool PutBack(const FTransform& Place);
	/** What car it is just now. */
	class UBakuBody* GetBody() const { return Body; }
	/** The player: this car, or he himself while he is on foot. */
	const AActor* Here() const;
	bool IsDriven() const { return !Walker.IsValid() && !Rides(); }
	class ABakuBike* GetBike() const { return Bike.Get(); }
	/** He sits on the motorcycle, or lies beside it. */
	bool Rides() const;
	/** How the player moves just now, cm/s: in the car or on the motorcycle. */
	FVector PlayerMoves() const;
	/** Where the thing stands he moves in: x ahead. */
	FTransform PlayerStands() const;
	/** How far off it is from somebody on foot, cm from its side. */
	double ToBike(const FVector& At) const;
	/** From his feet onto the motorcycle. */
	void OntoTheBike();
	/** Off it: he stands at `Place` and looks along `Yaw`. */
	void OffTheBike(const FVector& Place, float Yaw);
	class ABakuWalker* OnFoot() const { return Walker.Get(); }
	float SeaAt() const { return SeaLevel; }
	/** A floor below and something overhead: a passage under the street may lie lower than the sea. */
	bool IsIndoors(const FVector& At) const;
	/** The player gets out and stands beside the car. Not while it rolls, and not where there is no room: false then. */
	bool GetOut();
	/** Is there room for somebody to stand at `Try` beside a car: ground that is no car's roof, nothing in the way, no wall between. `Also` is looked through. */
	bool RoomBeside(const FTransform& Stands, const FVector& Try, FVector& Place, const AActor* Also = nullptr) const;
	/** He gets in again: into this car as it stands, or into another one of the street, which this one then becomes. */
	void Enter(const void* Found);
	/** Returns the front spring arm subobject */
	FORCEINLINE USpringArmComponent* GetFrontSpringArm() const { return FrontSpringArm; }
	/** Returns the front camera subobject */
	FORCEINLINE UCameraComponent* GetFollowCamera() const { return FrontCamera; }
	/** Returns the back spring arm subobject */
	FORCEINLINE USpringArmComponent* GetBackSpringArm() const { return BackSpringArm; }
	/** Returns the back camera subobject */
	FORCEINLINE UCameraComponent* GetBackCamera() const { return BackCamera; }
	/** Returns the cast Chaos Vehicle Movement subobject */
	FORCEINLINE const TObjectPtr<UChaosWheeledVehicleMovementComponent>& GetChaosVehicleMovement() const { return ChaosVehicleMovement; }
};
