#include "BakuAgainTester.h"
#include "BakuDrive.h"
#include "BakuDrivePawn.h"
#include "Camera/CameraComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "HAL/PlatformMisc.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"

UBakuAgainTester::UBakuAgainTester()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PrePhysics;
}

void UBakuAgainTester::Pressed(const TCHAR* Which)
{
	const ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	const FWas* Next = nullptr;
	for (const FWas& Was : Way) { if (!Next || FVector::Dist2D(Was.At, Car->GetActorLocation()) < FVector::Dist2D(Next->At, Car->GetActorLocation())) { Next = &Was; } }
	const float Age = Drove - Next->When, Off = FVector::Dist2D(Next->At, Car->GetActorLocation()) / 100.0f;
	const float Turn = FMath::Abs(FMath::FindDeltaAngleDegrees(Next->Yaw, Car->GetActorRotation().Yaw)), Pace = FVector::DotProduct(Car->GetVelocity(), Car->GetActorForwardVector()) * 0.036f;
	const bool bGood = Off < 3.0f && Turn < 12.0f && Age > LastAge + 1.8f && Age < LastAge + 5.0f && Pace > 8.0f;
	(bGood ? Good : Bad)++;
	Text += FString::Printf(TEXT("%s: back to where it was %.1f s before, %.1f m beside its way, looks %.0f degrees another way, goes on with %.0f km/h: %s\n"), Which, Age, Off, Turn, Pace, bGood ? TEXT("good") : TEXT("BAD"));
	LastAge = Age;
}

void UBakuAgainTester::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	Clock += Delta;
	const float Pace = FVector::DotProduct(Car->GetVelocity(), Car->GetActorForwardVector()) / 100.0f;
	switch (Phase)
	{
	case 0:	// it settles on its wheels
		if (Clock > 2.0f) { Phase = 1; Clock = 0.0f; }
		return;
	case 1:	// up the street at 45 km/h
		Drove += Delta;
		Car->DoThrottle(Pace < 12.5f ? 0.8f : 0.0f);
		// It stays on the line to the point it looked at in the beginning.
		if (Line.IsZero()) { Line = Car->GetActorForwardVector().GetSafeNormal2D(); From = Car->GetActorLocation(); }
		{
			const FVector Aim = From + Line * (FVector::DotProduct(Car->GetActorLocation() - From, Line) + 1200.0) - Car->GetActorLocation();
			Car->DoSteering(FMath::Clamp(FMath::FindDeltaAngleDegrees(Car->GetActorRotation().Yaw, Aim.Rotation().Yaw) / 25.0, -1.0, 1.0));
		}
		Way.Add({ Drove, Car->GetActorLocation(), float(Car->GetActorRotation().Yaw) });
		if (Clock > 6.0f && Pace > 3.0f)
		{
			const FVector Goes = Car->GetVelocity();
			const double Up = FMath::RadiansToDegrees(FMath::Atan2(Goes.Z, Goes.Size2D()));
			Steep += Up; Down += Car->GetBackCamera()->GetComponentRotation().Pitch - Up; Looks++;
		}
		if (Clock < 9.0f) { return; }
		Car->DoThrottle(0.0f); Car->DoSteering(0.0f);
		// As after a bang: beside the street's middle, the nose the other way, standing.
		Turned = Car->GetActorRotation().Yaw + 150.0f;
		Car->SetActorLocationAndRotation(Car->GetActorLocation() + FVector(0.0, 0.0, 30.0), FRotator(0.0, Turned, 0.0), false, nullptr, ETeleportType::TeleportPhysics);
		Car->GetMesh()->SetPhysicsLinearVelocity(FVector::ZeroVector);
		Phase = 2; Clock = 0.0f;
		return;
	case 2:
		if (Clock < 1.0f) { return; }
		Car->Renew(); Pressed(TEXT("R")); Phase = 3; Clock = 0.0f;
		return;
	case 3:
		if (Clock < 0.7f) { return; }
		Car->Renew(); Pressed(TEXT("R again")); Phase = 4;
		break;
	default: return;
	}
	Down /= FMath::Max(Looks, 1); Steep /= FMath::Max(Looks, 1);
	const bool bSees = Looks > 30 && Steep > 3.0 && Down > -11.0 && Down < -3.0;
	(bSees ? Good : Bad)++;
	Text += FString::Printf(TEXT("camera: the street climbs %.1f degrees, it looks %.1f below the street: %s\n"), Steep, -Down, bSees ? TEXT("good") : TEXT("BAD"));
	Text += Bad ? TEXT("AGAIN FAILED\n") : TEXT("AGAIN OK\n");
	FString File;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuReport="), File)) { FFileHelper::SaveStringToFile(Text, *File); }
	FPlatformMisc::RequestExit(false);
}
