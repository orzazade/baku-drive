#include "BakuHandlingTester.h"
#include "BakuChase.h"
#include "BakuDrive.h"
#include "BakuDrivePawn.h"
#include "BakuDriving.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "HAL/PlatformMisc.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "UnrealClient.h"

namespace
{
	constexpr float Speeds[4] = { 30.0f, 50.0f, 80.0f, 120.0f };
	constexpr float Least[4] = { 80.0f, 80.0f, 62.0f, 45.0f };	// degrees the way of the car comes round in the first second of a held key. 57, 45 and 36 were still hard to turn for a player
	constexpr int32 Parts = 14;		// from 0 to 100 and back to 0, hold and tap at each speed, backwards with a key, a drift at 50 and at 80, everything at once, then the hill
	constexpr int32 Back = 9;
	const FVector Square(0.0, 0.0, 60000.0);
}

UBakuHandlingTester::UBakuHandlingTester()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UBakuHandlingTester::BeginPlay()
{
	Super::BeginPlay();
	UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
	auto Slab = [&](const FVector& At, const FRotator& Turn)
	{
		AStaticMeshActor* Floor = GetWorld()->SpawnActor<AStaticMeshActor>(At, Turn);
		Floor->SetMobility(EComponentMobility::Movable);
		Floor->GetStaticMeshComponent()->SetStaticMesh(Cube);
		Floor->SetActorScale3D(FVector(1500.0, 1500.0, 1.0));
	};
	Slab(Square, FRotator::ZeroRotator);
	Slab(Square + FVector(0.0, 0.0, 60000.0), FRotator(7.0, 0.0, 0.0));	// a street of 12%
	Next();
}

void UBakuHandlingTester::Next()
{
	Part++;
	Clock = 0.0f; WorstSlide = 0.0f; SideSum = 0.0f; SideCount = 0; Settled = -1.0f; bSpun = false; First = -1.0f; Rate = 0.0f;
	if (Part >= Parts) { Finish(); return; }
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	const bool bHill = Part == Parts - 1, bAll = Part == Parts - 2;
	const bool bDrift = Part == Parts - 4 || Part == Parts - 3;
	Speed = Part == 0 || Part == Back || bHill || bAll ? 0.0f : bDrift ? (Part == Parts - 4 ? 50.0f : 80.0f) / 3.6f : Speeds[(Part - 1) / 2] / 3.6f;
	OutAfter = -1.0f; SpeedAfter = 0.0f; Came = 0.0f;
	Car->DoHandbrakeStop(); Car->DoThrottle(0.0f); Car->DoBrakeStop(); Car->DoSteering(0.0f);
	const FRotator Turn(bHill ? 7.0 : 0.0, 0.0, 0.0);
	Car->SetActorTransform(FTransform(Turn, Square + FVector(bHill ? 0.0 : -60000.0, 0.0, bHill ? 60085.0 : 75.0)), false, nullptr, ETeleportType::TeleportPhysics);
	Car->GetMesh()->SetPhysicsLinearVelocity(FVector::ZeroVector);
	Car->GetMesh()->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
}

