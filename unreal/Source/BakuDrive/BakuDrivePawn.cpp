// Copyright Epic Games, Inc. All Rights Reserved.

#include "BakuDrivePawn.h"
#include "BakuBike.h"
#include "BakuBikeTester.h"
#include "BakuArcade.h"
#include "BakuEpicDrive.h"
#include "BakuAir.h"
#include "BakuNight.h"
#include "BakuPhotographer.h"
#include "EngineUtils.h"
#include "BakuRobotDriver.h"
#include "BakuSeat.h"
#include "BakuRuns.h"
#include "BakuRunsTester.h"
#include "BakuStory.h"
#include "BakuStoryTester.h"
#include "BakuRamTester.h"
#include "BakuGhostTester.h"
#include "BakuHandlingTester.h"
#include "BakuCrash.h"
#include "BakuFilm.h"
#include "BakuHelp.h"
#include "BakuCarSound.h"
#include "BakuBits.h"
#include "BakuBreak.h"
#include "BakuAgainTester.h"
#include "BakuBreakTester.h"
#include "BakuDiary.h"
#include "BakuDriving.h"
#include "BakuTraffic.h"
#include "BakuTrafficSound.h"
#include "BakuTrafficTester.h"
#include "BakuVaultTester.h"
#include "BakuKeepTester.h"
#include "BakuParkTester.h"
#include "BakuTyres.h"
#include "BakuChase.h"
#include "BakuMap.h"
#include "BakuMetro.h"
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
#include "BakuShade.h"
#include "BakuTunnels.h"
#include "BakuBody.h"
#include "BakuPeople.h"
#include "BakuPeopleTester.h"
#include "BakuSounds.h"
#include "BakuWalker.h"
#include "BakuWalkTester.h"
#include "BakuDrive.h"
#include "TimerManager.h"

#define LOCTEXT_NAMESPACE "VehiclePawn"

ABakuDrivePawn::ABakuDrivePawn(const FObjectInitializer& Made) : Super(Made.SetDefaultSubobjectClass<UBakuWheels>(AWheeledVehiclePawn::VehicleMovementComponentName))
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
	CreateDefaultSubobject<UBakuTunnels>(TEXT("Tunnels"));
	CreateDefaultSubobject<UBakuShade>(TEXT("Shade"))->SetupAttachment(GetMesh());
	// On its side is as helpless as on its roof.
	FlipCheckMinDot = 0.3f;

}

