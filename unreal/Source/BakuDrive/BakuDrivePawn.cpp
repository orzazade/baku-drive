// Copyright Epic Games, Inc. All Rights Reserved.

#include "BakuDrivePawn.h"
#include "BakuPhotographer.h"
#include "EngineUtils.h"
#include "BakuRobotDriver.h"
#include "BakuRamTester.h"
#include "BakuHandlingTester.h"
#include "BakuCrash.h"
#include "BakuHelp.h"
#include "BakuCarSound.h"
#include "BakuBits.h"
#include "BakuBreak.h"
#include "BakuBreakTester.h"
#include "BakuDiary.h"
#include "BakuDriving.h"
#include "BakuTraffic.h"
#include "BakuTrafficSound.h"
#include "BakuTrafficTester.h"
#include "BakuTyres.h"
#include "BakuChase.h"
#include "BakuMap.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "BakuDriveWheelFront.h"
#include "BakuDriveWheelRear.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "Camera/CameraComponent.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "InputActionValue.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "BakuDrive.h"
#include "TimerManager.h"

#define LOCTEXT_NAMESPACE "VehiclePawn"

ABakuDrivePawn::ABakuDrivePawn()
{
	// A lamp or wall at the start must not leave the player without a car.
	SpawnCollisionHandlingMethod = ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn;

	// construct the front camera boom
	FrontSpringArm = CreateDefaultSubobject<USpringArmComponent>(TEXT("Front Spring Arm"));
	FrontSpringArm->SetupAttachment(GetMesh());
	FrontSpringArm->TargetArmLength = 0.0f;
	FrontSpringArm->bDoCollisionTest = false;
	FrontSpringArm->bEnableCameraRotationLag = true;
	FrontSpringArm->CameraRotationLagSpeed = 15.0f;
	FrontSpringArm->SetRelativeLocation(FVector(30.0f, 0.0f, 120.0f));

	FrontCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("Front Camera"));
	FrontCamera->SetupAttachment(FrontSpringArm);
	FrontCamera->bAutoActivate = false;

	// construct the back camera boom
	BackSpringArm = CreateDefaultSubobject<USpringArmComponent>(TEXT("Back Spring Arm"));
	BackSpringArm->SetupAttachment(GetMesh());
	BackSpringArm->TargetArmLength = 650.0f;
	BackSpringArm->SocketOffset.Z = 150.0f;
	// BakuChase moves the camera, this arm only carries it.
	BackSpringArm->bDoCollisionTest = false;
	BackSpringArm->bInheritPitch = false;
	BackSpringArm->bInheritRoll = false;
	BackSpringArm->bEnableCameraRotationLag = true;
	BackSpringArm->CameraRotationLagSpeed = 2.0f;
	BackSpringArm->CameraLagMaxDistance = 50.0f;

	BackCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("Back Camera"));
	BackCamera->SetupAttachment(BackSpringArm);

	// Configure the car mesh
	GetMesh()->SetSimulatePhysics(true);
	GetMesh()->SetCollisionProfileName(FName("Vehicle"));

	// get the Chaos Wheeled movement component
	ChaosVehicleMovement = CastChecked<UChaosWheeledVehicleMovementComponent>(GetVehicleMovement());

	Crash = CreateDefaultSubobject<UBakuCrash>(TEXT("Crash"));
	Help = CreateDefaultSubobject<UBakuHelp>(TEXT("Help"));
	Driving = CreateDefaultSubobject<UBakuDriving>(TEXT("Driving"));
	Chase = CreateDefaultSubobject<UBakuChase>(TEXT("Chase"));
	Tyres = CreateDefaultSubobject<UBakuTyres>(TEXT("Tyres"));
	Breaks = CreateDefaultSubobject<UBakuBreak>(TEXT("Breaks"));
	Bits = CreateDefaultSubobject<UBakuBits>(TEXT("Bits"));
	Diary = CreateDefaultSubobject<UBakuDiary>(TEXT("Diary"));
	Map = CreateDefaultSubobject<UBakuMap>(TEXT("Map"));
	// On its side is as helpless as on its roof.
	FlipCheckMinDot = 0.3f;

}

