#include "BakuBreakTester.h"
#include "BakuBits.h"
#include "BakuBreak.h"
#include "BakuChase.h"
#include "BakuCrash.h"
#include "BakuCrowd.h"
#include "BakuDrive.h"
#include "BakuDrivePawn.h"
#include "BakuSounds.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/OverlapResult.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "HAL/PlatformMisc.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "UnrealClient.h"

namespace
{
	/** Speed in km/h, the least part of it that must be left, and how far from the middle of the thing the car hits it: 0 the middle, 0.85 near its end. */
	struct FTry { const TCHAR* Name; float Speed; float Keeps; float Aside; };
	const FTry Tries[] = { { TEXT("LampTwin"), 70.0f, 0.80f, 0.0f }, { TEXT("LampRoad"), 100.0f, 0.80f, 0.0f }, { TEXT("PoleWood"), 60.0f, 0.75f, 0.0f }, { TEXT("OliveA"), 60.0f, 0.70f, 0.0f }, { TEXT("PlaneA"), 80.0f, 0.60f, 0.0f }, { TEXT("EldarPineC"), 50.0f, 0.65f, 0.0f },
		{ TEXT("Bench"), 60.0f, 0.80f, 0.0f }, { TEXT("Bench"), 50.0f, 0.80f, 0.85f }, { TEXT("YardBench"), 40.0f, 0.75f, 0.9f }, { TEXT("LightBox"), 60.0f, 0.75f, 0.9f }, { TEXT("PlanterStone"), 60.0f, 0.65f, 0.85f },
		{ TEXT("LightPost"), 60.0f, 0.80f, 0.0f }, { TEXT("SignStop"), 50.0f, 0.85f, 0.0f }, { TEXT("HedgePiece"), 50.0f, 0.80f, 0.0f }, { TEXT("MulberryA"), 20.0f, 0.55f, 0.0f } };
	constexpr double Before = 2200.0;
}

UBakuBreakTester::UBakuBreakTester()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
}

bool UBakuBreakTester::Place(const FString& Name)
{
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	const TArray<FTransform> Feet = Car->GetBreaks()->Find(Name);
	const FVector2D Half = Car->GetBreaks()->Half(Name);
	const double Aside = Tries[Part].Aside;
	// The faster it comes, the further it rolls on: 12 m behind the thing at 20 km/h, 30 m at 80.
	const double After = 600.0 + 30.0 * Tries[Part].Speed;
	if (Feet.IsEmpty()) { return false; }
	FCollisionQueryParams Rule(NAME_None, false, Car);
	FRandomStream Dice(7);
	for (int32 i = 0; i < FMath::Min(40000, Feet.Num() * 8); i++)
	{
		const FTransform& One = Feet[Dice.RandRange(0, Feet.Num() - 1)];
		Foot = Stood = One.GetLocation();
		// Of the poles only one with wires is worth a try: they must go with it.
		const bool bPole = Name.StartsWith(TEXT("Pole"));
		if (bPole && Car->GetBreaks()->Tied(Foot) == 0) { continue; }
		Way = FRotator(0.0f, Dice.FRandRange(0.0f, 360.0f), 0.0f).Vector();
		if (Aside > 0.0)
		{
			// Across its long side, near the end, with only half the nose on it.
			const bool bX = Half.X >= Half.Y;
			const FVector Long = One.GetUnitAxis(bX ? EAxis::X : EAxis::Y).GetSafeNormal2D();
			Foot += Long * (bX ? Half.X * One.GetScale3D().X : Half.Y * One.GetScale3D().Y) * Aside + Long * 60.0;
			Way = FVector(-Long.Y, Long.X, 0.0) * (Dice.FRand() < 0.5f ? 1.0 : -1.0);
		}
		// Flat ground from the start to well behind it, and nothing else in the way but the thing itself.
		bool bFree = true;
		double Low = 1e9, High = -1e9;
		for (double d = -Before; d <= After && bFree; d += 200.0)
		{
			// Not over the thing itself, that is what stands there.
			if (FMath::Abs(d) < 150.0) { continue; }
			FHitResult Hit;
			const FVector At = Foot + Way * d;
			bFree = GetWorld()->LineTraceSingleByChannel(Hit, At + FVector(0.0, 0.0, 300.0), At - FVector(0.0, 0.0, 300.0), ECC_Vehicle, Rule);
			Low = FMath::Min(Low, Hit.ImpactPoint.Z); High = FMath::Max(High, Hit.ImpactPoint.Z);
		}
		if (!bFree || High - Low > 35.0) { continue; }
		const FCollisionShape Box = FCollisionShape::MakeBox(FVector(120.0, 120.0, 35.0));
		const FVector Up(0.0, 0.0, 65.0 + High - Foot.Z);
		for (double d = -Before; d <= After && bFree; d += 200.0)
		{
			TArray<FOverlapResult> There;
			GetWorld()->OverlapMultiByChannel(There, Foot + Way * d + Up, Way.ToOrientationQuat(), ECC_Vehicle, Box, Rule);
			for (const FOverlapResult& Other : There)
			{
				const ABakuCrowd* Crowd = Cast<ABakuCrowd>(Other.GetActor());
				bFree &= FMath::Abs(d) < 150.0 && Crowd && Crowd->Copies->GetStaticMesh()->GetName().StartsWith(Name);
			}
		}
		if (!bFree) { continue; }
		From = Foot - Way * Before; From.Z = High + 45.0;
		return true;
	}
	return false;
}