void UBakuHandlingTester::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	if (Part >= Parts) { return; }
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	USkeletalMeshComponent* Body = Car->GetMesh();
	Clock += Delta;
	const FVector Local = Body->GetComponentTransform().InverseTransformVectorNoScale(Body->GetPhysicsLinearVelocity()) / 100.0;
	const float Ahead = Local.X, Turning = Body->GetPhysicsAngularVelocityInDegrees().Z;
	constexpr float Settle = 1.5f;	// it stands or rolls first
	if (Clock < Settle) { return; }
	const float Time = Clock - Settle;

	if (Part == 0)
	{
		if (First < 0.0f)
		{
			Car->DoThrottle(1.0f);
			if (Ahead * 3.6f >= 100.0f || Time > 25.0f)
			{
				First = Time; Start = Car->GetActorLocation();
				Text += FString::Printf(TEXT("0 to 100 km/h in %.1f s, %.1f m off its line; "), Time, FMath::Abs(Start.Y) / 100.0);
				Car->DoThrottle(0.0f);
			}
			return;
		}
		Car->DoBrake(1.0f);
		if (Ahead > 0.5f && Time < First + 12.0f) { return; }
		Text += FString::Printf(TEXT("100 to 0 in %.0f m\n"), FVector::Dist2D(Start, Car->GetActorLocation()) / 100.0);
		Next();
		return;
	}
	if (Part == Parts - 1)
	{
		// Feet off on a hill, for five seconds.
		if (First < 0.0f) { First = Time; Start = Car->GetActorLocation(); }
		if (Time < 5.0f) { return; }
		const float Rolled = FVector::Dist(Start, Car->GetActorLocation()) / 100.0f;
		Text += FString::Printf(TEXT("feet off on a street of 12%%: rolls %.1f m in 5 s\n"), Rolled);
		bGood &= Rolled < 0.7f;
		Next();
		return;
	}

	if (Part == Back)
	{
		// Backwards for three seconds, then the key too: it must come round without being pushed out of the bend.
		Car->DoBrake(1.0f);
		Car->DoSteering(Time < 3.0f ? 0.0f : 1.0f);
		if (Time < 3.0f) { Rate = Body->GetComponentRotation().Yaw; SpeedAfter = -Ahead * 3.6f; return; }
		WorstSlide = FMath::Max(WorstSlide, FMath::RadiansToDegrees(FMath::Atan2(FMath::Abs(Local.Y), FMath::Max(FMath::Abs(Local.X), 0.5))));
		if (Time < 4.0f) { return; }
		const float Came1 = FMath::FindDeltaAngleDegrees(Rate, float(Body->GetComponentRotation().Yaw));
		Text += FString::Printf(TEXT("backwards at %.0f km/h, the key turns it %.0f degrees in a second, slides up to %.0f degrees\n"), SpeedAfter, Came1, WorstSlide);
		bGood &= SpeedAfter > 15.0f && Came1 < -30.0f;	// at 68 km/h backwards a held key throws the nose round, as in a real car
		Next();
		return;
	}

	if (Part == Parts - 2)
	{
		// What a beginner does: full gas from a stand, and after two seconds the steering key too, then the other one.
		Car->DoThrottle(1.0f);
		Car->DoSteering(Time < 2.0f ? 0.0f : Time < 5.0f ? 1.0f : Time < 8.0f ? -1.0f : 0.0f);
		if (Ahead > 3.0f || Local.X < -1.0f) { WorstSlide = FMath::Max(WorstSlide, FMath::RadiansToDegrees(FMath::Atan2(FMath::Abs(Local.Y), Local.X))); }
		bSpun |= WorstSlide > 80.0f;
		if (Time < 10.0f) { return; }
		Text += FString::Printf(TEXT("full gas, then left and right as well: slides up to %.0f degrees%s, at the end %.0f km/h\n"), WorstSlide, bSpun ? TEXT(", SPINS") : TEXT(""), Ahead * 3.6f);
		bGood &= !bSpun && WorstSlide < 20.0f;
		Next();
		return;
	}

	// Up to speed, straight, then the key.
	if (First < 0.0f)
	{
		if (Time < Delta * 1.5f) { Body->SetPhysicsLinearVelocity(Body->GetForwardVector() * Speed * 100.0); Start = Car->GetActorLocation(); }
		if (Ahead < Speed) { Car->DoThrottle(1.0f); } else { Car->DoThrottle(0.0f); }
		if (Time < 2.0f || Ahead < Speed * 0.97f) { if (Time < 12.0f) { return; } }
		First = Time;
		Rate = Body->GetComponentRotation().Yaw;
		WayThen = Body->GetPhysicsLinearVelocity().Rotation().Yaw; Leans = 0.0f;
	}
	const float Round = FMath::Abs(FMath::FindDeltaAngleDegrees(WayThen, float(Body->GetPhysicsLinearVelocity().Rotation().Yaw)));
	Leans = FMath::Max(Leans, FMath::Abs(float(Body->GetComponentRotation().Roll)));
	const float Held = Time - First;
	if (Part == Parts - 4 || Part == Parts - 3)
	{
		// Space, the steering key and the gas together for 1.5 s, then only the gas.
		const float Slide = FMath::RadiansToDegrees(FMath::Atan2(FMath::Abs(Local.Y), Local.X));
		Car->DoThrottle(1.0f);
		if (Held < 1.5f)
		{
			Car->DoSteering(1.0f); Car->DoHandbrakeStart();
			WorstSlide = FMath::Max(WorstSlide, Slide);
			if (OutAfter < 0.0f && Slide > 25.0f) { OutAfter = Held; }
			SpeedAfter = Local.Size2D() * 3.6f;
			WayCame = Round;
			// With -BakuShots=<folder> a few pictures of the drift: smoke, marks, camera.
			FString Shots;
			const int32 Which = FMath::FloorToInt(Held / 0.4f);
			if (Which != Shot && FParse::Value(FCommandLine::Get(), TEXT("BakuShots="), Shots)) { Shot = Which; FScreenshotRequest::RequestScreenshot(Shots / FString::Printf(TEXT("drift%.0f_%d.png"), Speed * 3.6f, Which), false, false); }
			Came = FMath::Abs(FMath::FindDeltaAngleDegrees(Rate, float(Body->GetComponentRotation().Yaw)));
			return;
		}
		Car->DoSteering(0.0f); Car->DoHandbrakeStop();
		WorstSlide = FMath::Max(WorstSlide, Slide);
		if (Settled < 0.0f && Slide < 5.0f && FMath::Abs(Turning) < 8.0f) { Settled = Held - 1.5f; }
		if (Held < 4.0f) { return; }
		Text += FString::Printf(TEXT("%.0f km/h, Space and the key for 1.5 s: the tail is out after %.1f s, up to %.0f degrees, the nose came round %.0f degrees and the way %.0f, %.0f km/h left, straight again after %.1f s\n"),
			Speed * 3.6f, OutAfter < 0.0f ? 9.9f : OutAfter, WorstSlide, Came, WayCame, SpeedAfter, Settled < 0.0f ? 9.9f : Settled);
		// Space is there to come round: the nose and the way, without a spin, and it goes straight on at once afterwards.
		bGood &= WorstSlide < 65.0f && Came > 100.0f && WayCame > 85.0f && Settled >= 0.0f && Settled < 1.2f;
		Next();
		return;
	}
	const bool bTap = (Part - 1) % 2 == 1;
	Car->DoThrottle(Ahead < Speed ? 1.0f : 0.0f);
	WorstSlide = FMath::Max(WorstSlide, FMath::RadiansToDegrees(FMath::Atan2(FMath::Abs(Local.Y), FMath::Max(Local.X, 0.5))));
	if (Local.X < 0.0) { bSpun = true; }
	if (bTap)
	{
		Car->DoSteering(Held < 0.15f ? 1.0f : 0.0f);
		if (Held < 1.8f) { return; }
		const float Changed = FMath::FindDeltaAngleDegrees(Rate, float(Body->GetComponentRotation().Yaw));
		Text += FString::Printf(TEXT("a tap of 0.15 s turns it %.1f degrees%s\n"), Changed, FMath::Abs(Turning) > 1.0f ? TEXT(", and it still turns") : TEXT(""));
		bGood &= FMath::IsWithin(Changed, 0.3f, 16.0f) && FMath::Abs(Turning) < 1.0f;
		Next();
		return;
	}
	if (Held < 2.5f)
	{
		Car->DoSteering(1.0f);
		if (Held <= 1.0f) { InOne = FMath::Abs(FMath::FindDeltaAngleDegrees(Rate, float(Body->GetComponentRotation().Yaw))); WayInOne = Round; }
		if (Held <= 2.5f) { WayCame = Round; SpeedAfter = Ahead * 3.6f; }
		if (Held > 1.5f) { SideSum += FMath::Abs(FMath::DegreesToRadians(Turning) * Ahead); SideCount++; }
		if (Held > 2.4f) { SideSum += 0.0f; }
		return;
	}
	Car->DoSteering(0.0f);
	const float Peak = SideCount ? SideSum / SideCount : 0.0f;
	if (Settled < 0.0f && FMath::Abs(Turning) < 3.0f) { Settled = Held - 2.5f; }
	if (Held < 5.0f) { return; }
	Text += FString::Printf(TEXT("%.0f km/h, the key turns it %.0f degrees in the first second and its way %.0f, the way %.0f in 2.5 s with %.0f km/h left, it pulls %.2f g to the side, leans %.0f, slides up to %.0f degrees%s, straight again after %.1f s; "),
		Speed * 3.6f, InOne, WayInOne, WayCame, SpeedAfter, Peak / 9.81f, Leans, WorstSlide, bSpun ? TEXT(", SPINS") : TEXT(""), Settled < 0.0f ? 9.9f : Settled);
	bGood &= !bSpun && WorstSlide < 14.0f && Settled >= 0.0f && Settled < 1.0f && Peak > 0.40f * 9.81f && WayInOne > Least[(Part - 1) / 2] && Leans < 9.0f;
	Next();
}

void UBakuHandlingTester::Finish()
{
	const UBakuChase* Eye = CastChecked<ABakuDrivePawn>(GetOwner())->GetChase();
	Text += FString::Printf(TEXT("camera %.1f m from the car, which fills %.0f%% of the width\n"), Eye->Distance, Eye->Share * 100.0f);
	Text += bGood ? TEXT("HANDLING OK\n") : TEXT("HANDLING FAILED\n");
	UE_LOG(LogBakuDrive, Display, TEXT("%s"), *Text);
	FString Report;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuReport="), Report)) { FFileHelper::SaveStringToFile(Text, *Report); }
	FPlatformMisc::RequestExit(false);
}