void ABakuDrivePawn::PreRegisterAllComponents()
{
	Super::PreRegisterAllComponents();
	if (UBakuDriving::Wanted()) { UBakuDriving::Prepare(ChaosVehicleMovement); }
}

void ABakuDrivePawn::SetupPlayerInputComponent(class UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);

	if (UEnhancedInputComponent* EnhancedInputComponent = Cast<UEnhancedInputComponent>(PlayerInputComponent))
	{
		// steering 
		EnhancedInputComponent->BindAction(SteeringAction, ETriggerEvent::Triggered, this, &ABakuDrivePawn::Steering);
		EnhancedInputComponent->BindAction(SteeringAction, ETriggerEvent::Completed, this, &ABakuDrivePawn::Steering);

		// throttle 
		EnhancedInputComponent->BindAction(ThrottleAction, ETriggerEvent::Triggered, this, &ABakuDrivePawn::Throttle);
		EnhancedInputComponent->BindAction(ThrottleAction, ETriggerEvent::Completed, this, &ABakuDrivePawn::Throttle);

		// break 
		EnhancedInputComponent->BindAction(BrakeAction, ETriggerEvent::Triggered, this, &ABakuDrivePawn::Brake);
		EnhancedInputComponent->BindAction(BrakeAction, ETriggerEvent::Started, this, &ABakuDrivePawn::StartBrake);
		EnhancedInputComponent->BindAction(BrakeAction, ETriggerEvent::Completed, this, &ABakuDrivePawn::StopBrake);

		// handbrake 
		EnhancedInputComponent->BindAction(HandbrakeAction, ETriggerEvent::Started, this, &ABakuDrivePawn::StartHandbrake);
		EnhancedInputComponent->BindAction(HandbrakeAction, ETriggerEvent::Completed, this, &ABakuDrivePawn::StopHandbrake);

		// look around 
		// The mouse and the right stick, both ways. The example's own action knows only left and right.
		PlayerInputComponent->BindAxisKey(EKeys::MouseX, this, &ABakuDrivePawn::MouseAside);
		PlayerInputComponent->BindAxisKey(EKeys::MouseY, this, &ABakuDrivePawn::MouseUp);
		PlayerInputComponent->BindAxisKey(EKeys::Gamepad_RightX, this, &ABakuDrivePawn::StickAside);
		PlayerInputComponent->BindAxisKey(EKeys::Gamepad_RightY, this, &ABakuDrivePawn::StickUp);
		PlayerInputComponent->BindKey(EKeys::MouseScrollUp, IE_Pressed, this, &ABakuDrivePawn::Nearer);
		PlayerInputComponent->BindKey(EKeys::MouseScrollDown, IE_Pressed, this, &ABakuDrivePawn::Farther);

		// toggle camera 
		EnhancedInputComponent->BindAction(ToggleCameraAction, ETriggerEvent::Triggered, this, &ABakuDrivePawn::ToggleCamera);

		PlayerInputComponent->BindKey(EKeys::R, IE_Pressed, this, &ABakuDrivePawn::DoResetVehicle);
		PlayerInputComponent->BindKey(EKeys::C, IE_Pressed, this, &ABakuDrivePawn::LookBack);
		PlayerInputComponent->BindKey(EKeys::C, IE_Released, this, &ABakuDrivePawn::LookAhead);

		// reset the vehicle 
		EnhancedInputComponent->BindAction(ResetVehicleAction, ETriggerEvent::Triggered, this, &ABakuDrivePawn::ResetVehicle);
	}
	else
	{
		UE_LOG(LogBakuDrive, Error, TEXT("'%s' Failed to find an Enhanced Input component! This template is built to use the Enhanced Input system. If you intend to use the legacy system, then you will need to update this C++ file."), *GetNameSafe(this));
	}
}