void ABakuDrivePawn::PreRegisterAllComponents()
{
	Super::PreRegisterAllComponents();
	if (!BakuEpicDrive::Put(ChaosVehicleMovement, BakuEpicDrive::For(FString())) && UBakuDriving::Wanted()) { UBakuDriving::Prepare(ChaosVehicleMovement); }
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

		PlayerInputComponent->BindKey(EKeys::R, IE_Pressed, this, &ABakuDrivePawn::Renew);
		PlayerInputComponent->BindKey(EKeys::V, IE_Pressed, this, &ABakuDrivePawn::OtherDriving);
		PlayerInputComponent->BindKey(EKeys::F, IE_Pressed, this, &ABakuDrivePawn::Door);
		PlayerInputComponent->BindKey(EKeys::T, IE_Pressed, GetWorld()->GetSubsystem<UBakuNight>(), &UBakuNight::Next);
		PlayerInputComponent->BindKey(EKeys::Gamepad_DPad_Up, IE_Pressed, GetWorld()->GetSubsystem<UBakuNight>(), &UBakuNight::Next);
		PlayerInputComponent->BindKey(EKeys::Gamepad_FaceButton_Top, IE_Pressed, this, &ABakuDrivePawn::Door);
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
	WalkerComes = ABakuWalker::Fetch();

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
	NewObject<UBakuAir>(this, TEXT("Air"))->RegisterComponent();
	Body = NewObject<UBakuBody>(this, TEXT("Body"));
	Body->RegisterComponent();
	People = NewObject<UBakuPeople>(this, TEXT("People"));
	People->RegisterComponent();
	if (UBakuRuns::Wanted()) { Runs = NewObject<UBakuRuns>(this, TEXT("Runs")); Runs->RegisterComponent(); }
	if (FParse::Param(FCommandLine::Get(), TEXT("BakuRunsTest"))) { NewObject<UBakuRunsTester>(this, TEXT("RunsTester"))->RegisterComponent(); }
	if (UBakuStory::Wanted()) { Story = NewObject<UBakuStory>(this, TEXT("Story")); Story->RegisterComponent(); }
	if (FParse::Param(FCommandLine::Get(), TEXT("BakuStoryTest"))) { NewObject<UBakuStoryTester>(this, TEXT("StoryTester"))->RegisterComponent(); }
	// It keeps its brakes on when nobody sits in it.
	ChaosVehicleMovement->SetRequiresControllerForInputs(false);
	if (FParse::Param(FCommandLine::Get(), TEXT("BakuPeopleTest"))) { NewObject<UBakuPeopleTester>(this, TEXT("PeopleTester"))->RegisterComponent(); }
	if (FParse::Param(FCommandLine::Get(), TEXT("BakuVaultTest"))) { NewObject<UBakuVaultTester>(this, TEXT("VaultTester"))->RegisterComponent(); }
	if (FParse::Param(FCommandLine::Get(), TEXT("BakuWalkTest"))) { NewObject<UBakuWalkTester>(this, TEXT("WalkTester"))->RegisterComponent(); }
	if (FParse::Param(FCommandLine::Get(), TEXT("BakuKeepTest"))) { NewObject<UBakuKeepTester>(this, TEXT("KeepTester"))->RegisterComponent(); }
	if (FParse::Param(FCommandLine::Get(), TEXT("BakuParkTest"))) { NewObject<UBakuParkTester>(this, TEXT("ParkTester"))->RegisterComponent(); }
	if (FParse::Param(FCommandLine::Get(), TEXT("BakuTrafficTest"))) { NewObject<UBakuTrafficTester>(this, TEXT("TrafficTester"))->RegisterComponent(); }
	if (FParse::Param(FCommandLine::Get(), TEXT("BakuAgainTest"))) { NewObject<UBakuAgainTester>(this, TEXT("AgainTester"))->RegisterComponent(); }
	if (FString Ghost; FParse::Value(FCommandLine::Get(), TEXT("BakuGhost="), Ghost)) { NewObject<UBakuGhostTester>(this, TEXT("GhostTester"))->RegisterComponent(); }

	// for testers who are programs: they play by single moves
	if (UBakuSeat::Taken()) { NewObject<UBakuSeat>(this, TEXT("Seat"))->RegisterComponent(); }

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

	// one shot of a film
	if (FCString::Stristr(FCommandLine::Get(), TEXT("-BakuFilm=")))
	{
		NewObject<UBakuFilm>(this, TEXT("Film"))->RegisterComponent();
	}

	// set up the flipped check timer
	GetWorld()->GetTimerManager().SetTimer(FlipCheckTimer, this, &ABakuDrivePawn::FlippedCheck, FlipCheckTime, true);

	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
	{
		if (It->ActorHasTag(TEXT("Sea"))) { SeaLevel = It->GetActorLocation().Z; }
	}
	// The motorcycle stands beside the car. Robots that test the car, and films, have none.
	const bool bBikeTest = FParse::Param(FCommandLine::Get(), TEXT("BakuBikeTest"));
	if (!FApp::IsUnattended() || UBakuSeat::Taken() || bBikeTest || FParse::Param(FCommandLine::Get(), TEXT("BakuBike")))
	{
		FActorSpawnParameters How;
		How.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		const FTransform Mine(FRotator(0.0, GetActorRotation().Yaw, 0.0), GetActorLocation());
		FVector Spot;
		for (const FVector& Try : { FVector(-40, 460, 0), FVector(-40, 540, 0), FVector(-200, 460, 0), FVector(120, 460, 0), FVector(-40, 390, 0), FVector(-40, -460, 0), FVector(-40, -560, 0), FVector(-40, -390, 0) })
		{
			// Some metres to the side, so the way is free before and behind the car; the whole bike needs room there, not only a man.
			FCollisionQueryParams Rule(NAME_None, false, this);
			if (!RoomBeside(Mine, Try, Spot) || GetWorld()->OverlapBlockingTestByChannel(Spot + FVector(0, 0, 5), Mine.GetRotation(), ECC_Vehicle, FCollisionShape::MakeBox(FVector(110, 45, 45)), Rule)) { continue; }
			Bike = GetWorld()->SpawnActor<ABakuBike>(ABakuBike::StaticClass(), Spot - FVector(0.0, 0.0, 96.0), Mine.Rotator(), How);
			break;
		}
		if (Bike.IsValid()) { Bike->Car = this; UE_LOG(LogBakuDrive, Log, TEXT("Bike: stands at x %.0f y %.0f"), Spot.X / 100.0, -Spot.Y / 100.0); }
		else { UE_LOG(LogBakuDrive, Warning, TEXT("Bike: no room beside the car")); }
	}
	if (bBikeTest) { NewObject<UBakuBikeTester>(this, TEXT("BikeTester"))->RegisterComponent(); }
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

	// A mark four times a second while it drives: on its wheels, forward, no crash just now. (Unreal's own IsMovingOnGround is never true with Epic's driving.)
	bool bTouches = false;
	if (const UChaosWheeledVehicleMovementComponent* Drive = Cast<UChaosWheeledVehicleMovementComponent>(ChaosVehicleMovement.Get())) { for (int32 i = 0; i < Drive->GetNumWheels(); i++) { bTouches |= Drive->GetWheelState(i).bInContact; } }
	const double Now = GetWorld()->GetTimeSeconds();
	const FRotator Looks = GetMesh()->GetComponentRotation();
	const float Pace = FVector::DotProduct(GetVelocity(), GetActorForwardVector());
	// It was put somewhere else: no car goes 30 m and more between two pictures. A long slide after a crash keeps the marks.
	if (FVector::Dist(WasAt, GetActorLocation()) > 3000.0 + GetVelocity().Size() * Delta * 2.0) { Trail.Reset(); }
	WasAt = GetActorLocation();
	if (!Walker.IsValid() && Pace > 300.0f && FMath::Abs(Looks.Roll) < 25.0f && FMath::Abs(Looks.Pitch) < 25.0f && Crash->SinceBang() > 1.0f && (!Trail.Num() || Now - Trail.Last().When > 0.25)
		&& bTouches)
	{
		if (Trail.Num() >= 80) { Trail.RemoveAt(0, 20); }
		Trail.Add({ Now, GetActorLocation(), FRotator(Looks.Pitch, Looks.Yaw, 0.0), Pace });
	}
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
	Renew();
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
	static const bool bRobot = FApp::IsUnattended() && !UBakuSeat::Taken();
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

void ABakuDrivePawn::Renew()
{
	if (!(Runs && Runs->Again()) && !Rewind()) { DoResetVehicle(); }
	Body->Repair();
}

bool ABakuDrivePawn::PutBack(const FTransform& Place)
{
	if (!IsDriven()) { return false; }
	if (Traffic) { Traffic->Clear(Place.GetLocation(), 3500.0); }
	SetActorTransform(Place, false, nullptr, ETeleportType::TeleportPhysics);
	GetMesh()->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector); GetMesh()->SetPhysicsLinearVelocity(FVector::ZeroVector);
	Trail.Reset();
	Chase->Jump();
	return true;
}

