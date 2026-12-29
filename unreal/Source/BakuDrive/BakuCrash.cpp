#include "BakuCrash.h"
#include "BakuBike.h"
#include "BakuArcade.h"
#include "BakuSounds.h"
#include "BakuDrive.h"
#include "BakuDrivePawn.h"
#include "BakuDriving.h"
#include "BakuBits.h"
#include "BakuBody.h"
#include "BakuDents.h"
#include "BakuHelp.h"
#include "BakuTraffic.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "PhysicalMaterials/PhysicalMaterial.h"

UBakuCrash::UBakuCrash()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PrePhysics;
}

void UBakuCrash::BeginPlay()
{
	Super::BeginPlay();
	const ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	USkeletalMeshComponent* Body = Car->GetMesh();
	Metal.Reset(NewObject<UPhysicalMaterial>(this));
	Metal->Restitution = 0.0f;
	Metal->bOverrideRestitutionCombineMode = true;
	Metal->RestitutionCombineMode = EFrictionCombineMode::Min;
	Metal->Friction = 0.3f;
	Metal->bOverrideFrictionCombineMode = true;
	Metal->FrictionCombineMode = EFrictionCombineMode::Min;
	Body->OnComponentHit.AddDynamic(this, &UBakuCrash::OnHit);
	Feel();
	// Another car (V, or one from the street) is a new body: without this no wall and no other car was felt any more, 26 bangs in one drive and none of them counted.
	Body->RegisterOnPhysicsCreatedDelegate(FOnSkelMeshPhysicsCreated::CreateUObject(this, &UBakuCrash::Feel));
}

void UBakuCrash::Feel()
{
	USkeletalMeshComponent* Body = CastChecked<ABakuDrivePawn>(GetOwner())->GetMesh();
	Body->SetPhysMaterialOverride(Metal.Get());
	Body->SetUseCCD(true);
	Body->SetNotifyRigidBodyCollision(true);
	// Its wheels stand on the ground, not on other cars: in a head-on crash a wheel that felt the bonnet of the other one as road was pushed up by its whole spring, and the car flew to a balcony
	// (28 Dec 2026). Unreal leaves out what is a "vehicle"; those of the street are plain moving things.
	UChaosWheeledVehicleMovementComponent* Drive = CastChecked<ABakuDrivePawn>(GetOwner())->GetChaosVehicleMovement();
	Drive->SetWheelTraceResponseToChannel(ECC_WorldDynamic, ECR_Ignore); Drive->SetWheelTraceResponseToChannel(ECC_PhysicsBody, ECR_Ignore);
}