void ABakuDrivePawn::BeginPlay()
{
	Super::BeginPlay();

	// Made here and not in the constructor: a part of its own in the car would need the whole city packed again.
	NewObject<UBakuCarSound>(this, TEXT("CarSound"))->RegisterComponent();

	// another place to start: -BakuStart="x y z x y", metres, y north, the last two are what it looks at
	FString From;
	TArray<FString> N;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuStart="), From) && From.ParseIntoArray(N, TEXT(" ")) == 5)
	{
		const auto At = [&N](int32 i) { return FCString::Atod(*N[i]) * 100.0; };
		const FVector Here(At(0), -At(1), At(2));
		SetActorTransform(FTransform(FRotator(0.0, FMath::RadiansToDegrees(FMath::Atan2(-At(4) - Here.Y, At(3) - Here.X)), 0.0), Here + FVector(0.0, 0.0, 60.0)), false, nullptr, ETeleportType::TeleportPhysics);
	}

	// The other cars come round the place where it starts.
	Traffic = NewObject<UBakuTraffic>(this, TEXT("Traffic"));
	Traffic->RegisterComponent();
	NewObject<UBakuTrafficSound>(this, TEXT("TrafficSound"))->RegisterComponent();
	if (FParse::Param(FCommandLine::Get(), TEXT("BakuTrafficTest"))) { NewObject<UBakuTrafficTester>(this, TEXT("TrafficTester"))->RegisterComponent(); }

	// for tests: a robot takes the wheel
	if (FParse::Param(FCommandLine::Get(), TEXT("BakuRobot")))
	{
		NewObject<UBakuRobotDriver>(this, TEXT("Robot"))->RegisterComponent();
	}

	// for tests: how it answers to the keys
	if (FParse::Param(FCommandLine::Get(), TEXT("BakuHandling")))
	{
		NewObject<UBakuHandlingTester>(this, TEXT("HandlingTester"))->RegisterComponent();
	}

	// for tests: into trees and lamps on purpose
	if (FParse::Param(FCommandLine::Get(), TEXT("BakuBreakTest")))
	{
		NewObject<UBakuBreakTester>(this, TEXT("BreakTester"))->RegisterComponent();
	}

	// for tests: into the walls on purpose
	if (FCString::Stristr(FCommandLine::Get(), TEXT("-BakuRam=")))
	{
		NewObject<UBakuRamTester>(this, TEXT("RamTester"))->RegisterComponent();
	}

	// for looking at the city: pictures from fixed spots
	if (FCString::Stristr(FCommandLine::Get(), TEXT("-BakuViews=")))
	{
		NewObject<UBakuPhotographer>(this, TEXT("Photographer"))->RegisterComponent();
	}

	// set up the flipped check timer
	GetWorld()->GetTimerManager().SetTimer(FlipCheckTimer, this, &ABakuDrivePawn::FlippedCheck, FlipCheckTime, true);

	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
	{
		if (It->ActorHasTag(TEXT("Sea"))) { SeaLevel = It->GetActorLocation().Z; }
	}
	GetWorld()->GetTimerManager().SetTimer(SeaCheckTimer, this, &ABakuDrivePawn::SeaCheck, 0.5f, true);
}

void ABakuDrivePawn::EndPlay(EEndPlayReason::Type EndPlayReason)
{
	// clear the flipped check timer
	GetWorld()->GetTimerManager().ClearTimer(FlipCheckTimer);
	GetWorld()->GetTimerManager().ClearTimer(SeaCheckTimer);

	Super::EndPlay(EndPlayReason);
}

void ABakuDrivePawn::Tick(float Delta)
{
	Super::Tick(Delta);

	// add some angular damping if the vehicle is in midair
	bool bMovingOnGround = ChaosVehicleMovement->IsMovingOnGround();
	GetMesh()->SetAngularDamping(bMovingOnGround ? 0.0f : 3.0f);

}

void ABakuDrivePawn::Steering(const FInputActionValue& Value)
{
	// route the input
	DoSteering(Value.Get<float>());
}