void UBakuBreakTester::Next()
{
	Part++;
	Clock = 0.0f; Shot = 0; bStarted = false; Trail.Reset(); Slowest = 1e9f; Top = 0.0f;
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	Car->DoThrottle(0.0f); Car->DoSteering(0.0f); Car->DoBrakeStop(); Car->DoHandbrakeStop();
	if (Part >= int32(UE_ARRAY_COUNT(Tries)))
	{
		const UBakuBreak* Breaks = Car->GetBreaks();
		const int32 Lost = Breaks->Lost();
		Text += FString::Printf(TEXT("%d of %d gave way, %d things in the city can break, %d shapes are cut into pieces, %d pieces lie about, %d of them in the air or under the ground, %d bits flew, the slowest break took %.1f ms\n"),
			Good, Part, Breaks->Breakable, Breaks->Cut, Breaks->Flying(), Lost, Car->GetBits()->Thrown, Breaks->Slowest);
		Text += Good == Part && Lost == 0 && Breaks->Cut > 50 && Breaks->Slowest < 25.0f ? TEXT("BREAK OK\n") : TEXT("BREAK FAILED\n");
		FString Report;
		if (FParse::Value(FCommandLine::Get(), TEXT("BakuReport="), Report)) { FFileHelper::SaveStringToFile(Text, *Report); }
		UE_LOG(LogBakuDrive, Display, TEXT("%s"), *Text);
		FPlatformMisc::RequestExit(false);
		return;
	}
	bPlaced = Place(Tries[Part].Name);
	if (!bPlaced) { Text += FString::Printf(TEXT("%s: no free place to drive into one\n"), Tries[Part].Name); return; }
	Car->SetActorTransform(FTransform(Way.Rotation(), From), false, nullptr, ETeleportType::TeleportPhysics);
	Car->GetMesh()->SetPhysicsLinearVelocity(FVector::ZeroVector);
	Car->GetMesh()->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
	Car->GetChase()->Jump();
}

void UBakuBreakTester::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	if (Part < 0) { FParse::Value(FCommandLine::Get(), TEXT("BakuShots="), Shots); Clock += Delta; if (Clock > 2.0f) { Next(); } return; }
	if (Part >= int32(UE_ARRAY_COUNT(Tries))) { return; }
	if (!bPlaced) { Next(); return; }
	Clock += Delta;
	const FTry& Try = Tries[Part];
	const float Speed = Try.Speed / 3.6f;
	USkeletalMeshComponent* Body = Car->GetMesh();
	if (Clock < 1.0f) { return; }
	if (!bStarted)
	{
		bStarted = true; Clock = 1.0f;
		CrashesThen = Car->GetCrash()->Count; BrokenThen = Car->GetBreaks()->Count; SoundsThen = BakuSounds::Played;
		Body->SetPhysicsLinearVelocity(Way * Speed * 100.0);
	}
	// A little gas, as a driver would. The thing stands 22 m on.
	const FVector At = Car->GetActorLocation();
	const double Past = FVector::DotProduct(At - Foot, Way) / 100.0;
	const float Now = Body->GetPhysicsLinearVelocity().Size2D() / 100.0f;
	Car->DoThrottle(Now < Speed ? 1.0f : 0.0f);
	// Held at its speed until 5 m before it, so the wheels turn as they should.
	if (Past < -5.0) { const FVector Goes = Body->GetPhysicsLinearVelocity(); Body->SetPhysicsLinearVelocity(FVector(Way.X * Speed * 100.0, Way.Y * Speed * 100.0, Goes.Z)); Top = Now; }
	else if (Past < 4.0) { Slowest = FMath::Min(Slowest, Now); }
	if (!Shots.IsEmpty() && Shot < 4 && Past > (Shot == 0 ? -4.0 : Shot == 1 ? 0.5 : Shot == 2 ? 5.0 : 11.0))
	{
		FScreenshotRequest::RequestScreenshot(Shots / FString::Printf(TEXT("%d_%s_%d.png"), Part + 1, Try.Name, Shot), false, false);
		Shot++;
	}
	if (int32(Clock * 2.0f) != int32((Clock - Delta) * 2.0f)) { Trail += FString::Printf(TEXT(" %.0f m %.0f km/h;"), Past, Now * 3.6f); }
	if (Past < 12.0 && Clock < 9.0f) { return; }
	// A moment for the pieces to come down.
	if (!bWaits) { bWaits = true; Waited = 0.0f; }
	Waited += Delta;
	Car->DoThrottle(0.0f);
	// The brake becomes the way back once the car stands.
	if (Waited < 2.5f) { if (Now > 1.5f) { Car->DoBrake(1.0f); } else { Car->DoBrakeStop(); } return; }
	bWaits = false;
	const int32 Crashes = Car->GetCrash()->Count - CrashesThen, Broken = Car->GetBreaks()->Count - BrokenThen;
	// The very thing it aimed at is gone, drawn and solid, and one heard it.
	const bool bGone = !Car->GetBreaks()->Stands(Try.Name, Stood) && Car->GetBreaks()->Tied(Stood) == 0, bHeard = BakuSounds::Played > SoundsThen;
	const bool bGood = Broken >= 1 && bGone && bHeard && Crashes == 0 && Past >= 11.0 && Slowest > Top * Try.Keeps * 0.93f && Slowest < Top * 1.01f;
	Good += bGood ? 1 : 0;
	Text += FString::Printf(TEXT("%s%s at %.0f km/h: %d broke (last %s), %s, %d crashes, %.0f km/h left, %s, came %.0f m past it: %s\n"), Try.Name, Try.Aside > 0.0f ? TEXT(" at its end") : TEXT(""), Top * 3.6f, Broken, *Car->GetBreaks()->Last,
		bGone ? TEXT("it is gone") : TEXT("IT STILL STANDS"), Crashes, Slowest * 3.6f, bHeard ? TEXT("heard") : TEXT("NO SOUND"), Past, bGood ? TEXT("good") : *(TEXT("BAD, every half second:") + Trail));
	Next();
}
