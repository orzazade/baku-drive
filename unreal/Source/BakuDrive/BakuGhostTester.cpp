#include "BakuGhostTester.h"
#include "BakuDrive.h"
#include "BakuDrivePawn.h"
#include "BakuTraffic.h"
#include "Components/BoxComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/World.h"
#include "HAL/PlatformMisc.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"

UBakuGhostTester::UBakuGhostTester()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PrePhysics;
}

void UBakuGhostTester::BeginPlay()
{
	Super::BeginPlay();
	FString Name;
	TArray<FString> Lines;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuGhost="), Name)) { FFileHelper::LoadFileToStringArray(Lines, *Name); }
	for (const FString& Line : Lines)
	{
		TArray<FString> Bits;
		if (Line.ParseIntoArray(Bits, TEXT(",")) == 3 && Bits[0].IsNumeric()) { Way.Add(FVector(FCString::Atod(*Bits[1]) * 100.0, -FCString::Atod(*Bits[2]) * 100.0, FCString::Atod(*Bits[0]))); }
	}
	if (Way.Num() < 100) { Text = TEXT("no road to drive\n"); Finish(); return; }
	Clock = float(Way[0].Z);
	High = float(GetOwner()->GetActorLocation().Z);
}

void UBakuGhostTester::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	USkeletalMeshComponent* Body = Car->GetMesh();
	Clock += Delta;
	while (At + 2 < Way.Num() && Way[At + 1].Z < Clock) { At++; }
	if (At + 2 >= Way.Num()) { Finish(); return; }
	const FVector A(Way[At].X, Way[At].Y, 0.0), B(Way[At + 1].X, Way[At + 1].Y, 0.0);
	const double Long = FMath::Max(Way[At + 1].Z - Way[At].Z, 0.01);
	const FVector Place = FMath::Lerp(A, B, FMath::Clamp((Clock - Way[At].Z) / Long, 0.0, 1.0));
	// A jump is him set back onto the road: from there on again.
	const bool bJump = (B - A).Size() > 900.0;
	const FVector Now = bJump ? FVector::ZeroVector : (B - A) / Long;
	Moves = bJump ? FVector::ZeroVector : FMath::VInterpTo(Moves, Now, Delta, 8.0f);
	const FVector Nose = Moves.SizeSquared() > 10000.0 ? Moves.GetSafeNormal() : Car->GetActorForwardVector().GetSafeNormal2D();
	FHitResult Ground;
	FCollisionQueryParams Rule(NAME_None, false, Car);
	const double From = bJump ? High + 6000.0 : High + 250.0;
	if (GetWorld()->LineTraceSingleByChannel(Ground, FVector(Place.X, Place.Y, From), FVector(Place.X, Place.Y, High - 6000.0), ECC_WorldStatic, Rule)) { High = float(Ground.ImpactPoint.Z); }
	Body->SetCollisionResponseToAllChannels(ECR_Ignore);
	Car->SetActorLocationAndRotation(FVector(Place.X, Place.Y, High + 40.0), Nose.Rotation(), false, nullptr, ETeleportType::TeleportPhysics);
	Body->SetPhysicsLinearVelocity(Moves);
	Body->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
	const double V = Moves.Size2D();
	if (V < 1100.0 || !Car->GetTraffic()) { return; }
	Fast += Delta; Metres += float(V * Delta / 100.0);

	const FVector Right(-Nose.Y, Nose.X, 0.0), Middle(Place.X, Place.Y, High + 70.0);
	for (const UBakuTraffic::FCar& Other : Car->GetTraffic()->All())
	{
		if (Other.bLeft || Other.bParked) { continue; }
		const FVector To = Other.Body->GetComponentLocation() - Middle, Theirs = Other.Body->GetForwardVector();
		const double Turned = FMath::Abs(Theirs | Nose), Cross = FMath::Sqrt(FMath::Max(0.0, 1.0 - Turned * Turned));
		const double L = 225.0 + Other.Half.X * Turned + Other.Half.Y * Cross, W = 95.0 + Other.Half.Y * Turned + Other.Half.X * Cross, Along = To | Nose, Side = To | Right;
		if (FMath::Abs(Along) > L || FMath::Abs(To.Z) > 300.0) { continue; }
		if (FMath::Abs(Side) < W + 90.0 && FMath::Abs(Side) >= W) { Near++; }
		if (FMath::Abs(Side) >= W) { continue; }
		float& When = Into.FindOrAdd(Other.Who, -100.0f);
		const bool bNew = Clock - When > 3.0f;
		When = Clock;
		if (!bNew) { continue; }
		const double Way_ = Theirs | Nose;
		(Way_ > 0.6 ? Same : Way_ < -0.6 ? Towards : Across)++;
		Over.Add(float(W - FMath::Abs(Side)) / 100.0f);
		// Was there a way past it within three and a half metres to either side, the width of a lane?
		bool bWay = false;
		for (double S = -350.0; S <= 350.0 && !bWay; S += 50.0)
		{
			bWay = true;
			for (const UBakuTraffic::FCar& One : Car->GetTraffic()->All())
			{
				const FVector D = One.Body->GetComponentLocation() - Middle;
				if (FMath::Abs(D | Nose) < 225.0 + One.Half.X + 500.0 && FMath::Abs((D | Right) - S) < 95.0 + One.Half.Y + 15.0 && FMath::Abs(D.Z) < 300.0) { bWay = false; break; }
			}
		}
		Shut += !bWay;
	}
}

void UBakuGhostTester::Finish()
{
	if (Fast > 0.0f)
	{
		const int32 All = Same + Towards + Across;
		Over.Sort();
		Text += FString::Printf(TEXT("%.1f km in %.0f s, %.0f km/h: into %d cars (%d from behind, %d head-on, %d across), one every %.0f s; %.1f m further to the side would have done in half of them; no way past at %d; %d moved over\n"),
			Metres / 1000.0f, Fast, Metres / Fast * 3.6f, All, Same, Towards, Across, Fast / FMath::Max(All, 1), Over.Num() ? Over[Over.Num() / 2] : 0.0f, Shut, CastChecked<ABakuDrivePawn>(GetOwner())->GetTraffic()->Yielded);
	}
	UE_LOG(LogBakuDrive, Display, TEXT("%s"), *Text);
	FString Report;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuReport="), Report)) { FFileHelper::SaveStringToFile(Text, *Report); }
	SetComponentTickEnabled(false);
	FPlatformMisc::RequestExit(false);
}