void ABakuDrivePawn::Throttle(const FInputActionValue& Value)
{
	// route the input
	DoThrottle(Value.Get<float>());
}

void ABakuDrivePawn::Brake(const FInputActionValue& Value)
{
	// route the input
	DoBrake(Value.Get<float>());
}

void ABakuDrivePawn::StartBrake(const FInputActionValue& Value)
{
	// route the input
	DoBrakeStart();
}

void ABakuDrivePawn::StopBrake(const FInputActionValue& Value)
{
	// route the input
	DoBrakeStop();
}

void ABakuDrivePawn::StartHandbrake(const FInputActionValue& Value)
{
	// route the input
	DoHandbrakeStart();
}

void ABakuDrivePawn::StopHandbrake(const FInputActionValue& Value)
{
	// route the input
	DoHandbrakeStop();
}

void ABakuDrivePawn::LookAround(const FInputActionValue& Value)
{
	// route the input
	DoLookAround(Value.Get<float>());
}

void ABakuDrivePawn::ToggleCamera(const FInputActionValue& Value)
{
	// route the input
	DoToggleCamera();
}

void ABakuDrivePawn::ResetVehicle(const FInputActionValue& Value)
{
	// route the input
	DoResetVehicle();
}

void ABakuDrivePawn::DoSteering(float SteeringValue)
{
	// add the input
	Driving->Steer(SteeringValue);
}

void ABakuDrivePawn::DoThrottle(float ThrottleValue)
{
	// add the input
	Driving->Gas(ThrottleValue);
}

void ABakuDrivePawn::DoBrake(float BrakeValue)
{
	// add the input
	Driving->Brake(BrakeValue);
}

void ABakuDrivePawn::DoBrakeStart()
{
	// call the Blueprint hook for the brake lights
	BrakeLights(true);
}

void ABakuDrivePawn::DoBrakeStop()
{
	// call the Blueprint hook for the brake lights
	BrakeLights(false);

	Driving->NoBrake();
}

void ABakuDrivePawn::DoHandbrakeStart()
{
	// add the input
	Driving->Hand(true);

	// call the Blueprint hook for the break lights
	BrakeLights(true);
}

void ABakuDrivePawn::DoHandbrakeStop()
{
	// add the input
	Driving->Hand(false);

	// call the Blueprint hook for the break lights
	BrakeLights(false);
}

// Pushing the mouse away lifts the look, so the camera sinks; pulling it nearer lifts the camera over the car.
// The first jerk, when the window takes the mouse, is no wish: it threw the camera straight over the car.
bool ABakuDrivePawn::MouseCounts(float Value) const
{
	static const bool bRobot = FApp::IsUnattended();
	return !bRobot && Value != 0.0f && FMath::Abs(Value) < 12.0f && GetWorld()->GetTimeSeconds() > 1.5f;
}
void ABakuDrivePawn::MouseAside(float Value) { if (MouseCounts(Value)) { Chase->Look(Value * 2.4f); } }
void ABakuDrivePawn::MouseUp(float Value) { if (MouseCounts(Value)) { Chase->LookUp(Value * -1.4f); } }
void ABakuDrivePawn::StickAside(float Value) { if (FMath::Abs(Value) > 0.15f) { Chase->Look(Value * 150.0f * GetWorld()->GetDeltaSeconds()); } }
void ABakuDrivePawn::StickUp(float Value) { if (FMath::Abs(Value) > 0.15f) { Chase->LookUp(Value * -70.0f * GetWorld()->GetDeltaSeconds()); } }
void ABakuDrivePawn::Nearer() { Chase->Nearer(1.0f); }
void ABakuDrivePawn::Farther() { Chase->Nearer(-1.0f); }

void ABakuDrivePawn::DoLookAround(float YawDelta)
{
	// rotate the spring arm
	Chase->Look(YawDelta);
}

