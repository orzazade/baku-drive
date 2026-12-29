#include "BakuVault.h"
#include "BakuMetroApart.h"
#include "BakuDrive.h"
#include "BakuWalker.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"

namespace
{
	constexpr double Reach = 360.0;						// cm: from so far Epic's moves begin at a run
	constexpr double Low = 45.0, Tall = 260.0;			// what is lower he steps over, what is higher he cannot get hold of
	constexpr double Broad = 45.0;						// so much edge he needs to each side
	constexpr float Thick = 58.0f;						// what is no deeper he goes over
	constexpr double Deepest = 220.0;					// further on it is no wall to jump over but a place to stand on
}

UBakuVault::UBakuVault()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PrePhysics;
}

void UBakuVault::EndPlay(const EEndPlayReason::Type Reason)
{
	Unmark();
	Super::EndPlay(Reason);
}

bool UBakuVault::Look(const FVector& Feet, const FVector& Way, FFound& Found) const
{
	const UWorld* World = GetWorld();
	const FCollisionQueryParams Rule(NAME_None, false, GetOwner());
	const FCollisionResponseParams Meets = UBakuMetroApart::Meets(this);
	const auto Hits = [&](const FVector& A, const FVector& B, FHitResult& Hit) { return World->LineTraceSingleByChannel(Hit, A, B, ECC_Visibility, Rule, Meets) && Hit.Component.IsValid(); };
	// The lowest thing in his way with an upright side, then where it ends above.
	FHitResult Side;
	if (!Hits(Feet + FVector(0.0, 0.0, Low), Feet + FVector(0.0, 0.0, Low) + Way * Reach, Side) || FMath::Abs(Side.ImpactNormal.Z) > 0.45) { return false; }
	const FVector Out = Side.ImpactNormal.GetSafeNormal2D();
	if ((Out | Way) > -0.6 || Side.Distance < 12.0) { return false; }
	const double Off = Side.Distance;
	double Free = 0.0;
	for (double High = Low + 20.0; High <= Tall + 25.0; High += 20.0)
	{
		FHitResult More;
		if (!Hits(Feet + FVector(0.0, 0.0, High), Feet + FVector(0.0, 0.0, High) + Way * (Off + 45.0), More)) { Free = High; break; }
	}
	if (Free == 0.0) { return false; }
	const auto Top = [&](const FVector& At, double Drop, double& Z) { FHitResult Hit; if (!Hits(FVector(At.X, At.Y, Feet.Z + Free + 5.0), FVector(At.X, At.Y, Feet.Z + Free - Drop), Hit) || Hit.bStartPenetrating || Hit.ImpactNormal.Z < 0.75) { return false; } Z = Hit.ImpactPoint.Z; return true; };
	const FVector Foot = Side.ImpactPoint, Along(-Out.Y, Out.X, 0.0);
	double Z = 0.0;
	if (!Top(Foot - Out * 12.0, 60.0, Z) || Z - Feet.Z < Low || Z - Feet.Z > Tall) { return false; }
	// The edge has to go on to both sides: a lamp post is no wall.
	for (const double To : { -Broad, Broad })
	{
		double Beside = 0.0;
		if (!Top(Foot - Out * 14.0 + Along * To, 60.0, Beside) || FMath::Abs(Beside - Z) > 14.0) { return false; }
	}
	// Room for him over it.
	if (World->SweepTestByChannel(FVector(Foot.X, Foot.Y, Z + 62.0), FVector(Foot.X, Foot.Y, Z + 62.0) - Out * 40.0, FQuat::Identity, ECC_Visibility, FCollisionShape::MakeSphere(28.0f), Rule, Meets)) { return false; }
	Found.Edge = FVector(Foot.X, Foot.Y, Z); Found.Out = Out; Found.High = float(Z - Feet.Z); Found.Deep = 0.0f; Found.What = Side.Component;
	for (double Deep = 20.0; Deep <= Deepest; Deep += 12.0)
	{
		double There = 0.0;
		if (!Top(Foot - Out * Deep, Free - (Z - Feet.Z) + 28.0, There)) { Found.Deep = float(Deep - 6.0); break; }
	}
	if (Found.Deep <= 0.0f || Found.Deep > Thick) { return true; }
	// Room for him behind it, and a ground to stand on: a low wall may have a house right behind it, and both are one piece of the city, which he goes through while he is over it.
	const FVector Lands = Foot - Out * (Found.Deep + 75.0);
	FHitResult Ground;
	return !World->SweepTestByChannel(FVector(Foot.X, Foot.Y, Z + 62.0), FVector(Lands.X, Lands.Y, Z + 62.0) - Out * 20.0, FQuat::Identity, ECC_Visibility, FCollisionShape::MakeSphere(28.0f), Rule, Meets)
		&& Hits(FVector(Lands.X, Lands.Y, Z + 20.0), FVector(Lands.X, Lands.Y, Feet.Z - 250.0), Ground) && Ground.ImpactNormal.Z > 0.7
		&& !World->OverlapBlockingTestByChannel(Ground.ImpactPoint + FVector(0.0, 0.0, 102.0), FQuat::Identity, ECC_Visibility, FCollisionShape::MakeCapsule(30.0f, 88.0f), Rule, Meets);
}

