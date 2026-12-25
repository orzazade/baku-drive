#include "BakuCrash.h"
#include "BakuSounds.h"
#include "BakuDrive.h"
#include "BakuDrivePawn.h"
#include "BakuBits.h"
#include "BakuTraffic.h"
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
	UPhysicalMaterial* Metal = NewObject<UPhysicalMaterial>(this);
	Metal->Restitution = 0.0f;
	Metal->bOverrideRestitutionCombineMode = true;
	Metal->RestitutionCombineMode = EFrictionCombineMode::Min;
	Metal->Friction = 0.3f;
	Metal->bOverrideFrictionCombineMode = true;
	Metal->FrictionCombineMode = EFrictionCombineMode::Min;
	Body->SetPhysMaterialOverride(Metal);
	Body->SetUseCCD(true);
	Body->SetNotifyRigidBodyCollision(true);
	Body->OnComponentHit.AddDynamic(this, &UBakuCrash::OnHit);
}

void UBakuCrash::OnHit(UPrimitiveComponent* Mine, AActor* Other, UPrimitiveComponent* Theirs, FVector Push, const FHitResult& Hit)
{
	const FVector Middle = GetOwner()->GetActorLocation();
	// The road and the kerbs are for the wheels, they are no crash.
	if (FMath::Abs(Hit.ImpactNormal.Z) > 0.6 || Hit.ImpactPoint.Z < Middle.Z + 20.0) { return; }
	FVector Out = Hit.ImpactNormal.GetSafeNormal2D();
	if (FVector::DotProduct(Out, Middle - Hit.ImpactPoint) < 0.0) { Out = -Out; }
	const ABakuDrivePawn* Pawn = CastChecked<ABakuDrivePawn>(GetOwner());
	if (UBakuTraffic* Traffic = Pawn->GetTraffic(); Traffic && Traffic->Owns(Theirs))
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
		Allowed = FMath::Max(FVector::DotProduct(After, Out), 0.0) + 60.0;
		Since = 0.0f;
		Hardness = Square = Blow;
		Count++;
		const float Loud = FMath::GetMappedRangeValueClamped(FVector2f(1.0f, 15.0f), FVector2f(0.3f, 1.0f), Blow);
		BakuSounds::Play(this, Blow < 4.0f ? TEXT("bump") : TEXT("crash"), Loud, FMath::GetMappedRangeValueClamped(FVector2f(4.0f, 22.0f), FVector2f(1.1f, 0.85f), Blow));
		if (Blow > 5.0f)
		{
			const float Hard = FMath::Clamp(Blow / 18.0f, 0.2f, 1.2f), Floor = Middle.Z;
			Pawn->GetBits()->Throw(UBakuBits::Glass, int32(120 * Hard), Hit.ImpactPoint, FVector(30, 30, 20), Before * 0.5, 320.0f * Hard + 80.0f, Floor, FLinearColor(0.55f, 0.65f, 0.68f));
			Pawn->GetBits()->Throw(UBakuBits::Spark, int32(60 * Hard), Hit.ImpactPoint, FVector(15, 15, 15), Before * 0.7, 480.0f * Hard, Floor, FLinearColor(1.0f, 0.55f, 0.18f));
			BakuSounds::Play(this, TEXT("glass"), 0.6f * Loud);
		}
		After.Z = FMath::Min(Before.Z, 0.0);
		Before = After;		// for the next one that is hit in the same picture
		CastChecked<ABakuDrivePawn>(GetOwner())->GetMesh()->SetPhysicsLinearVelocity(After);
		return;
	}
	const float Speed = -FVector::DotProduct(Before, Out) / 100.0f;
	if (Speed < 1.2f || (Since < 0.3f && Speed <= Hardness)) { return; }

	Away = Out;
	Allowed = Speed * KeptSpeed(Speed) * 100.0f;
	Since = 0.0f;
	Hardness = Square = Speed;
	Count++;
	const UStaticMeshComponent* Copies = Cast<UStaticMeshComponent>(Theirs);
	UE_LOG(LogBakuDrive, Log, TEXT("Crash at %.0f km/h into %s, part %s, x %.0f y %.0f, %.1f m above the wheels"), Speed * 3.6f, *GetNameSafe(Other),
		*GetNameSafe(Copies ? Cast<UObject>(Copies->GetStaticMesh()) : Theirs), Hit.ImpactPoint.X / 100.0, -Hit.ImpactPoint.Y / 100.0, (Hit.ImpactPoint.Z - Middle.Z) / 100.0);
	if (Speed < 5.0f) { BakuSounds::Play(this, TEXT("bump"), FMath::GetMappedRangeValueClamped(FVector2f(1.2f, 5.0f), FVector2f(0.25f, 0.75f), Speed)); }
	else { BakuSounds::Play(this, TEXT("crash"), FMath::GetMappedRangeValueClamped(FVector2f(5.0f, 18.0f), FVector2f(0.6f, 1.0f), Speed), FMath::GetMappedRangeValueClamped(FVector2f(5.0f, 25.0f), FVector2f(1.1f, 0.88f), Speed)); }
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
	if (Since < 0.5f)
	{
		// The physics still pushes the car out of the wall. Don't let that become a jump.
		FVector Now = Body->GetPhysicsLinearVelocity();
		const double Off = FVector::DotProduct(Now, Away);
		if (Off > Allowed) { Now -= Away * (Off - Allowed); }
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