void ABakuDrivePawn::DoToggleCamera()
{
	// toggle the active camera flag
	bFrontCameraActive = !bFrontCameraActive;

	FrontCamera->SetActive(bFrontCameraActive);
	BackCamera->SetActive(!bFrontCameraActive);
}

void ABakuDrivePawn::DoResetVehicle()
{
	// reset to a location slightly above our current one
	FVector ResetLocation = GetActorLocation() + FVector(0.0f, 0.0f, 50.0f);

	// reset to our yaw. Ignore pitch and roll
	FRotator ResetRotation = GetActorRotation();
	ResetRotation.Pitch = 0.0f;
	ResetRotation.Roll = 0.0f;

	// back to the nearest street: lifting the car on the spot does not help when it hangs between a wall and a kerb
	// R again soon after, near the same place: that place was no help, so take the next one further away
	const double Now = GetWorld()->GetTimeSeconds();
	const bool bAgain = Now - LastReset < 20.0 && FVector::Dist(GetActorLocation(), LastPlace) < 2000.0;
	Tries = bAgain ? Tries + 1 : 0;
	LastReset = Now;
	FTransform Road;
	if (Help->RoadNear(bAgain ? LastPlace : GetActorLocation(), ResetRotation.Yaw, Road, Tries * 1000.0f))
	{
		if (!bAgain) { LastPlace = Road.GetLocation(); }
		ResetLocation = Road.GetLocation();
		ResetRotation = Road.Rotator();
	}

	// teleport the actor to the reset spot and reset physics
	if (Traffic) { Traffic->Clear(ResetLocation, 3500.0); }
	SetActorTransform(FTransform(ResetRotation, ResetLocation, FVector::OneVector), false, nullptr, ETeleportType::TeleportPhysics);

	GetMesh()->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
	GetMesh()->SetPhysicsLinearVelocity(FVector::ZeroVector);
	Chase->Jump();
}

void ABakuDrivePawn::LookBack() { Chase->LookBack(true); }
void ABakuDrivePawn::LookAhead() { Chase->LookBack(false); }

void ABakuDrivePawn::FlippedCheck()
{
	// check the difference in angle between the mesh's up vector and world up
	const float UpDot = FVector::DotProduct(FVector::UpVector, GetMesh()->GetUpVector());

	if (UpDot < FlipCheckMinDot)
	{
		// is this the second time we've checked that the vehicle is still flipped?
		if (bPreviousFlipCheck)
		{
			// reset the vehicle to upright
			DoResetVehicle();
		}
		
		// set the flipped check flag so the next check resets the car
		bPreviousFlipCheck = true;

	} else {

		// we're upright. reset the flipped check flag
		bPreviousFlipCheck = false;
	}
}

void ABakuDrivePawn::SeaCheck()
{
	const FVector At = GetActorLocation();
	if (At.Z < SeaLevel - 60.0f && !DrySpots.IsEmpty())
	{
		// the oldest dry spot is a few seconds back, so the car doesn't roll in again at once
		const FTransform Back = DrySpots[0];
		DrySpots.SetNum(1);
		if (Traffic) { Traffic->Clear(Back.GetLocation(), 3500.0); }
		SetActorTransform(Back, false, nullptr, ETeleportType::TeleportPhysics);
		GetMesh()->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
		GetMesh()->SetPhysicsLinearVelocity(FVector::ZeroVector);
		Chase->Jump();
		return;
	}
	int32 Touching = 0;
	for (int32 i = 0; i < ChaosVehicleMovement->GetNumWheels(); i++) { Touching += ChaosVehicleMovement->GetWheelState(i).bInContact ? 1 : 0; }
	if (Touching < 4 || At.Z < SeaLevel + 100.0f) { return; }
	DrySpots.Add(FTransform(FRotator(0.0f, GetActorRotation().Yaw, 0.0f), At + FVector(0.0f, 0.0f, 60.0f)));
	if (DrySpots.Num() > 8) { DrySpots.RemoveAt(0); }
}

#undef LOCTEXT_NAMESPACE