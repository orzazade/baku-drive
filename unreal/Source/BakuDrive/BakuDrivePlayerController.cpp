// Copyright Epic Games, Inc. All Rights Reserved.


#include "BakuDrivePlayerController.h"
#include "BakuBike.h"
#include "BakuRest.h"
#include "BakuDrivePawn.h"
#include "BakuDriveUI.h"
#include "EnhancedInputSubsystems.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "Blueprint/UserWidget.h"
#include "BakuDrive.h"
#include "Kismet/GameplayStatics.h"
#include "GameFramework/PlayerStart.h"
#include "Widgets/Input/SVirtualJoystick.h"

void ABakuDrivePlayerController::BeginPlay()
{
	Super::BeginPlay();
	BakuRest::Watch();
	
	// ensure we're attached to the vehicle pawn so that World Partition streaming works correctly
	bAttachToPawn = true;
}

void ABakuDrivePlayerController::SetupInputComponent()
{
	Super::SetupInputComponent();
	
	// only add IMCs for local player controllers
	if (IsLocalPlayerController())
	{
		// Add Input Mapping Contexts
		if (UEnhancedInputLocalPlayerSubsystem* Subsystem = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(GetLocalPlayer()))
		{
			for (UInputMappingContext* CurrentContext : DefaultMappingContexts)
			{
				Subsystem->AddMappingContext(CurrentContext, 0);
			}

			// only add these IMCs if we're not using mobile touch input
			if (!ShouldUseTouchControls())
			{
				for (UInputMappingContext* CurrentContext : MobileExcludedMappingContexts)
				{
					Subsystem->AddMappingContext(CurrentContext, 0);
				}
			}

			if (bUseSteeringWheelControls)
			{
				Subsystem->AddMappingContext(SteeringWheelInputMappingContext, 0);
			}
		}
	}

	// only spawn UI on local player controllers
	if (IsLocalPlayerController())
	{
		if (ShouldUseTouchControls())
		{
			// spawn the mobile controls widget
			MobileControlsWidget = CreateWidget<UUserWidget>(this, MobileControlsWidgetClass);

			if (MobileControlsWidget)
			{
				// add the controls to the player screen
				MobileControlsWidget->AddToPlayerScreen(0);

			} else {

				UE_LOG(LogBakuDrive, Error, TEXT("Could not spawn mobile controls widget."));

			}
		}
		

		// spawn the UI widget and add it to the viewport
		VehicleUI = CreateWidget<UBakuDriveUI>(this, VehicleUIClass);

		if (VehicleUI)
		{
			VehicleUI->AddToPlayerScreen(0);

		} else {

			UE_LOG(LogBakuDrive, Error, TEXT("Could not spawn vehicle UI widget."));

		}
	}
}

void ABakuDrivePlayerController::Tick(float Delta)
{
	Super::Tick(Delta);

	if (const ABakuBike* Bike = Cast<ABakuBike>(GetPawn()); Bike && IsValid(VehicleUI))
	{
		VehicleUI->UpdateSpeed(float(Bike->Physics().speed * 100.0));
		VehicleUI->UpdateGear(int32(Bike->Physics().gear));
	}
	else if (IsValid(VehiclePawn) && IsValid(VehicleUI))
	{
		VehicleUI->UpdateSpeed(VehiclePawn->GetChaosVehicleMovement()->GetForwardSpeed());
		VehicleUI->UpdateGear(VehiclePawn->GetChaosVehicleMovement()->GetCurrentGear());
	}
}

void ABakuDrivePlayerController::OnPossess(APawn* InPawn)
{
	Super::OnPossess(InPawn);

	// get a pointer to the controlled pawn
	ABakuDrivePawn* Car = Cast<ABakuDrivePawn>(InPawn);
	// The player on foot has no speed to show.
	if (VehicleUI) { VehicleUI->SetVisibility(Car || Cast<ABakuBike>(InPawn) ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed); }
	if (!Car) { return; }
	VehiclePawn = Car;

	// subscribe to the pawn's OnDestroyed delegate
	VehiclePawn->OnDestroyed.AddUniqueDynamic(this, &ABakuDrivePlayerController::OnPawnDestroyed);
}

void ABakuDrivePlayerController::OnPawnDestroyed(AActor* DestroyedPawn)
{
	// find the player start
	TArray<AActor*> ActorList;
	UGameplayStatics::GetAllActorsOfClass(GetWorld(), APlayerStart::StaticClass(), ActorList);

	if (ActorList.Num() > 0)
	{
		// spawn a vehicle at the player start
		const FTransform SpawnTransform = ActorList[0]->GetActorTransform();

		if (ABakuDrivePawn* RespawnedVehicle = GetWorld()->SpawnActor<ABakuDrivePawn>(VehiclePawnClass, SpawnTransform))
		{
			// possess the vehicle
			Possess(RespawnedVehicle);
		}
	}
}

bool ABakuDrivePlayerController::ShouldUseTouchControls() const
{
	// are we on a mobile platform? Should we force touch?
	return SVirtualJoystick::ShouldDisplayTouchInterface() || bForceTouchControls;
}
