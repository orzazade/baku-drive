#include "BakuRobotDriver.h"
#include "BakuDrive.h"
#include "BakuChase.h"
#include "BakuCrash.h"
#include "BakuDrivePawn.h"
#include "BakuRuns.h"
#include "BakuDriving.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/OverlapResult.h"
#include "Engine/World.h"
#include "HAL/PlatformMisc.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "UnrealClient.h"

namespace
{
	float CitySpeed = 14.0f;	// 50 km/h, or -BakuSpeed= in km/h
	constexpr float SideGrip = 3.0f;	// m/s2 in bends: a calm driver
	constexpr float SoftBrake = 3.0f;	// m/s2
}

UBakuRobotDriver::UBakuRobotDriver()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UBakuRobotDriver::BeginPlay()
{
	Super::BeginPlay();
	FParse::Value(FCommandLine::Get(), TEXT("BakuShots="), ShotFolder);
	bHuman = FParse::Param(FCommandLine::Get(), TEXT("BakuHuman"));
	FParse::Value(FCommandLine::Get(), TEXT("BakuLate="), Late);
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuSpeed="), CitySpeed)) { CitySpeed /= 3.6f; }

	FString Text;
	TSharedPtr<FJsonObject> City;
	if (!FFileHelper::LoadFileToString(Text, *BakuFile(TEXT("city.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), City))
	{
		Finish(TEXT("cannot read City/city.json"));
		return;
	}
	// Another ride than the first one: -BakuWay=north_drive
	FString Ride = TEXT("first_drive");
	const bool bElsewhere = FParse::Value(FCommandLine::Get(), TEXT("BakuWay="), Ride);
	const TArray<TSharedPtr<FJsonValue>>* Points = nullptr;
	// One of his father's ways: -BakuWay=run:<id> with -BakuRuns=<file>. It begins a little before the start, to roll over it.
	FString Which, From;
	TArray<TSharedPtr<FJsonValue>> Longer;
	if (Ride.Split(TEXT(":"), nullptr, &Which))
	{
		FParse::Value(FCommandLine::Get(), TEXT("BakuRuns="), From);
		TSharedPtr<FJsonObject> File;
		if (FFileHelper::LoadFileToString(Text, *From) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), File))
		{
			for (const TSharedPtr<FJsonValue>& One : File->GetArrayField(TEXT("runs")))
			{
				if (One->AsObject()->GetStringField(TEXT("id")) != Which) { continue; }
				Longer = One->AsObject()->GetArrayField(TEXT("line"));
				const auto Beyond = [&Longer](int32 End, int32 Next, double Metres)
				{
					const TArray<TSharedPtr<FJsonValue>>& A = Longer[End]->AsArray(); const TArray<TSharedPtr<FJsonValue>>& B = Longer[Next]->AsArray();
					const FVector P(A[0]->AsNumber(), A[1]->AsNumber(), A[2]->AsNumber()), Q(B[0]->AsNumber(), B[1]->AsNumber(), B[2]->AsNumber());
					const FVector R = P + (P - Q).GetSafeNormal2D() * Metres;
					return MakeShared<FJsonValueArray>(TArray<TSharedPtr<FJsonValue>>{ MakeShared<FJsonValueNumber>(R.X), MakeShared<FJsonValueNumber>(R.Y), MakeShared<FJsonValueNumber>(R.Z) });
				};
				const TSharedPtr<FJsonValue> First = Beyond(0, 1, 16.0), Last = Beyond(Longer.Num() - 1, Longer.Num() - 2, 26.0);
				Longer.Insert(First, 0); Longer.Add(Last);
			}
		}
		Points = &Longer;
	}
	else if (!City->TryGetArrayField(Ride, Points)) { Finish(TEXT("no such ride in City/city.json")); return; }
	for (const TSharedPtr<FJsonValue>& Value : *Points)
	{
		const TArray<TSharedPtr<FJsonValue>>& P = Value->AsArray();
		const FVector At(P[0]->AsNumber() * 100.0, -P[1]->AsNumber() * 100.0, P[2]->AsNumber() * 100.0);
		if (Way.IsEmpty() || FVector::Dist2D(At, Way.Last()) > 100.0)
		{
			Along.Add(Way.IsEmpty() ? 0.0f : Along.Last() + FVector::Dist2D(At, Way.Last()) / 100.0f);
			Way.Add(At);
		}
	}
	if (Way.Num() < 5) { Finish(TEXT("the way is too short")); return; }
	if (bElsewhere) { GetOwner()->SetActorTransform(FTransform((Way[2] - Way[0]).ToOrientationRotator(), Way[0] + FVector(0.0, 0.0, 60.0)), false, nullptr, ETeleportType::TeleportPhysics); }
	Plan();
}

void UBakuRobotDriver::KeepClear()
{
	// How far it is to the next solid thing on both sides, from 7 m before each point to 7 m behind it.
	const int32 Count = Way.Num();
	TArray<float> Left, Right, Aside;
	Left.Init(6.0f, Count); Right.Init(6.0f, Count); Aside.Init(0.0f, Count);
	TArray<FVector> Out;
	Out.Init(FVector::ZeroVector, Count);
	FCollisionQueryParams Rule(NAME_None, true, GetOwner());
	for (int32 i = 0; i < Count; i++)
	{
		const FVector Ahead = (Way[FMath::Min(i + 1, Count - 1)] - Way[FMath::Max(i - 1, 0)]).GetSafeNormal2D();
		Out[i] = FVector(-Ahead.Y, Ahead.X, 0.0);
		const FVector Then = Way[FMath::Min(i + 1, Count - 1)];
		const int32 Steps = FMath::Max(1, FMath::CeilToInt(FVector::Dist2D(Way[i], Then) / 100.0));
		for (int32 k = 0; k < Steps; k++)
		{
			const FVector From = FMath::Lerp(Way[i], Then, float(k) / Steps) + FVector(0.0, 0.0, 65.0);
			FHitResult Hit;
			if (GetWorld()->LineTraceSingleByChannel(Hit, From, From + Out[i] * 600.0, ECC_Vehicle, Rule)) { Right[i] = FMath::Min(Right[i], Hit.Distance / 100.0f); }
			if (GetWorld()->LineTraceSingleByChannel(Hit, From, From - Out[i] * 600.0, ECC_Vehicle, Rule)) { Left[i] = FMath::Min(Left[i], Hit.Distance / 100.0f); }
		}
	}
	constexpr float Room = 1.9f;	// a person keeps this much from the middle of the car to anything solid, if there is room
	int32 Tight = 0;
	TArray<float> Wide;
	Wide.Init(12.0f, Count);
	for (int32 i = 0; i < Count; i++)
	{
		float L = 6.0f, R = 6.0f;
		for (int32 k = 0; k < Count; k++) { if (FMath::Abs(Along[k] - Along[i]) < 7.0f) { L = FMath::Min(L, Left[k]); R = FMath::Min(R, Right[k]); } }
		Narrowest = FMath::Min(Narrowest, L + R);
		Wide[i] = L + R;
		Tight += L + R < 3.6f;
		if (L + R < 2.0f * Room) { Aside[i] = (R - L) / 2.0f; }
		else if (L < Room) { Aside[i] = Room - L; }
		else if (R < Room) { Aside[i] = R - Room; }
	}
	TightShare = float(Tight) / Count;
	Free = Wide;
	for (int32 i = 0; i < Count; i++)
	{
		float Sum = 0.0f; int32 Number = 0;
		for (int32 k = 0; k < Count; k++) { if (FMath::Abs(Along[k] - Along[i]) < 5.0f) { Sum += Aside[k]; Number++; } }
		Way[i] += Out[i] * 100.0 * Sum / Number;
	}
	for (int32 i = 1; i < Count; i++) { Along[i] = Along[i - 1] + FVector::Dist2D(Way[i], Way[i - 1]) / 100.0f; }
}

void UBakuRobotDriver::Plan()
{
	// Bend at each point, measured over about 10 m on both sides.
	Limit.Init(CitySpeed, Way.Num());
	for (int32 i = 2; i + 2 < Way.Num(); i++)
	{
		const FVector A = (Way[i] - Way[i - 2]).GetSafeNormal2D(), B = (Way[i + 2] - Way[i]).GetSafeNormal2D();
		const float Turn = FMath::Acos(FMath::Clamp(FVector::DotProduct(A, B), -1.0, 1.0));
		const float Length = (Along[i + 2] - Along[i - 2]) / 2.0f;
		if (Turn > 0.02f) { Limit[i] = FMath::Clamp(FMath::Sqrt(SideGrip * Length / Turn), 2.5f, CitySpeed); }
	}
	// Through a narrow gap everybody goes slowly.
	for (int32 i = 0; i < Free.Num(); i++) { if (Free[i] < 3.8f) { Limit[i] = FMath::Min(Limit[i], 5.5f); } }
	Metres = Along.Last() - 15.0f;
	float Wanted = 0.0f;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuMetres="), Wanted)) { Metres = FMath::Min(Metres, Wanted); }
	UE_LOG(LogBakuDrive, Display, TEXT("Robot: %d points, %.0f m to go"), Way.Num(), Metres);
}

float UBakuRobotDriver::SafeSpeed(float Speed) const
{
	float Best = CitySpeed;
	for (int32 i = Next; i < Way.Num() && Along[i] - Along[Next] < 120.0f; i++)
	{
		const float Room = FMath::Max(0.0f, Along[i] - Along[Next] - 3.0f);
		Best = FMath::Min(Best, FMath::Sqrt(Limit[i] * Limit[i] + 2.0f * SoftBrake * Room));
	}
	return Best;
}

void UBakuRobotDriver::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	ABakuDrivePawn* Car = Cast<ABakuDrivePawn>(GetOwner());
	if (bDone || Way.IsEmpty() || !Car) { return; }
	Clock += Delta;
	// The car first drops onto its wheels.
	if (Clock < 1.5f) { LastMove = Clock; return; }
	if (Narrowest > 90.0f) { Narrowest = 12.0f; KeepClear(); Plan(); }
	else { Pictures.Add(Delta); }

	const FVector At = Car->GetActorLocation();
	const float Speed = Car->GetVelocity().Size() / 100.0f;
	TopSpeed = FMath::Max(TopSpeed, Speed);

	// Where are we on the way? Only look a little ahead, so a crossing doesn't confuse it.
	int32 Near = Next;
	for (int32 i = Next; i < Way.Num() && Along[i] - Along[Next] < 30.0f; i++)
	{
		if (FVector::DistSquared2D(At, Way[i]) < FVector::DistSquared2D(At, Way[Near])) { Near = i; }
	}
	if (Near > Next) { Next = Near; LastMove = Clock; }
	const FVector A = Way[FMath::Max(Near - 1, 0)], B = Way[FMath::Min(Near + 1, Way.Num() - 1)];
	const float Off = FMath::PointDistToLine(FVector(At.X, At.Y, 0), (B - A).GetSafeNormal2D(), FVector(A.X, A.Y, 0)) / 100.0f;
	WorstOff = FMath::Max(WorstOff, Off);
	OffSum += Off * Delta; OffTime += Delta;
	PushedTime += Car->GetChase()->bPushed ? Delta : 0.0;

	const UChaosWheeledVehicleMovementComponent* Drive = Cast<UChaosWheeledVehicleMovementComponent>(Car->GetChaosVehicleMovement());
	bool bTouches = false;
	for (int32 i = 0; i < Drive->GetNumWheels(); i++) { bTouches |= Drive->GetWheelState(i).bInContact; }
	InAir = bTouches ? 0.0f : InAir + Delta;
	LongestInAir = FMath::Max(LongestInAir, InAir);

	if (At.Z < Way[Near].Z - 300.0f) { Finish(TEXT("fell through the ground")); return; }
	if (Car->GetActorUpVector().Z < 0.3f) { Finish(TEXT("rolled over")); return; }
	if (Off > 12.0f) { Finish(TEXT("lost the road")); return; }
	// What the car does while it does not get on, twice a second.
	if (Clock - LastMove > 1.5f && int32(Clock * 2.0f) != int32((Clock - Delta) * 2.0f))
	{
		FString Wheels;
		for (int32 i = 0; i < Drive->GetNumWheels(); i++) { const FWheelStatus& W = Drive->GetWheelState(i); Wheels += FString::Printf(TEXT(" %d/%.2f/%.0f"), W.bInContact, W.NormalizedSuspensionLength, W.DriveTorque); }
		UE_LOG(LogBakuDrive, Display, TEXT("Robot: slow at %.1f %.1f %.1f, %.1f m/s, turned %.0f pitch %.0f roll %.0f, key %.2f, gas %.2f, gear %d, %.0f rpm, slide %.0f, drift %.2f, wheels%s"), At.X / 100.0, -At.Y / 100.0, At.Z / 100.0, Speed,
			Car->GetActorRotation().Yaw, Car->GetActorRotation().Pitch, Car->GetActorRotation().Roll, Car->GetDriving()->Turned(), Car->GetDriving()->GasPressed(), Drive->GetCurrentGear(), Drive->GetEngineRotationSpeed(), Car->GetDriving()->Slide, Car->GetDriving()->Drifting, *Wheels);
	}
	if (Clock - LastMove > 25.0f)
	{
		// Say what is around the car, so nobody has to guess what holds it. The road itself is always one of them.
		FString Around;
		TArray<FOverlapResult> Hits;
		for (const bool bExact : { false, true })
		{
			GetWorld()->OverlapMultiByObjectType(Hits, Car->GetMesh()->Bounds.Origin, Car->GetActorQuat(), FCollisionObjectQueryParams(FCollisionObjectQueryParams::AllObjects),
				FCollisionShape::MakeBox(FVector(210, 90, 60)), FCollisionQueryParams(NAME_None, bExact, Car));
			for (const FOverlapResult& Hit : Hits) { Around += TEXT(" ") + (Hit.GetActor() ? Hit.GetActor()->GetActorNameOrLabel() : FString(TEXT("?"))); }
		}
		UE_LOG(LogBakuDrive, Display, TEXT("Robot: stuck, gear %d, spring %.2f, touching:%s"), Drive->GetCurrentGear(), Drive->GetWheelState(0).NormalizedSuspensionLength, *Around);
		Finish(TEXT("stuck"));
		return;
	}
	if (Along[Near] >= Metres) { Finish(TEXT("")); return; }

	// Steer at a point ahead, further away when faster.
	const float Look = bHuman ? 7.0f + 0.8f * Speed : 5.0f + 0.55f * Speed;
	int32 Aim = Near;
	while (Aim + 1 < Way.Num() && Along[Aim] - Along[Near] < Look) { Aim++; }
	const FVector To = Car->GetActorTransform().InverseTransformPosition(FVector(Way[Aim].X, Way[Aim].Y, At.Z));
	const float Bend = FMath::Atan2(To.Y, FMath::Max(To.X, 1.0));
	// A person takes the corners a little slower than they could.
	const float Want = SafeSpeed(Speed) * (bHuman ? 0.85f : 1.0f);
	if (bHuman)
	{
		Press(Car, Bend, Speed, Want);
		if (Clock - LastMove > 5.0f) { Resets++; LastMove = Clock; Car->DoResetVehicle(); }
		if (Resets > 8) { Finish(TEXT("needed R too often")); return; }
		if (int32(Clock * 4.0f) != int32((Clock - Delta) * 4.0f))
		{
			UE_LOG(LogBakuDrive, Log, TEXT("Robot at %.0f m: %.0f km/h of %.0f, off %.1f, bend %.0f, key %d, foot %d, slide %.0f, hits %d, free %.1f"),
				Along[Near], Speed * 3.6f, Want * 3.6f, Off, FMath::RadiansToDegrees(Bend), Side, Foot, Car->GetDriving()->Slide, Car->GetCrash()->Count, Free.IsValidIndex(Near) ? Free[Near] : 0.0f);
		}
	}
	else if (Clock < BackUntil)
	{
		// A lane 3 m wide can turn sharper than a car: a person backs up with the wheel the other way and goes on.
		Car->DoSteering(Bend > 0.0f ? -1.0f : 1.0f);
		Car->DoBrake(0.6f);
		return;
	}
	else if (Clock - LastMove > 4.0f && Clock > BackUntil + 3.5f) { BackUntil = Clock + 2.2f; BackedUp++; }
	// The round bend that leads from here to that point, and the part of the car's own turn that makes it. More would cut the corner.
	else { Car->DoSteering(FMath::Clamp(2.0f * FMath::Sin(Bend) * FMath::Max(Speed, 1.0f) / Look * 1.15f / FMath::Max(UBakuDriving::MostTurn(FMath::Max(Speed, 1.0f)), 0.1f), -1.0f, 1.0f)); }

	if (bHuman) {}
	else if (Speed > Want + 0.7f) { Car->DoBrake(FMath::Clamp((Speed - Want) * 0.2f, 0.1f, 1.0f)); }
	else { Car->DoThrottle(FMath::Clamp((Want - Speed) * 0.35f + 0.12f, 0.0f, 1.0f)); }

	if (!ShotFolder.IsEmpty() && Clock - LastShot > 6.0f)
	{
		LastShot = Clock;
		FScreenshotRequest::RequestScreenshot(ShotFolder / FString::Printf(TEXT("drive_%02d.png"), Shots++), true, false);
	}
}

void UBakuRobotDriver::Press(ABakuDrivePawn* Car, float Bend, float Speed, float Want)
{
	const float Rate = Car->GetMesh()->GetPhysicsAngularVelocityInRadians().Z;
	Turned += Rate * (Clock - PressedAt); PressedAt = Clock;
	Seen.Add({ Clock, Bend, Speed, Want, Turned });
	while (Seen.Num() > 1 && Seen[1].Time < Clock - Late) { Seen.RemoveAt(0, 1, EAllowShrinking::No); }
	FSeen Now = Seen[0];
	// The eyes are late, but hands know what they did since: the turn made in the meantime is off, and the bit the car still turns after the key is up.
	Now.Bend -= Turned - Now.Turned + 0.1f * Rate;
	// A key goes down when it is clearly off, and up again when it is nearly right.
	const int32 Before = Side;
	if (Side == 0) { Side = Now.Bend > 0.050f ? 1 : Now.Bend < -0.050f ? -1 : 0; }
	else if (Now.Bend * Side < 0.018f) { Side = 0; }
	const int32 FootBefore = Foot;
	// Off the gas first; the brake only when it is much too fast.
	if (Now.Speed > Now.Want + 2.0f || (Foot == -1 && Now.Speed > Now.Want + 0.5f)) { Foot = -1; }
	else if (Now.Speed < Now.Want - 1.0f) { Foot = 1; }
	else if (Foot == -1 || Now.Speed > Now.Want + 0.3f) { Foot = 0; }
	Presses += (Side != Before && Side != 0) + (Foot != FootBefore && Foot != 0);
	Car->DoSteering(float(Side));
	if (Foot > 0) { Car->DoThrottle(1.0f); } else if (Foot < 0) { Car->DoBrake(1.0f); } else { Car->DoThrottle(0.0f); }
}

void UBakuRobotDriver::Finish(const FString& Problem)
{
	bDone = true;
	const FVector At = GetOwner()->GetActorLocation() / 100.0;
	FString Text = FString::Printf(TEXT("drove %.0f of %.0f m in %.0f s, top speed %.0f km/h, furthest from the line %.1f m, longest in the air %.2f s\n"),
		Along.IsValidIndex(Next) ? Along[Next] : 0.0f, Metres, Clock, TopSpeed * 3.6f, WorstOff, LongestInAir);
	const ABakuDrivePawn* Car = Cast<ABakuDrivePawn>(GetOwner());
	Text += FString::Printf(TEXT("the way is %.1f m wide at its narrowest and under 3.6 m for %.0f%% of it\noff the line on average %.2f m, %d hits, %d key presses, %d times R, backed up %d times, a wall behind the camera %.0f%% of the time\n"),
		Narrowest, TightShare * 100.0f, OffTime > 0.0 ? OffSum / OffTime : 0.0, Car->GetCrash()->Count, Presses, Resets, BackedUp, OffTime > 0.0 ? PushedTime / OffTime * 100.0 : 0.0);
	if (!FApp::IsBenchmarking() && Pictures.Num() > 100)
	{
		double All = 0.0;
		for (const float One : Pictures) { All += One; }
		Pictures.Sort();
		Text += FString::Printf(TEXT("%.0f pictures a second on average, one in a hundred takes over %.0f ms, the slowest %.0f ms\n"), Pictures.Num() / All, Pictures[Pictures.Num() * 99 / 100] * 1000.0f, Pictures.Last() * 1000.0f);
	}
	if (const UBakuRuns* Runs = Car->GetRuns())
	{
		for (const UBakuRuns::FRun& Run : Runs->All()) { if (Run.Best > 0.0f) { Text += FString::Printf(TEXT("way %s: %.1f s, his father %.1f\n"), *Run.Id, Run.Best, Run.Dad); } }
	}
	Text += Problem.IsEmpty() ? FString(TEXT("DRIVE OK\n")) : FString::Printf(TEXT("DRIVE FAILED: %s at x %.0f, y %.0f, z %.1f (metres, y north)\n"), *Problem, At.X, -At.Y, At.Z);
	UE_LOG(LogBakuDrive, Display, TEXT("Robot: %s"), *Text);
	FString Report;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuReport="), Report)) { FFileHelper::SaveStringToFile(Text, *Report); }
	FPlatformMisc::RequestExit(false);
}
