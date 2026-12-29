#include "BakuBody.h"
#include "BakuEpicDrive.h"
#include "BakuDrive.h"
#include "BakuDrivePawn.h"
#include "BakuDriving.h"
#include "BakuNight.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "Components/MeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"

namespace
{
	/** How each car drives against the sports car: gas, how fast it turns, km/h at most. */
	struct FTemper { const TCHAR* Name; float Gas, Turn, Top; };
	constexpr FTemper Tempers[] = {
		{ TEXT("SovietSaloon"), 0.62f, 0.88f, 130.0f },
		{ TEXT("SovietSaloonOld"), 0.60f, 0.86f, 122.0f },
		{ TEXT("SovietEstate"), 0.60f, 0.86f, 122.0f },
		{ TEXT("SovietOffroader"), 0.60f, 0.82f, 112.0f },
		{ TEXT("SmallSaloon"), 0.72f, 0.93f, 170.0f },
		{ TEXT("BudgetSaloon"), 0.70f, 0.93f, 162.0f },
		{ TEXT("WhiteTaxi"), 0.72f, 0.94f, 168.0f },
		{ TEXT("LondonTaxi"), 0.64f, 0.96f, 130.0f },	// it turns on the spot, as they do
		{ TEXT("Hatchback"), 0.76f, 0.98f, 178.0f },
		{ TEXT("CityHatch"), 0.68f, 1.0f, 150.0f },
		{ TEXT("BigSaloon"), 0.80f, 0.92f, 195.0f },
		{ TEXT("ModernSaloon"), 0.88f, 0.96f, 210.0f },
		{ TEXT("ExecutiveSaloon"), 1.00f, 0.97f, 235.0f },
		{ TEXT("Crossover"), 0.78f, 0.91f, 180.0f },
		{ TEXT("PoliceSaloon"), 0.98f, 0.98f, 230.0f },
		{ TEXT("PoliceCrossover"), 0.90f, 0.93f, 205.0f },
		{ TEXT("SmallCrossover"), 0.74f, 0.93f, 170.0f },
		{ TEXT("Offroader"), 0.74f, 0.86f, 155.0f },
		{ TEXT("BigOffroader"), 0.86f, 0.85f, 190.0f },
		{ TEXT("FamilyVan"), 0.70f, 0.87f, 165.0f },
		{ TEXT("Pickup"), 0.74f, 0.84f, 155.0f },
		{ TEXT("Van"), 0.66f, 0.80f, 140.0f },
		{ TEXT("FirstSaloon"), 0.56f, 0.88f, 125.0f },
		{ TEXT("NarrowSaloon"), 0.62f, 0.88f, 135.0f },
		{ TEXT("BroadSaloon"), 0.62f, 0.86f, 142.0f },
		{ TEXT("CrownSaloon"), 0.54f, 0.82f, 128.0f },
		{ TEXT("RearMini"), 0.52f, 0.94f, 115.0f },
		{ TEXT("CanvasFour"), 0.56f, 0.80f, 112.0f },
		{ TEXT("ForwardVan"), 0.52f, 0.80f, 105.0f },
		{ TEXT("MidWedge"), 1.12f, 1.02f, 300.0f },
		{ TEXT("RearCoupe"), 1.04f, 1.02f, 285.0f },
		{ TEXT("GrandTourer"), 1.10f, 0.97f, 300.0f },
		{ TEXT("WingHyper"), 1.18f, 1.05f, 310.0f },
		{ TEXT("Roadster"), 0.92f, 1.04f, 219.0f },
		{ TEXT("SportSaloon"), 1.04f, 0.98f, 250.0f },
		{ TEXT("HotHatch"), 0.92f, 1.02f, 232.0f },
		{ TEXT("SportUtility"), 1.02f, 0.92f, 280.0f },
	};
}

UBakuBody::UBakuBody()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
}