void UBakuCrash::OnHit(UPrimitiveComponent* Mine, AActor* Other, UPrimitiveComponent* Theirs, FVector Push, const FHitResult& Hit)
{
	const FVector Middle = GetOwner()->GetActorLocation();
	const ABakuDrivePawn* Pawn = CastChecked<ABakuDrivePawn>(GetOwner());
	UBakuTraffic* Traffic = Pawn->GetTraffic();
	// The road and the kerbs are for the wheels, they are no crash. Another car always is: a low nose goes under the bumper of an offroader and touches it down there.
	const bool bCar = Traffic && (Traffic->Parks(Theirs) || Traffic->Owns(Theirs));
	if (bCar) { SinceCar = 0.0f; }
	if (!bCar && (FMath::Abs(Hit.ImpactNormal.Z) > 0.6 || Hit.ImpactPoint.Z < Middle.Z + 20.0)) { return; }
	FVector Out = Hit.ImpactNormal.Size2D() > 0.5 ? Hit.ImpactNormal.GetSafeNormal2D() : (Middle - Hit.ImpactPoint).GetSafeNormal2D();
	if (FVector::DotProduct(Out, Middle - Hit.ImpactPoint) < 0.0) { Out = -Out; }
	// The motorcycle is no wall, standing or lying: a car of 1.5 tonnes hardly feels its 200 kg. One bang touches it in several places: it costs speed once.
	if (ABakuBike* Bike = Cast<ABakuBike>(Other); Bike && !Bike->IsRidden() && Before.Size2D() > 120.0)
	{
		if (-FVector::DotProduct(Before, Out) > 60.0 && Bike->Knock(Before * 0.9)) { Before *= 0.88; }
		Before.Z = FMath::Min(Before.Z, 0.0);
		CastChecked<ABakuDrivePawn>(GetOwner())->GetMesh()->SetPhysicsLinearVelocity(Before);
		return;
	}
	// A parked car is no wall either: from a brisk walk on it comes loose.
	if (Traffic && Traffic->Parks(Theirs) && -FVector::DotProduct(Before, Out) > 120.0) { if (UPrimitiveComponent* Loose = Traffic->Unpark(Theirs, Hit.Item, Hit.ImpactPoint)) { Theirs = Loose; } }
	if (Traffic && Traffic->Owns(Theirs))
	{
		// Another car is no wall: it takes its share, and one drives on slower.
		FVector After;
		const int32 Was = Traffic->Struck;
		const float Blow = Traffic->Strike(Theirs, Hit.ImpactPoint, Out, Before, After);
		if (Blow <= 0.0f) { return; }
		if (Since < 0.3f && Blow <= Hardness)
		{
			// A second one right after the first, a bit softer: no new bang, but for the physics it was a wall until now, so the speed is put right as well.
			if (Traffic->Struck > Was) { After.Z = FMath::Min(Before.Z, 0.0); Before = After; CastChecked<ABakuDrivePawn>(GetOwner())->GetMesh()->SetPhysicsLinearVelocity(After); }
			return;
		}
		Away = Out;
		Into = Before.GetSafeNormal2D();
		bWall = false;
		Allowed = FMath::Max(FVector::DotProduct(After, Out), 0.0) + 60.0;
		Since = 0.0f;
		Hardness = Square = Blow;
		BakuArcade::Jolt(FMath::Clamp(Blow / 15.0f, 0.0f, 0.8f));
		Count++;
		Pawn->GetBody()->Dent(Hit.ImpactPoint, Out, BakuDents::Depth(Blow, BakuDents::EWide::Car), BakuDents::EWide::Car);
		const float Loud = FMath::GetMappedRangeValueClamped(FVector2f(1.0f, 15.0f), FVector2f(0.3f, 1.0f), Blow);
		BakuSounds::Hit(this, Blow, Loud, FMath::GetMappedRangeValueClamped(FVector2f(4.0f, 22.0f), FVector2f(1.1f, 0.85f), Blow));
		if (Blow > 5.0f)
		{
			const float Hard = FMath::Clamp(Blow / 18.0f, 0.2f, 1.2f), Floor = Middle.Z;
			if (Blow >= BakuSounds::Breaks) Pawn->GetBits()->Throw(UBakuBits::Glass, int32(120 * Hard), Hit.ImpactPoint, FVector(30, 30, 20), Before * 0.5, 320.0f * Hard + 80.0f, Floor, FLinearColor(0.55f, 0.65f, 0.68f));
			Pawn->GetBits()->Throw(UBakuBits::Spark, int32(60 * Hard), Hit.ImpactPoint, FVector(15, 15, 15), Before * 0.7, 480.0f * Hard, Floor, FLinearColor(1.0f, 0.55f, 0.18f));
		}
		After.Z = FMath::Min(Before.Z, 0.0);
		Before = After;		// for the next one that is hit in the same picture
		CastChecked<ABakuDrivePawn>(GetOwner())->GetMesh()->SetPhysicsLinearVelocity(After);
		return;
	}
	const float Speed = -FVector::DotProduct(Before, Out) / 100.0f;
	if (Speed < 1.2f || (Since < 0.3f && Speed <= Hardness)) { return; }

	Away = Out;
	Into = Before.GetSafeNormal2D();
	bWall = true;
	Allowed = Speed * KeptSpeed(Speed) * 100.0f;
	Since = 0.0f;
	if (Speed > 12.0f) { Stopped = 0.0f; }
	Hardness = Square = Speed;
	BakuArcade::Jolt(FMath::Clamp(Speed / 15.0f, 0.0f, 0.8f));
	Count++;
	const UStaticMeshComponent* Copies = Cast<UStaticMeshComponent>(Theirs);
	// A post makes a narrow deep dent, a house a flat one.
	const FVector Thick = Copies && Copies->GetStaticMesh() ? Copies->GetStaticMesh()->GetBounds().BoxExtent : FVector(1000.0);
	const BakuDents::EWide Wide = FMath::Min(Thick.X, Thick.Y) < 40.0 && FMath::Max(Thick.X, Thick.Y) < 260.0 ? BakuDents::EWide::Post : BakuDents::EWide::Wall;
	Pawn->GetBody()->Dent(Hit.ImpactPoint, Out, BakuDents::Depth(Speed, Wide), Wide);
	UE_LOG(LogBakuDrive, Log, TEXT("Crash at %.0f km/h into %s, part %s, x %.0f y %.0f, %.1f m above the wheels"), Speed * 3.6f, *GetNameSafe(Other),
		*GetNameSafe(Copies ? Cast<UObject>(Copies->GetStaticMesh()) : Theirs), Hit.ImpactPoint.X / 100.0, -Hit.ImpactPoint.Y / 100.0, (Hit.ImpactPoint.Z - Middle.Z) / 100.0);
	if (Speed < 5.0f) { BakuSounds::Hit(this, FMath::Min(Speed, 3.9f), FMath::GetMappedRangeValueClamped(FVector2f(1.2f, 5.0f), FVector2f(0.25f, 0.75f), Speed)); }
	else { BakuSounds::Hit(this, Speed, FMath::GetMappedRangeValueClamped(FVector2f(5.0f, 18.0f), FVector2f(0.6f, 1.0f), Speed), FMath::GetMappedRangeValueClamped(FVector2f(5.0f, 25.0f), FVector2f(1.1f, 0.88f), Speed)); }
	// Into the wall: gone, but for the little bounce. Along the wall: it scrapes, metal on stone.
	FVector Along = FVector::VectorPlaneProject(Before, Out);
	Along.Z = 0.0;
	const double Scrape = 0.4 * (Speed * 100.0 + Allowed);
	Along = Along.GetSafeNormal() * FMath::Max(0.0, Along.Size() - Scrape);
	USkeletalMeshComponent* Body = CastChecked<ABakuDrivePawn>(GetOwner())->GetMesh();
	Body->SetPhysicsLinearVelocity(Along + Out * Allowed + FVector(0.0, 0.0, FMath::Min(Before.Z, 0.0)));
}

