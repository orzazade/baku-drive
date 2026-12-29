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
	constexpr double Run = 2200.0;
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
	if (Feet.IsEmpty()) { return false; }
	FCollisionQueryParams Rule(NAME_None, false, Car);
	FRandomStream Dice(7);
	const int32 Each = FMath::Min(40000, Feet.Num() * 200);
	int32 Holes = 0, Steep = 0, Taken = 0, Posts = 0;	// why not
	for (int32 i = 0; i < Each * 4; i++)
	{
		// Some things only stand where there is little room: then a shorter run has to do.
		const double Room = i < Each ? 1.0 : i < Each * 2 ? 0.7 : i < Each * 3 ? 0.5 : 0.3;
		// It brakes 12 m past the thing: a slow one still rolls 2 m and is half a car long, so 600 let a wall stand right there.
		const double Before = Run * Room, After = (1000.0 + 30.0 * Tries[Part].Speed) * Room + 250.0;	// the car stops with its nose, not with its middle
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
		TArray<double> Ground;
		for (double d = -Before; d <= After && bFree; d += 200.0)
		{
			// Not over the thing itself, that is what stands there.
			if (FMath::Abs(d) < 150.0) { Ground.Add(Foot.Z); continue; }
			FHitResult Hit;
			const FVector At = Foot + Way * d;
			bFree = GetWorld()->LineTraceSingleByChannel(Hit, At + FVector(0.0, 0.0, 300.0), At - FVector(0.0, 0.0, 300.0), ECC_Vehicle, Rule);
			Ground.Add(Hit.ImpactPoint.Z);
			Low = FMath::Min(Low, Hit.ImpactPoint.Z); High = FMath::Max(High, Hit.ImpactPoint.Z);
		}
		if (!bFree) { Holes++; continue; }
		// Planters stand in streets that climb: there a slope of one in twenty-five will do.
		if (High - Low > (Room > 0.9 ? 35.0 : 75.0)) { Steep++; continue; }
		// Whoever hits a bench at its end turns a little: more room to the sides behind it.
			const FCollisionShape Box = FCollisionShape::MakeBox(FVector(120.0, 120.0, 35.0)), Wide = FCollisionShape::MakeBox(FVector(120.0, 170.0, 35.0));
		int32 Nth = 0;
		for (double d = -Before; d <= After && bFree; d += 200.0)
		{
			const FVector Up(0.0, 0.0, 65.0 + (Room > 0.9 ? High : Ground[Nth]) - Foot.Z);
			Nth++;
			TArray<FOverlapResult> There;
			GetWorld()->OverlapMultiByChannel(There, Foot + Way * d + Up, Way.ToOrientationQuat(), ECC_Vehicle, d > 150.0 && Aside > 0.0 ? Wide : Box, Rule);
			for (const FOverlapResult& Other : There)
			{
				const ABakuCrowd* Crowd = Cast<ABakuCrowd>(Other.GetActor());
				if (Crowd && !Crowd->Copies->GetStaticMesh()) { continue; }	// a box near the car: asked for further down
				bFree &= FMath::Abs(d) < 150.0 && Crowd && Crowd->Copies->GetStaticMesh()->GetName().StartsWith(Name);
			}
		}
		// A low wall behind it, 30 cm are enough: under the boxes above and over a kerb. From spot to spot, for the ground may climb.
		Nth = 0;
		for (double d = -Before; d + 200.0 <= After && bFree; d += 200.0, Nth++)
		{
			if (d < 200.0) { continue; }
			// The ground is measured from above: on a low wall that is its top.
			bFree = FMath::Abs(Ground[Nth + 1] - Ground[Nth]) < 20.0;
			for (const double To : { -105.0, -50.0, 0.0, 50.0, 105.0 })
			{
				const FVector Over = Foot + Way * d + FVector(-Way.Y, Way.X, 0.0) * To;
				FHitResult Wall;
				bFree = bFree && !(GetWorld()->LineTraceSingleByChannel(Wall, FVector(Over.X, Over.Y, Ground[Nth] + 22.0), FVector(Over.X + Way.X * 200.0, Over.Y + Way.Y * 200.0, FMath::Max(Ground[Nth], Ground[Nth + 1]) + 22.0), ECC_Vehicle, Rule) && FMath::Abs(Wall.ImpactNormal.Z) < 0.5);
			}
		}
		if (!bFree) { Taken++; continue; }
		// The physics knows only the lamps and trees near the car.
		bFree = bFree && Car->GetBreaks()->Clear(Foot - Way * Before, Foot + Way * After, Aside > 0.0 ? 170.0 : 120.0, &Stood);
		if (!bFree) { Posts++; continue; }
		bTight = Room < 0.4;	// something stands 7 m behind it, further it need not come
		From = Foot - Way * Before; From.Z = (Room > 0.9 ? High : FMath::Max(Ground[0], Ground[1])) + 45.0;
		return true;
	}
	Text += FString::Printf(TEXT("%s: %d of them; %d tries without ground, %d too steep, %d with something in the way, %d with a post or a tree\n"), *Name, Feet.Num(), Holes, Steep, Taken, Posts);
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
	// In a tight place the free way behind the thing ends after some 8 m: what comes there is not what is asked.
	if (Past < (bTight ? 6.2 : 12.0) && Clock < 9.0f) { return; }
	// A moment for the pieces to come down.
	if (!bWaits) { bWaits = true; Waited = 0.0f; CrashesCame = Car->GetCrash()->Count; }
	Waited += Delta;
	Car->DoThrottle(0.0f);
	// The brake becomes the way back once the car stands.
	if (Waited < 2.5f) { if (Now > 1.5f) { Car->DoBrake(1.0f); } else { Car->DoBrakeStop(); } return; }
	bWaits = false;
	const int32 Crashes = CrashesCame - CrashesThen, Broken = Car->GetBreaks()->Count - BrokenThen;
	// The very thing it aimed at is gone, drawn and solid, and one heard it.
	const bool bGone = !Car->GetBreaks()->Stands(Try.Name, Stood) && Car->GetBreaks()->Tied(Stood) == 0, bHeard = BakuSounds::Played > SoundsThen;
	const bool bGood = Broken >= 1 && bGone && bHeard && Crashes == 0 && Past >= (bTight ? 6.0 : 11.0) && Slowest > Top * Try.Keeps * 0.93f && Slowest < Top * 1.01f;
	Good += bGood ? 1 : 0;
	Text += FString::Printf(TEXT("%s%s at %.0f km/h: %d broke (last %s), %s, %d crashes, %.0f km/h left, %s, came %.0f m past it, at x %.1f y %.1f towards %.2f %.2f: %s\n"), Try.Name, Try.Aside > 0.0f ? TEXT(" at its end") : TEXT(""), Top * 3.6f, Broken, *Car->GetBreaks()->Last,
		bGone ? TEXT("it is gone") : TEXT("IT STILL STANDS"), Crashes, Slowest * 3.6f, bHeard ? TEXT("heard") : TEXT("NO SOUND"), Past, Foot.X / 100.0, -Foot.Y / 100.0, Way.X, -Way.Y, bGood ? TEXT("good") : *(TEXT("BAD, every half second:") + Trail));
	Next();
}
