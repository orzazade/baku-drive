#include "BakuShade.h"
#include "BakuBody.h"
#include "BakuDrivePawn.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"

UBakuShade::UBakuShade()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
	SetUsingAbsoluteLocation(true); SetUsingAbsoluteRotation(true); SetUsingAbsoluteScale(true);
	SetCollisionEnabled(ECollisionEnabled::NoCollision);
	SetGenerateOverlapEvents(false);
	CastShadow = false;
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Plane(TEXT("/Engine/BasicShapes/Plane.Plane"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Paint(TEXT("/Game/City/Kits/Cars/CarShade.CarShade"));
	SetStaticMesh(Plane.Object);
	// Without the paint (a city that was brought in before) there is no patch, instead of a grey plate.
	bPainted = Paint.Succeeded();
	SetMaterial(0, Paint.Object);
}

void UBakuShade::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	const ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	const bool bOwn = Car->IsDriven() && Car->GetBody()->Worn().Kind == INDEX_NONE && bPainted;
	FHitResult Road;
	bool bLies = false;
	if (bOwn)
	{
		const FBoxSphereBounds Box = Car->GetMesh()->Bounds;
		const FVector From(Box.Origin.X, Box.Origin.Y, Car->GetActorLocation().Z + 60.0);
		FCollisionQueryParams Rule(NAME_None, false, Car);
		// In the air there is no patch.
		bLies = Car->GetActorUpVector().Z > 0.7 && GetWorld()->LineTraceSingleByChannel(Road, From, From - FVector(0.0, 0.0, 150.0), ECC_WorldStatic, Rule) && Road.ImpactNormal.Z > 0.7;
	}
	if (bLies != IsVisible()) { SetVisibility(bLies); }
	if (!bLies) { return; }
	const FQuat Lies = FRotationMatrix::MakeFromZX(Road.ImpactNormal, Car->GetActorRightVector()).ToQuat();
	// A plate of a metre; the car is 4.5 long and 2 wide.
	SetWorldTransform(FTransform(Lies, Road.ImpactPoint + Road.ImpactNormal * 2.0, FVector(2.1, 4.6, 1.0)));
}
