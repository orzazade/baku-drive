#include "BakuBarrier.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"

namespace
{
	constexpr float Up = 86.0f;			// degrees
	constexpr float Lifts = 1.3f;		// seconds from down to up
	constexpr float Sees = 11.0f;		// metres before the arm, for a car that rolls; a faster one is seen earlier
	constexpr float Waits = 2.5f;		// seconds after the car has gone
}

ABakuBarrier::ABakuBarrier()
{
	PrimaryActorTick.bCanEverTick = true;
	Arm = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Arm"));
	RootComponent = Arm;
	Arm->SetMobility(EComponentMobility::Movable);
	Arm->SetCollisionProfileName(TEXT("BlockAll"));
}

void ABakuBarrier::BeginPlay()
{
	Super::BeginPlay();
	const FBox Box = Arm->GetStaticMesh() ? Arm->GetStaticMesh()->GetBoundingBox() : FBox(FVector::ZeroVector, FVector(400.0, 0.0, 0.0));
	Middle = GetActorTransform().TransformPosition(FVector(Box.Max.X / 2.0, 0.0, 0.0));
}

void ABakuBarrier::Tick(float Delta)
{
	Super::Tick(Delta);
	const APlayerController* Player = GetWorld()->GetFirstPlayerController();
	const APawn* Car = Player ? Player->GetPawn() : nullptr;
	if (!Car) { return; }
	const FVector To = Middle - Car->GetActorLocation();
	const double Far = To.Size() / 100.0;
	// There are many of them and one car.
	SetActorTickInterval(Far > 120.0 ? 0.5f : 0.0f);
	if (Far > 120.0 && Open <= 0.0f) { return; }
	const double Comes = FMath::Max(0.0, FVector::DotProduct(Car->GetVelocity(), To.GetSafeNormal()) / 100.0);
	const bool bNear = FMath::Abs(To.Z) < 500.0 && Far < Sees + Comes * (Lifts + 0.4);
	Alone = bNear ? 0.0f : Alone + Delta;
	Open = FMath::Clamp(Open + (Alone < Waits ? Delta : -Delta) / Lifts, 0.0f, 1.0f);
	// It starts and stops softly.
	const float Turn = Up * FMath::SmoothStep(0.0f, 1.0f, Open);
	FRotator Now = GetActorRotation();
	if (!FMath::IsNearlyEqual(float(Now.Pitch), Turn, 0.05f)) { Now.Pitch = Turn; SetActorRotation(Now); }
	// A car that is quicker than the arm is not thrown back by the half open arm.
	Arm->SetCollisionEnabled(Open > 0.25f ? ECollisionEnabled::NoCollision : ECollisionEnabled::QueryAndPhysics);
}