void UBakuBody::BeginPlay()
{
	Super::BeginPlay();
	BakuDents::Load(Paints);
	// For trying: `-BakuDent=14` starts with a car that met a wall at so many m/s, head on and with a door.
	if (float Hard = 0.0f; FParse::Value(FCommandLine::Get(), TEXT("BakuDent="), Hard))
	{
		const FTransform Frame = CastChecked<ABakuDrivePawn>(GetOwner())->GetMesh()->GetComponentTransform();
		Dent(Frame.TransformPosition(FVector(230.0, 55.0, 45.0)), Frame.TransformVectorNoScale(FVector(-1.0, -0.15, 0.0)), BakuDents::Depth(Hard, BakuDents::EWide::Car), BakuDents::EWide::Car);
		Dent(Frame.TransformPosition(FVector(-20.0, -95.0, 45.0)), Frame.TransformVectorNoScale(FVector(0.0, 1.0, 0.0)), BakuDents::Depth(Hard, BakuDents::EWide::Post), BakuDents::EWide::Post);
	}
}

void UBakuBody::Dent(const FVector& Where, const FVector& Into, float Deep, BakuDents::EWide Wide)
{
	if (Deep < 1.0f) { return; }
	const USceneComponent* Frame = Shape ? static_cast<USceneComponent*>(Shape.Get()) : CastChecked<ABakuDrivePawn>(GetOwner())->GetMesh();
	// A post breaks a moment before the metal is there: the dent belongs on the car and not in the air before it.
	FBox Box(ForceInit);
	if (const UStaticMeshComponent* Still = Cast<UStaticMeshComponent>(Frame)) { if (Still->GetStaticMesh()) { Box = Still->GetStaticMesh()->GetBoundingBox(); } }
	else if (const USkeletalMeshComponent* Own = Cast<USkeletalMeshComponent>(Frame)) { if (Own->GetSkeletalMeshAsset()) { Box = Own->GetSkeletalMeshAsset()->GetImportedBounds().GetBox(); } }
	FVector At = Frame->GetComponentTransform().InverseTransformPosition(Where);
	if (Box.IsValid) { At = Box.ExpandBy(FVector(-4.0, -4.0, 0.0)).GetClosestPointTo(At); }
	BakuDents::Add(Now.Dents, At, Frame->GetComponentTransform().InverseTransformVectorNoScale(Into), Deep, Wide, Shape != nullptr);
	Bend();
}

void UBakuBody::Bend()
{
	BakuDents::Show(Shape ? static_cast<USceneComponent*>(Shape.Get()) : CastChecked<ABakuDrivePawn>(GetOwner())->GetMesh(), Now.Dents);
}

void UBakuBody::Repair()
{
	if (Now.Dents.IsEmpty()) { return; }
	Now.Dents.Reset();
	Bend();
}

void UBakuBody::Measure()
{
	if (bMeasured) { return; }
	bMeasured = true;
	const ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	const USkeletalMesh* Mesh = Car->GetMesh()->GetSkeletalMeshAsset();
	const UChaosWheeledVehicleMovementComponent* Drive = Car->GetChaosVehicleMovement();
	if (!Mesh || Drive->WheelSetups.Num() < 4) { return; }
	const FReferenceSkeleton& Bones = Mesh->GetRefSkeleton();
	for (int32 i = 0; i < 4; i++)
	{
		FTransform At;
		for (int32 b = Bones.FindBoneIndex(Drive->WheelSetups[i].BoneName); b != INDEX_NONE; b = Bones.GetParentIndex(b)) { At = At * Bones.GetRefBonePose()[b]; }
		Middle += (At.GetLocation() - FVector(0.0, 0.0, 42.5)) * 0.25;	// the tyre, and how far the springs give way under the car (measured: tools/walk-test.zsh)
	}
	UE_LOG(LogBakuDrive, Log, TEXT("Body: the axles of the own car have their middle at %.0f %.0f %.0f"), Middle.X, Middle.Y, Middle.Z);
}

