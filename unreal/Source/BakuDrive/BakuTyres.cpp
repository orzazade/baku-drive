#include "BakuTyres.h"
#include "BakuDrivePawn.h"
#include "BakuDriving.h"
#include "Camera/PlayerCameraManager.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInterface.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
	constexpr int32 MostMarks = 1600, MostPuffs = 72;
	constexpr float Piece = 45.0f;		// centimetres of road under one piece of a mark
	constexpr float Broad = 24.0f;		// and how wide it is
}

UBakuTyres::UBakuTyres()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Plane(TEXT("/Engine/BasicShapes/Plane.Plane"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Dark(TEXT("/Game/Tyres/M_TyreMark.M_TyreMark"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Cloud(TEXT("/Game/Tyres/M_TyreSmoke.M_TyreSmoke"));
	Flat = Plane.Object; MarkPaint = Dark.Object; SmokePaint = Cloud.Object;
}

UInstancedStaticMeshComponent* UBakuTyres::Pieces(UMaterialInterface* Paint, int32 Numbers)
{
	UInstancedStaticMeshComponent* Made = NewObject<UInstancedStaticMeshComponent>(GetOwner());
	Made->SetupAttachment(GetOwner()->GetRootComponent());
	Made->SetUsingAbsoluteLocation(true); Made->SetUsingAbsoluteRotation(true); Made->SetUsingAbsoluteScale(true);
	Made->SetStaticMesh(Flat);
	Made->SetMaterial(0, Paint);
	Made->SetNumCustomDataFloats(Numbers);
	Made->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Made->SetCastShadow(false);
	Made->SetCanEverAffectNavigation(false);
	Made->bAffectDistanceFieldLighting = false;
	Made->RegisterComponent();
	return Made;
}

void UBakuTyres::BeginPlay()
{
	Super::BeginPlay();
	if (!Flat || !MarkPaint || !SmokePaint) { UE_LOG(LogTemp, Warning, TEXT("Tyres: no paints, run tools/unreal_tyres.py")); SetComponentTickEnabled(false); return; }
	Marks = Pieces(MarkPaint, 1);
	Smoke = Pieces(SmokePaint, 2);
	// The marks lie on the road, the smoke is seen over them.
	Smoke->SetTranslucentSortPriority(2);
	Puffs.SetNum(MostPuffs);
	TArray<FTransform> None;
	None.Init(FTransform(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector), MostPuffs);
	Smoke->AddInstances(None, false, true);
}

void UBakuTyres::Mark(int32 Wheel, const FVector& Spot, const FVector& Up, float Dark)
{
	const FVector Here = Spot + Up * 1.5;
	if (!bOn[Wheel]) { bOn[Wheel] = true; Last[Wheel] = Here; return; }
	const FVector Along = Here - Last[Wheel];
	const double Long = Along.Size();
	if (Long < Piece) { return; }
	// After a jump or R there is no mark between the two spots.
	if (Long < 400.0)
	{
		// A little longer than the step, so there is no gap in a bend.
		const FTransform Lies(FRotationMatrix::MakeFromXZ(Along, Up).ToQuat(), (Here + Last[Wheel]) * 0.5, FVector((Long + 4.0) / 100.0, Broad / 100.0, 1.0));
		int32 At = NextMark;
		if (Marks->GetInstanceCount() < MostMarks) { At = Marks->AddInstance(Lies, true); }
		else { Marks->UpdateInstanceTransform(At, Lies, true, false, true); NextMark = (NextMark + 1) % MostMarks; }
		Marks->SetCustomDataValue(At, 0, Dark, false);
		MarksLaid++;
	}
	Last[Wheel] = Here;
}

void UBakuTyres::Blow(const FVector& Spot, const FVector& Moves, float Thick)
{
	// A film shot without smoke.
	static const bool bClear = FParse::Param(FCommandLine::Get(), TEXT("BakuClear"));
	if (bClear) { return; }
	FPuff& P = Puffs[NextPuff];
	NextPuff = (NextPuff + 1) % MostPuffs;
	P.At = Spot + FVector(FMath::FRandRange(-12.0f, 12.0f), FMath::FRandRange(-12.0f, 12.0f), 14.0);
	P.Moves = Moves * 0.22 + FVector(FMath::FRandRange(-60.0f, 60.0f), FMath::FRandRange(-60.0f, 60.0f), FMath::FRandRange(50.0f, 120.0f));
	P.Age = 0.0f; P.Life = FMath::FRandRange(1.1f, 2.0f);
	P.Size = FMath::FRandRange(0.5f, 0.8f); P.Turn = FMath::FRandRange(0.0f, 360.0f); P.Spin = FMath::FRandRange(-50.0f, 50.0f);
	P.Thick = Thick; P.Seed = FMath::FRand();
	PuffsBlown++;
}

void UBakuTyres::Burst(const FVector& Spot, const FVector& Moves, int32 Number)
{
	if (Puffs.Num() < MostPuffs) { return; }
	for (int32 i = 0; i < Number; i++) { Blow(Spot, Moves * FMath::FRandRange(0.4f, 1.6f), 0.55f); }
}

void UBakuTyres::MovePuffs(float Delta)
{
	const APlayerController* Player = GetWorld()->GetFirstPlayerController();
	if (!Player || !Player->PlayerCameraManager) { return; }
	const FVector Eye = Player->PlayerCameraManager->GetCameraLocation();
	bool bAny = false;
	TArray<FTransform> All;
	All.Reserve(MostPuffs);
	for (int32 i = 0; i < MostPuffs; i++)
	{
		FPuff& P = Puffs[i];
		P.Age += Delta;
		if (P.Age >= P.Life) { All.Emplace(FQuat::Identity, P.At, FVector::ZeroVector); continue; }
		bAny = true;
		P.Moves *= FMath::Exp(-1.9f * Delta);
		P.Moves.Z += 35.0f * Delta;
		P.At += P.Moves * Delta;
		P.Turn += P.Spin * Delta;
		const float Part = P.Age / P.Life;
		// It grows fast at first and thins out as it does.
		const float Size = P.Size + 3.0f * FMath::Sqrt(Part);
		const FVector To = (Eye - P.At).GetSafeNormal();
		const FQuat Faces = FQuat(To, FMath::DegreesToRadians(P.Turn)) * FRotationMatrix::MakeFromZX(To, FVector::UpVector).ToQuat();
		All.Emplace(Faces, P.At, FVector(Size, Size, 1.0f));
		Smoke->SetCustomDataValue(i, 0, P.Thick * FMath::Min(1.0f, Part * 9.0f) * FMath::Square(1.0f - Part), false);
		Smoke->SetCustomDataValue(i, 1, P.Seed + P.Age * 0.05f, false);
	}
	if (bAny || bSmoking) { Smoke->BatchUpdateInstancesTransforms(0, All, true, true, true); }
	bSmoking = bAny;
}

void UBakuTyres::MakeShade(const FVector2D& Axles)
{
	Shade = Pieces(MarkPaint, 1);
	auto Lay = [this](const FVector& At, float Long, float Wide, bool bAcross, float Dark)
	{
		// The paint is soft on its two long sides only. Laid along and across by turns, in many thin sheets of other sizes, it gets soft all round.
		const FVector Size = bAcross ? FVector(Wide, Long, 1.0) : FVector(Long, Wide, 1.0);
		Shade->SetCustomDataValue(Shade->AddInstance(FTransform(bAcross ? FRotator(0.0, 90.0, 0.0) : FRotator::ZeroRotator, At, Size / 100.0)), 0, Dark, false);
	};
	constexpr int32 Sheets = 16;
	for (int32 k = 0; k < Sheets; k++)
	{
		const float Out = float(k) / (Sheets - 1);
		Lay(FVector::ZeroVector, Axles.X + FMath::Lerp(20.0f, 230.0f, Out), Axles.Y + FMath::Lerp(-20.0f, 75.0f, Out), k % 2 == 1, 0.23f);
	}
	for (int32 i = 0; i < 4; i++)
	{
		const FVector At(Axles.X * (i < 2 ? 0.5 : -0.5), Axles.Y * (i % 2 ? 0.5 : -0.5), 0.1);
		for (int32 k = 0; k < 10; k++) { Lay(At, 30.0f + 11.0f * k, 40.0f + 6.0f * k, k % 2 == 1, 0.5f); }
	}
	Shade->MarkRenderStateDirty();
}

void UBakuTyres::MoveShade(const UChaosWheeledVehicleMovementComponent* Drive)
{
	FVector At[4];
	bool bDown = Drive->GetNumWheels() >= 4;
	for (int32 i = 0; bDown && i < 4; i++) { const FWheelStatus& Wheel = Drive->GetWheelState(i); bDown = Wheel.bInContact; At[i] = Wheel.ContactPoint; }
	if (bDown)
	{
		const FVector Along = (At[0] + At[1] - At[2] - At[3]) * 0.5, Over = (At[1] + At[3] - At[0] - At[2]) * 0.5;
		if (!Shade) { MakeShade(FVector2D(Along.Size(), Over.Size())); }
		const FVector Up = FVector::CrossProduct(Along, Over).GetSafeNormal();
		// Over the painted lines, which lie 3 cm above the road.
		Shade->SetWorldLocationAndRotation((At[0] + At[1] + At[2] + At[3]) * 0.25 + Up * 3.6, FRotationMatrix::MakeFromXZ(Along, Up).ToQuat());
	}
	if (Shade && Shade->IsVisible() != bDown) { Shade->SetVisibility(bDown); }
}

void UBakuTyres::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	const ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	UChaosWheeledVehicleMovementComponent* Drive = Car->GetChaosVehicleMovement();
	MoveShade(Drive);
	const USkeletalMeshComponent* Body = Car->GetMesh();
	const UBakuDriving* Hands = Car->GetDriving();
	const FVector Side = Body->GetRightVector(), Nose = Body->GetForwardVector(), Up = Body->GetUpVector();
	for (int32 i = 0; i < FMath::Min(4, Drive->GetNumWheels()); i++)
	{
		const FWheelStatus& Wheel = Drive->GetWheelState(i);
		if (!Wheel.bInContact) { bOn[i] = false; Slides[i] = 0.0f; continue; }
		const FVector Goes = Body->GetPhysicsLinearVelocityAtPoint(Wheel.ContactPoint) / 100.0;
		// The wheels in front are turned: what counts is how fast the tyre goes sideways against its own way.
		const FVector Way = i < 2 ? Nose.RotateAngleAxis(Drive->GetSteeringInput() * 38.0f, Up) : Nose;
		const float Across = FMath::Abs(FVector::DotProduct(Goes, FVector::CrossProduct(Up, Way))), Fast = Goes.Size();
		float Slip = FMath::GetMappedRangeValueClamped(FVector2f(2.0f, 6.5f), FVector2f(0.0f, 1.0f), Across);
		// A locked wheel behind, a full brake, and all the gas from a standstill.
		if (i >= 2 && Hands->IsHand()) { Slip = FMath::Max(Slip, FMath::GetMappedRangeValueClamped(FVector2f(2.0f, 9.0f), FVector2f(0.0f, 0.9f), Fast)); }
		if (Hands->BrakePressed() > 0.95f && FVector::DotProduct(Goes, Nose) > 1.0) { Slip = FMath::Max(Slip, FMath::GetMappedRangeValueClamped(FVector2f(6.0f, 16.0f), FVector2f(0.0f, 0.45f), Fast)); }
		if (Hands->GasPressed() > 0.95f && Hands->IsPushing()) { Slip = FMath::Max(Slip, FMath::GetMappedRangeValueClamped(FVector2f(0.6f, 6.0f), FVector2f(0.55f, 0.0f), Fast)); }
		Slides[i] = FMath::FInterpTo(Slides[i], Slip, Delta, 14.0f);
		if (Slides[i] > 0.12f) { Mark(i, Wheel.ContactPoint, Up, Slides[i]); } else { bOn[i] = false; }
		// A puff for every 0.6 m that a fast sliding tyre goes, a few a second when it nearly stands.
		Saved[i] += Slides[i] > 0.4f ? FMath::Max(Fast / 0.9f, 8.0f) * Slides[i] * Delta : 0.0f;
		const int32 New = FMath::Min(3, FMath::FloorToInt(Saved[i]));
		Saved[i] = New > 0 ? 0.0f : Saved[i];
		for (int32 k = 0; k < New; k++) { Blow(Wheel.ContactPoint - Goes * 100.0 * Delta * k / New, Goes * 100.0, Slides[i]); }
	}
	MovePuffs(Delta);
}