void UBakuVault::Unmark()
{
	if (Block) { Block->Destroy(); Block = nullptr; }
}

void UBakuVault::Mark(const FFound& Found)
{
	Unmark();
	static UClass* Epics = LoadClass<AActor>(nullptr, TEXT("/Game/Levels/LevelPrototyping/LevelBlock_Traversable.LevelBlock_Traversable_C"));
	if (!Epics) { return; }
	// Its near upper edge on the edge of the wall. Epic's block is a cube of a metre that grows from its lower corner.
	const double Deep = Found.Deep > 0.0f ? Found.Deep : 400.0;
	const FQuat Turn = (-Found.Out).ToOrientationQuat();
	const FVector Size(Deep, 2.0 * Broad + 60.0, FMath::Max(Found.High, 50.0f));
	const FVector Corner = Found.Edge + Turn.RotateVector(FVector(0.0, -Size.Y * 0.5, -Size.Z));	// the corner it grows from
	FActorSpawnParameters How; How.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn; How.ObjectFlags |= RF_Transient;
	Block = GetWorld()->SpawnActor<AActor>(Epics, FTransform(Turn, Corner, Size / 100.0), How);
	if (!Block) { return; }
	Block->SetActorHiddenInGame(true);
	TArray<UPrimitiveComponent*> Parts; Block->GetComponents(Parts);
	for (UPrimitiveComponent* Part : Parts)
	{
		Part->SetCastShadow(false); Part->SetVisibility(false);
		Part->SetCollisionResponseToAllChannels(ECR_Ignore); Part->SetCollisionResponseToChannel(ECC_GameTraceChannel1, ECR_Block);	// Epic's "Traversable", and nothing else
	}
}

void UBakuVault::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	ABakuWalker* Man = Cast<ABakuWalker>(GetOwner());
	if (!Man || !Man->IsEpics()) { return; }
	UCapsuleComponent* Body = Man->GetCapsuleComponent();
	UCharacterMovementComponent* Legs = Man->GetCharacterMovement();
	// Epic lets him fly while he goes over: then what he goes over is no wall to his body.
	const bool bFlies = Legs->MovementMode == MOVE_Flying;
	if (bFlies != bOver)
	{
		bOver = bFlies;
		if (bFlies) { Under = Last.What; Done++; }
		if (UPrimitiveComponent* What = Under.Get()) { Body->IgnoreComponentWhenMoving(What, bFlies); }
		if (!bFlies) { Under = nullptr; }
	}
	if (bFlies || (Next -= Delta) > 0.0f) { return; }
	Next = 0.06f;
	const FVector Way = (Legs->GetCurrentAcceleration().SizeSquared2D() > 100.0 ? Legs->GetCurrentAcceleration() : Man->GetVelocity().SizeSquared2D() > 2500.0 ? Man->GetVelocity() : Man->GetActorForwardVector()).GetSafeNormal2D();
	FFound Found;
	if (!Legs->IsMovingOnGround() || !Look(Man->GetActorLocation() - FVector(0.0, 0.0, Body->GetScaledCapsuleHalfHeight()), Way, Found)) { if (Legs->IsMovingOnGround()) { Unmark(); Last = {}; } return; }
	// What is deeper than this he would have to climb on, and there Epic's table names no animation ("MontageSelectionFailed", 28 Dec 2026, cause not found): he jumps as everywhere else.
	if (Found.Deep <= 0.0f || Found.Deep > Thick) { Unmark(); Last = {}; return; }
	if (Block && Last.What == Found.What && FVector::Dist(Last.Edge, Found.Edge) < 25.0 && (Last.Out | Found.Out) > 0.98 && FMath::Abs(Last.Deep - Found.Deep) < 15.0f) { return; }
	Last = Found;
	UE_LOG(LogBakuDrive, Verbose, TEXT("Climbing: %.0f cm high and %.0f deep before him"), Found.High, Found.Deep);
	Mark(Found);
}
