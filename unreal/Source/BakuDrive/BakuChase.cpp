#include "BakuChase.h"
#include "BakuCrash.h"
#include "BakuDrivePawn.h"
#include "BakuDriving.h"
#include "Camera/CameraComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/World.h"

namespace
{
	float Toward(float From, float To, float Rate, float Delta) { return From + FMath::FindDeltaAngleDegrees(From, To) * (1.0f - FMath::Exp(-Rate * Delta)); }
}

UBakuChase::UBakuChase()
{
	PrimaryComponentTick.bCanEverTick = true;
	// After the car has moved, before the picture is taken.
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
}

void UBakuChase::BeginPlay()
{
	Super::BeginPlay();
	CastChecked<ABakuDrivePawn>(GetOwner())->GetBackCamera()->SetAbsolute(true, true, false);
}

void UBakuChase::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	const ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	UCameraComponent* Eye = Car->GetBackCamera();
	const USkeletalMeshComponent* Body = Car->GetMesh();
	const FVector Moves = Body->GetPhysicsLinearVelocity();
	const float Ahead = FVector::DotProduct(Moves, Body->GetForwardVector()) / 100.0f;
	const FRotator Stands = Body->GetComponentRotation();

	// Which way: the way the car looks, and in a slide more the way it goes. It follows a moment late, so one sees the car turn: when it swung ahead into the bend, the car stood still on the screen and seemed not to steer.
	const float Goal = Stands.Yaw + (Ahead > 3.0f ? FMath::Clamp(Car->GetDriving()->Slide, -50.0f, 50.0f) * 0.75f : 0.0f);
	const float Speed = FMath::Clamp(FMath::Abs(Ahead) / 33.0f, 0.0f, 1.0f);
	if (bJump) { Yaw = Goal; Slope = Stands.Pitch; Reach = 100.0f; Fast = Speed; bJump = false; }
	Yaw = Toward(Yaw, Goal, FMath::Lerp(4.5f, 7.0f, Speed), Delta);
	Slope = Toward(Slope, FMath::Abs(Stands.Roll) < 60.0f ? FMath::Clamp(Stands.Pitch, -20.0f, 20.0f) : 0.0f, 3.0f, Delta);
	Fast = FMath::FInterpTo(Fast, Speed, Delta, 1.6f);
	Still += Delta;
	if (Still > 2.5f && FMath::Abs(Ahead) > 2.0f) { Around = FRotator::NormalizeAxis(Around) * FMath::Exp(-2.0f * Delta); }

	const float Wide = FMath::Lerp(76.0f, 92.0f, Fast), Far = FMath::Lerp(740.0f, 860.0f, Fast) * Room;
	const float Turn = Yaw + Around + (bBack ? 180.0f : 0.0f), Lean = Slope * (bBack ? -0.85f : 0.85f);
	const FVector Pivot = Body->GetComponentLocation() + FVector(0.0, 0.0, 150.0);
	const FVector Way = FRotator(Lean - 14.5f - Height, Turn, 0.0f).Vector();

	// A wall in between brings it closer at once, and it goes back slowly.
	FHitResult Wall;
	const bool bHit = GetWorld()->SweepSingleByChannel(Wall, Pivot, Pivot - Way * Far, FQuat::Identity, ECC_Camera, FCollisionShape::MakeSphere(22.0f), FCollisionQueryParams(NAME_None, false, Car)) && !Wall.bStartPenetrating;
	const float Free = bHit ? FMath::Max(Wall.Distance, 260.0f) : Far;
	Reach = Free < Reach ? Free : FMath::FInterpTo(Reach, Free, Delta, 2.5f);
	bPushed = Reach < Far - 40.0f;

	const UBakuCrash* Crash = Car->GetCrash();
	const FRotator Looks(Lean - 7.0f - Height, Turn, 0.0f);
	Eye->SetWorldLocationAndRotation(Pivot - Way * Reach + Looks.RotateVector(Crash->Thrown), Looks + Crash->Rattled);
	Eye->SetFieldOfView(Wide);
	Distance = Reach / 100.0f;
	Share = 2.2f / (2.0f * FMath::Tan(FMath::DegreesToRadians(Wide / 2.0f)) * FMath::Max(Distance - 2.4f, 0.5f));
}