void UBakuBody::Wear(const UBakuTraffic::FLook& Look)
{
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	const UBakuTraffic* Street = Car->GetTraffic();
	USkeletalMeshComponent* Mesh = Car->GetMesh();
	Measure();
	if (Shape) { Shape->DestroyComponent(); Shape = nullptr; }
	for (USceneComponent* One : Hidden) { if (One) { One->SetVisibility(true, false); } }
	Hidden.Reset();
	Now = Look;
	Ahead = 0.0;
	UBakuDriving::FTemper Temper;
	const FString Name = Street ? Street->NameOf(Look) : FString();
	if (FVector Axles; Street && Look.Kind != INDEX_NONE && UBakuTraffic::AxlesOf(Name, Axles))
	{
		TArray<USceneComponent*> Parts;
		Mesh->GetChildrenComponents(true, Parts);
		// The sports car is some plain shapes on an unseen body. What flies off or lies on the road hangs on it too, and stays.
		for (USceneComponent* One : Parts) { if (One->IsVisible() && One->GetClass() == UStaticMeshComponent::StaticClass()) { One->SetVisibility(false, false); Hidden.Add(One); } }
		Ahead = -(Axles.X + Axles.Y) * 0.5;
		Tyre = Axles.Z;
		Shape = Street->Dress(Car, Look, true);
		Shape->SetupAttachment(Mesh);
		Shape->SetRelativeLocationAndRotation(Middle + FVector(Ahead, 0.0, 0.0), FRotator(0.0, -90.0, 0.0));
		Shape->RegisterComponent();
		bSits = false;
		for (const FTemper& One : Tempers) { if (Name == One.Name) { Temper = { One.Gas, One.Turn, One.Top / 3.6f }; } }
	}
	Car->GetDriving()->Temper = Temper;
	BakuEpicDrive::Change(Car, BakuEpicDrive::For(Shape ? Name : FString()));
	Bend();		// the marks go with the car that has them
}

FTransform UBakuBody::Stands() const
{
	const USkeletalMeshComponent* Mesh = CastChecked<ABakuDrivePawn>(GetOwner())->GetMesh();
	return FTransform(Mesh->GetComponentQuat(), Mesh->GetComponentTransform().TransformPositionNoScale(Now.Kind == INDEX_NONE ? FVector(0.0, 0.0, Middle.Z) : Middle + FVector(Ahead, 0.0, 0.0)));
}

void UBakuBody::StandAt(const FTransform& Place)
{
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	Measure();
	const FVector Own = Now.Kind == INDEX_NONE ? FVector(0.0, 0.0, Middle.Z) : Middle + FVector(Ahead, 0.0, 0.0);
	Car->SetActorTransform(FTransform(Place.GetRotation(), Place.GetLocation() - Place.GetRotation().RotateVector(Own) + FVector(0.0, 0.0, 4.0)), false, nullptr, ETeleportType::TeleportPhysics);
	// A sleeping car would hang in the air where it was put.
	Car->GetMesh()->WakeAllRigidBodies();
	Car->GetMesh()->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector);
	Car->GetMesh()->SetPhysicsLinearVelocity(FVector(0.0, 0.0, -30.0));
}

void UBakuBody::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	if (!Shape) { return; }
	const ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	const UBakuDriving* Keys = Car->GetDriving();
	const double Speed = Car->GetMesh()->GetComponentTransform().InverseTransformVectorNoScale(Car->GetVelocity()).X;
	Rolled = FMath::Fmod(Rolled + float(Speed) * Delta / Tyre, UE_TWO_PI);
	Steered = FMath::FInterpTo(Steered, FMath::Clamp(Keys->WheelsTurned(), -28.0f, 28.0f), Delta, 18.0f);
	Shape->SetCustomPrimitiveDataFloat(0, Rolled);
	Shape->SetCustomPrimitiveDataFloat(5, Car->IsDriven() && (Keys->BrakePressed() > 0.1f || Keys->IsHand()) ? 1.0f : 0.14f * UBakuNight::In(GetWorld()));
	Shape->SetCustomPrimitiveDataFloat(6, FMath::DegreesToRadians(Steered));
	if (Car->IsDriven() != bSits) { bSits = Car->IsDriven(); UBakuTraffic::Seat(Shape, Car->GetTraffic()->NameOf(Now), bSits, 0.55f); }
}