void UBakuCrash::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	const ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	USkeletalMeshComponent* Body = Car->GetMesh();
	Since += Delta;
	// He stands at a wall after a hard one: the quick way back into the drive, told a few times. On 28 Dec the maker used it once in 23 crashes.
	if (Stopped >= 0.0f && (Stopped += Delta) > 0.8f)
	{
		if (Told < 6 && Car->IsDriven() && Body->GetPhysicsLinearVelocity().Size2D() < 400.0) { Told++; Car->GetHelp()->Tell(TEXT("R  three seconds back")); }
		Stopped = -1.0f;
	}
	SinceCar += Delta;
	if (SinceCar < 0.2f && Car->IsDriven())
	{
		// On the gas against another car the low nose slides under it and climbs. No faster up than a steep street goes.
		FVector Goes = Body->GetPhysicsLinearVelocity();
		if (const double Most = 40.0 + 0.15 * Goes.Size2D(); Goes.Z > Most) { Goes.Z = Most; Body->SetPhysicsLinearVelocity(Goes); }
		FVector Turn = Body->GetComponentTransform().InverseTransformVectorNoScale(Body->GetPhysicsAngularVelocityInDegrees());
		if (FMath::Max(FMath::Abs(Turn.X), FMath::Abs(Turn.Y)) > 40.0) { Turn.X = FMath::Clamp(Turn.X, -40.0, 40.0); Turn.Y = FMath::Clamp(Turn.Y, -40.0, 40.0); Body->SetPhysicsAngularVelocityInDegrees(Body->GetComponentTransform().TransformVectorNoScale(Turn)); }
	}
	if (Since < 0.5f)
	{
		// The physics still pushes the car out of the wall. Don't let that become a jump.
		FVector Now = Body->GetPhysicsLinearVelocity();
		const double Off = FVector::DotProduct(Now, Away);
		// A short rock back and it stands: no driver rolls away from the wall he just hit. Who has the gas down to get away may.
		if (bWall && Car->GetDriving()->GasPressed() < 0.1f && Car->GetDriving()->BrakePressed() < 0.1f) { Allowed = FMath::Max(Allowed * FMath::Exp(-6.0f * Delta), 10.0f); }
		if (Off > Allowed) { Now -= Away * (Off - Allowed); }
		// Nor back the way it came, whatever side it was touched from: a bent car does not spring back.
		if (const double Back = -FVector::DotProduct(Now, Into); Back > 60.0 && Car->GetDriving()->BrakePressed() < 0.1f) { Now += Into * (Back - 60.0); }
		Now.Z = FMath::Min(Now.Z, 120.0);
		Body->SetPhysicsLinearVelocity(Now);
		const FVector Turn = Body->GetComponentTransform().InverseTransformVectorNoScale(Body->GetPhysicsAngularVelocityInDegrees());
		Body->SetPhysicsAngularVelocityInDegrees(Body->GetComponentTransform().TransformVectorNoScale(FVector(FMath::Clamp(Turn.X, -45.0, 45.0), FMath::Clamp(Turn.Y, -45.0, 45.0), FMath::Clamp(Turn.Z, -120.0, 120.0))));
	}
	Before = Body->GetPhysicsLinearVelocity();

	// The driver is thrown forward and shaken: short, and stronger the harder it was.
	SinceKnock += Delta;
	const bool bKnock = SinceKnock < Since;
	const float Time = bKnock ? SinceKnock : Since;
	const float Shake = FMath::Clamp((bKnock ? Knock : Hardness) / 18.0f, 0.0f, 1.0f) * FMath::Exp(-Time * 7.0f);
	Thrown = Time < 1.0f ? FVector(45.0f * Shake, 14.0f * Shake * FMath::Sin(Time * 71.0f), 18.0f * Shake * FMath::Sin(Time * 53.0f)) : FVector::ZeroVector;
	Rattled = Time < 1.0f ? FRotator(-2.5f * Shake * FMath::Cos(Time * 47.0f), 0.0f, 2.0f * Shake * FMath::Sin(Time * 61.0f)) : FRotator::ZeroRotator;
	if (Since > 1.0f) { Hardness = 0.0f; }
}