// R means "again": the same street and the same direction, some three seconds before now or before the crash, a little slower. Pressed again soon it goes further back.
// The nearest street (DoResetVehicle) turned the car round or took another street, twice in forty seconds of driving (28 Dec 2026).
bool ABakuDrivePawn::Rewind()
{
	const double Now = GetWorld()->GetTimeSeconds();
	// The seconds count from the last moment it drove well: whoever has stood there for a while wants the same.
	double Until = FMath::Min(Crash->SinceBang() < 10.0f ? Now - Crash->SinceBang() : Now, Trail.Num() ? Trail.Last().When : Now) - 2.5;
	if (Now - LastRewind < 5.0) { Until = FMath::Min(Until, LastBack - 2.5); }
	int32 Which = Trail.Num() - 1;
	while (Which > 0 && Trail[Which].When > Until) { Which--; }
	if (Which < 0 || FVector::Dist(Trail[Which].At, GetActorLocation()) > 40000.0) { return false; }
	const FMark Back = Trail[Which];
	Trail.SetNum(Which + 1);
	LastRewind = Now; LastBack = Back.When;
	if (Traffic) { Traffic->Clear(Back.At, 3500.0); }
	SetActorTransform(FTransform(Back.Looks, Back.At + FVector(0.0, 0.0, 15.0)), false, nullptr, ETeleportType::TeleportPhysics);
	WasAt = GetActorLocation();
	GetMesh()->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
	GetMesh()->SetPhysicsLinearVelocity(Back.Looks.Vector() * FMath::Min(Back.Pace * 0.7f, 2200.0f));
	Chase->Jump();
	UE_LOG(LogBakuDrive, Log, TEXT("Again: %.1f s back to x %.0f y %.0f, looks %.0f, %.0f km/h"), Now - Back.When, Back.At.X / 100.0, -Back.At.Y / 100.0, Back.Looks.Yaw, FMath::Min(Back.Pace * 0.7f, 2200.0f) * 0.036f);
	return true;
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

const AActor* ABakuDrivePawn::Here() const { return Walker.IsValid() ? static_cast<const AActor*>(Walker.Get()) : Rides() ? static_cast<const AActor*>(Bike.Get()) : this; }
double ABakuDrivePawn::ToBike(const FVector& At) const
{
	if (!Bike.IsValid()) { return 1.0e9; }
	const FVector In = Bike->Stands().InverseTransformPositionNoScale(At);
	return FMath::Abs(In.Z) > 260.0 ? 1.0e9 : FVector2D(FMath::Max(FMath::Abs(In.X) - 100.0, 0.0), FMath::Max(FMath::Abs(In.Y) - 30.0, 0.0)).Size();
}
bool ABakuDrivePawn::Rides() const { return !Walker.IsValid() && Bike.IsValid() && Bike->HasPlayer(); }
FVector ABakuDrivePawn::PlayerMoves() const { return Rides() ? Bike->GetVelocity() : GetVelocity(); }
FTransform ABakuDrivePawn::PlayerStands() const { return Rides() ? Bike->Stands() : FTransform(GetActorQuat(), GetActorLocation()); }

void ABakuDrivePawn::OtherDriving() { BakuEpicDrive::Next(this); }

void ABakuDrivePawn::Door() { if (!GetOut() && GetVelocity().Size() > 250.0) { Help->Tell(TEXT("Stop first, then  F  get out")); } }

bool ABakuDrivePawn::RoomBeside(const FTransform& Stands, const FVector& Try, FVector& Place, const AActor* Also) const
{
	FCollisionQueryParams Rule(NAME_None, false, this);
	Rule.AddIgnoredActor(Also);
	const FVector Above = Stands.TransformPositionNoScale(Try) + FVector(0.0, 0.0, 170.0);
	FHitResult Ground;
	if (!GetWorld()->LineTraceSingleByChannel(Ground, Above, Above - FVector(0.0, 0.0, 420.0), ECC_Visibility, Rule) || Ground.bStartPenetrating || Ground.ImpactNormal.Z < 0.6) { return false; }
	// Not onto the roof of the next car.
	if (Traffic && (Traffic->Parks(Ground.GetComponent()) || Traffic->Owns(Ground.GetComponent()))) { return false; }
	const FVector At = Ground.ImpactPoint + FVector(0.0, 0.0, 96.0);
	if (GetWorld()->OverlapBlockingTestByChannel(At, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(28.0f, 86.0f), Rule)) { return false; }
	// And no wall between the seat and that place.
	if (GetWorld()->LineTraceTestByChannel(Stands.TransformPositionNoScale(FVector(0.0, 0.0, 130.0)), At + FVector(0.0, 0.0, 30.0), ECC_Visibility, Rule)) { return false; }
	Place = At;
	return true;
}

bool ABakuDrivePawn::GetOut()
{
	APlayerController* Hand = Cast<APlayerController>(GetController());
	if (!Hand || Walker.IsValid() || GetVelocity().Size() > 250.0) { return false; }
	// Out by the driver's door on the left. No room there: by the other one, or over the tail or the nose.
	const FTransform Stands = Body->Stands();
	FVector Place = FVector::ZeroVector;
	for (const FVector& Try : { FVector(10, -150, 0), FVector(-60, -160, 0), FVector(10, 150, 0), FVector(-300, 0, 0), FVector(310, 0, 0), FVector(-300, -120, 0), FVector(-300, 120, 0) })
	{
		if (RoomBeside(Stands, Try, Place)) { break; }
	}
	if (Place.IsZero()) { Help->Tell(TEXT("No room to open a door")); return false; }

	const float Sees = Hand->PlayerCameraManager ? Hand->PlayerCameraManager->GetCameraRotation().Yaw : GetActorRotation().Yaw;
	Driving->LetGo();
	Chase->LookBack(false);
	BrakeLights(false);
	const ABakuWalker* Who = PutOut(Hand, Place, GetActorRotation().Yaw - 90.0, Sees);
	if (!Who) { return false; }
	BakuSounds::Play(this, TEXT("door"), 0.55f);
	Help->Tell(Who->Keys());
	UE_LOG(LogBakuDrive, Log, TEXT("On foot: got out of %s at x %.0f y %.0f"), *Traffic->NameOf(Body->Worn()), Place.X / 100.0, -Place.Y / 100.0);
	return true;
}

/** The player on his own feet: he stands there, and the view glides from where it was to him. */
ABakuWalker* ABakuDrivePawn::PutOut(APlayerController* Hand, const FVector& Place, float Yaw, float Sees)
{
	AActor* From = Hand->GetPawn();
	FActorSpawnParameters How;
	How.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	ABakuWalker* Who = GetWorld()->SpawnActor<ABakuWalker>(ABakuWalker::Best(), Place, FRotator(0.0, Yaw, 0.0), How);
	if (!Who) { return nullptr; }
	Who->Car = this;
	Walker = Who;
	Hand->bAutoManageActiveCameraTarget = false;
	Hand->Possess(Who);
	Hand->SetControlRotation(FRotator(-8.0, Sees, 0.0));
	Hand->SetViewTarget(From);	// Epic's walker takes the view at once; it shall glide from where it was to him
	Hand->SetViewTargetWithBlend(Who, 0.55f, VTBlend_EaseInOut, 2.0f, true);
	return Who;
}

void ABakuDrivePawn::OffTheBike(const FVector& Place, float Yaw)
{
	APlayerController* Hand = Bike.IsValid() ? Cast<APlayerController>(Bike->GetController()) : nullptr;
	if (!Hand || Walker.IsValid()) { return; }
	const ABakuWalker* Who = PutOut(Hand, Place, Yaw, Hand->PlayerCameraManager ? Hand->PlayerCameraManager->GetCameraRotation().Yaw : Yaw);
	if (Who) { Help->Tell(Who->Keys()); }
	UE_LOG(LogBakuDrive, Log, TEXT("On foot: off the motorcycle at x %.0f y %.0f"), Place.X / 100.0, -Place.Y / 100.0);
}

void ABakuDrivePawn::OntoTheBike()
{
	ABakuWalker* Who = Walker.Get();
	APlayerController* Hand = Who ? Cast<APlayerController>(Who->GetController()) : Cast<APlayerController>(GetController());
	if (!Hand || !Bike.IsValid()) { return; }
	if (!Who) { Driving->LetGo(); }
	Walker.Reset();
	Hand->bAutoManageActiveCameraTarget = false;
	Bike->Mount();
	Hand->Possess(Bike.Get());
	Hand->SetViewTargetWithBlend(Bike.Get(), 0.5f, VTBlend_EaseInOut, 2.0f, true);
	if (Who) { Who->Destroy(); }
	Help->Tell(TEXT("W  gas      S  brake, push back      A  D  lean      Space  nose up      Tab  view      Mouse  look      R  back to the road      F  get off"));
	UE_LOG(LogBakuDrive, Log, TEXT("On the motorcycle at x %.0f y %.0f"), Bike->Stands().GetLocation().X / 100.0, -Bike->Stands().GetLocation().Y / 100.0);
}

void ABakuDrivePawn::Enter(const void* Which)
{
	const UBakuTraffic::FFound* Found = static_cast<const UBakuTraffic::FFound*>(Which);
	ABakuWalker* Who = Walker.Get();
	APlayerController* Hand = Who ? Cast<APlayerController>(Who->GetController()) : nullptr;
	if (!Hand) { return; }
	if (Found)
	{
		// The car he came with stays where it is, and this one becomes the other.
		const UBakuTraffic::FLook Was = Body->Worn();
		const FTransform Stood = Body->Stands();
		const UBakuTraffic::FLook Look = Traffic->Take(*Found);
		Body->Wear(Look);
		Body->StandAt(Found->Stands);
		Trail.Reset();			// those marks are the way of the other car: R would throw this one onto it
		Traffic->Leave(Was, Stood);
		// Who sat in it stands at his door now, and has something to say.
		for (const double Side : { -1.0, 1.0 })
		{
			FVector Door;
			if (!Found->bDriven || !People || !RoomBeside(Found->Stands, FVector(15.0, Side * (Found->Half.Y + 75.0), 0.0), Door, Walker.Get())) { continue; }
			// He steps back from the car if there is room behind him.
			const FVector Away = Found->Stands.GetUnitAxis(EAxis::Y) * Side;
			FVector Behind;
			const bool bRoom = RoomBeside(Found->Stands, FVector(15.0, Side * (Found->Half.Y + 150.0), 0.0), Behind, Walker.Get());
			People->PutOut(Door - FVector(0.0, 0.0, 96.0), Away, bRoom);
			break;
		}
	}
	Walker.Reset();
	Hand->bAutoManageActiveCameraTarget = false;
	Hand->Possess(this);
	Chase->Jump();
	Hand->SetViewTargetWithBlend(this, 0.5f, VTBlend_EaseInOut, 2.0f, true);	// from where it was: he is gone in a moment, and a view from nobody lies under the car
	Who->Destroy();
	BakuSounds::Play(this, TEXT("door"), 0.55f, 0.94f);
	Help->Tell(TEXT("F  get out"));
	UE_LOG(LogBakuDrive, Log, TEXT("On foot: got into %s at x %.0f y %.0f"), *Traffic->NameOf(Body->Worn()), GetActorLocation().X / 100.0, -GetActorLocation().Y / 100.0);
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
			// Nobody inside: it is only put on its wheels, it does not drive off.
			if (!IsDriven() || !Rewind()) { DoResetVehicle(); }
		}
		
		// set the flipped check flag so the next check resets the car
		bPreviousFlipCheck = true;

	} else {

		// we're upright. reset the flipped check flag
		bPreviousFlipCheck = false;
	}
}

bool ABakuDrivePawn::IsIndoors(const FVector& At) const
{
	if (UBakuMetro::Holds(this, At)) { return true; }
	FCollisionQueryParams Rule(NAME_None, false, this);
	if (Bike.IsValid()) { Rule.AddIgnoredActor(Bike.Get()); }
	if (Walker.IsValid()) { Rule.AddIgnoredActor(Walker.Get()); }
	return GetWorld()->LineTraceTestByChannel(At, At - FVector(0, 0, 350), ECC_WorldStatic, Rule) && GetWorld()->LineTraceTestByChannel(At, At + FVector(0, 0, 3000), ECC_WorldStatic, Rule);
}

void ABakuDrivePawn::SeaCheck()
{
	const FVector At = GetActorLocation();
	if (At.Z < SeaLevel - 60.0f && !DrySpots.IsEmpty() && !IsIndoors(At))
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