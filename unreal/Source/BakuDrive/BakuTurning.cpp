#include "BakuTurning.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"

ABakuTurning::ABakuTurning()
{
	PrimaryActorTick.bCanEverTick = true;
	Shape = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Shape"));
	Shape->SetMobility(EComponentMobility::Movable);
	Shape->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	RootComponent = Shape;
}

void ABakuTurning::Tick(float Delta)
{
	Super::Tick(Delta);
	const APlayerController* Player = GetWorld()->GetFirstPlayerController();
	const bool bNear = Player && Player->PlayerCameraManager && FVector::DistSquared2D(Player->PlayerCameraManager->GetCameraLocation(), GetActorLocation()) < FMath::Square(30000.0);
	// Far off it looks for somebody twice a second, near it turns with every picture.
	PrimaryActorTick.TickInterval = bNear ? 0.0f : 0.5f;
	// Unreal counts with the clock.
	if (bNear) { AddActorLocalRotation(FRotator(0.0f, -Speed * FMath::Min(Delta, 0.1f), 0.0f)); }
}
