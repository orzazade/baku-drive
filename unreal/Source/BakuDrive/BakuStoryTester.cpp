#include "BakuStoryTester.h"
#include "BakuDrive.h"
#include "BakuDrivePawn.h"
#include "BakuStory.h"
#include "BakuWalker.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/World.h"
#include "HAL/PlatformMisc.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "UnrealClient.h"

namespace
{
	/** Metres: from Rena along the pavements of the lanes to the box, as tools/citygen laid them. */
	const TArray<FVector> Lane{ { -490, -447, -17 }, { -506, -440, -15 }, { -523, -440, -14 }, { -540, -447, -12 }, { -552, -457, -12 }, { -565, -468, -11 }, { -578, -480, -11 }, { -591, -493, -11 }, { -604, -505, -10 },
		{ -614, -500, -9 }, { -623, -490, -8 }, { -620, -482, -8 }, { -608, -474, -8 }, { -598, -466, -7 }, { -588, -456, -7 }, { -581, -442, -7 }, { -571, -431, -8 }, { -563, -421, -8 }, { -574, -406, -5 },
		{ -585, -392, -3 }, { -591, -377, -1 }, { -596, -361, 0 }, { -605, -359, 1 }, { -621, -367, 2 }, { -633, -374, 3 }, { -642, -384, 4 } };
	FVector There(const FVector& M) { return FVector(M.X, -M.Y, M.Z) * 100.0; }
}

UBakuStoryTester::UBakuStoryTester()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UBakuStoryTester::Put(const FVector& Feet)
{
	FHitResult Ground;
	const FVector On = GetWorld()->LineTraceSingleByChannel(Ground, Feet + FVector(0.0, 0.0, 170.0), Feet - FVector(0.0, 0.0, 500.0), ECC_Visibility, FCollisionQueryParams(NAME_None, false, GetOwner())) ? Ground.ImpactPoint : Feet;
	CastChecked<ABakuDrivePawn>(GetOwner())->OnFoot()->SetActorLocation(On + FVector(0.0, 0.0, 98.0), false, nullptr, ETeleportType::TeleportPhysics);
	Was = On; Stuck = 0.0f;
}

void UBakuStoryTester::Shot(const TCHAR* Name)
{
	FString Folder;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuShots="), Folder)) { FScreenshotRequest::RequestScreenshot(Folder / FString(Name) + TEXT(".png"), true, false); }
}

bool UBakuStoryTester::Along(const TArray<FVector>& Way, bool bFast)
{
	ABakuWalker* Man = CastChecked<ABakuDrivePawn>(GetOwner())->OnFoot();
	if (!Way.IsValidIndex(At)) { Man->Walk(FVector::ZeroVector, false); return true; }
	const FVector To = There(Way[At]) - Man->GetActorLocation();
	if (To.Size2D() < 170.0) { At++; return false; }
	Man->Walk(To.GetSafeNormal2D(), bFast);
	return false;
}

void UBakuStoryTester::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	UBakuStory* Story = Car->GetStory();
	Clock += Delta; Whole += Delta;
	if (!Story || Whole > 640.0f) { Check(false, Story ? FString::Printf(TEXT("it hangs in part %d"), Part) : FString(TEXT("there is no story"))); Finish(); return; }
	ABakuWalker* Man = Car->OnFoot();
	const FVector Here = Man ? Man->GetActorLocation() : Car->GetActorLocation();
	if (Man && int32(Whole * 2.0f) != int32((Whole - Delta) * 2.0f))
	{
		FString Others; for (int32 i = 0; i < Story->Men(); i++) { const FVector M = Story->ManAt(i); Others += FString::Printf(TEXT(", man %d %.0f %.0f does %d sees %.1f"), i, M.X / 100.0, -M.Y / 100.0, Story->ManDoes(i), Story->ManSees(i)); }
		UE_LOG(LogBakuDrive, Display, TEXT("Robot: part %d, %.1f s, to %d, at %.1f %.1f %.1f, %.0f cm/s%s"), Part, Clock, At, Here.X / 100.0, -Here.Y / 100.0, Here.Z / 100.0, Man->GetVelocity().Size2D(), *Others);
	}
	const auto Nearest = [&] { double Off = 1.0e9; for (int32 i = 0; i < Story->Men(); i++) { Off = FMath::Min(Off, FVector::Dist2D(Story->ManAt(i), Here)); } return Off; };
	switch (Part)
	{
	case 0:	// the ground comes from the disk
		if (Clock < 12.0f) { return; }
		if (!Man) { if (!Car->GetOut() && Clock > 20.0f) { Check(false, TEXT("he does not get out of the car")); Finish(); } return; }
		Check(Story->Men() == 2, FString::Printf(TEXT("%d men walk in the lanes"), Story->Men()));
		if (Story->Men() != 2) { Finish(); return; }
		Check(FMath::Abs(Story->RenaAt().Z + 1700.0) < 250.0, FString::Printf(TEXT("Rena stands on the square, %.1f m high"), Story->RenaAt().Z / 100.0));
		Check(FMath::Abs(Story->BoxAt().Z - 400.0) < 300.0, FString::Printf(TEXT("the box lies in the lane, %.1f m high, %.1f m from where it was meant"), Story->BoxAt().Z / 100.0, FVector2D::Distance(FVector2D(Story->BoxAt()), FVector2D(-64500.0, 38800.0)) / 100.0));
		Put(Story->RenaAt() + FVector(700.0, -300.0, 0.0));
		Next();
		return;
	case 1:	// to Rena
		if (bFirst) { bFirst = false; Check(Story->Offers(Here).IsEmpty(), TEXT("from eight metres nobody talks")); }
		Man->Walk((Story->RenaAt() - Here).GetSafeNormal2D(), false);
		if (FVector::Dist2D(Story->RenaAt(), Here) > 220.0 && Clock < 15.0f) { return; }
		Man->Walk(FVector::ZeroVector, false);
		if (Clock < 5.0f) { return; }
		Shot(TEXT("1-rena"));
		Check(Story->Offers(Here).Contains(TEXT("Rena")), FString::Printf(TEXT("she can be talked to (\"%s\")"), *Story->Offers(Here)));
		Man->GetIn();
		Check(Story->Step() == UBakuStory::Lanes && Car->OnFoot(), TEXT("she tells where the box is, and nobody gets into a car"));
		Next();
		return;
	case 2:	// in front of the first man: he must see him, come and catch him
		if (bFirst) { if (Clock < 3.0f) { return; } bFirst = false; Clock = 3.0f; Shot(TEXT("2-rena-tells")); Put(There(FVector(-585, -392, -3))); }
		if (Story->Caught < 1 && Clock < 70.0f) { if (Story->Seen && !Had) { Had = 1; Shot(TEXT("3-seen")); } return; }
		Check(Story->Seen > 0 && Story->Caught == 1, FString::Printf(TEXT("who stands in the lane is seen and caught, after %.0f s"), Clock - 3.0f));
		if (Clock < 70.0f) { Next(); } else { Finish(); }
		return;
	case 3:	// back at Rena's
		if (Clock < 2.5f) { return; }
		Check(FVector::Dist2D(Story->RenaAt(), Here) < 900.0 && Story->Step() == UBakuStory::Lanes, FString::Printf(TEXT("he is back with Rena, %.1f m from her, and may try again"), FVector::Dist2D(Story->RenaAt(), Here) / 100.0));
		Had = Story->Seen; Next();
		return;
	case 4:	// behind a man, slowly: he must not turn round
	{
		if (bFirst) { if (Clock < 6.0f) { return; } bFirst = false; Clock = 0.0f; Most = 0.0f; Put(Story->ManAt(0) - (There(FVector(-574, -406, -5)) - Story->ManAt(0)).GetSafeNormal2D() * 500.0); }
		const FVector To = Story->ManAt(0) - Here;
		Man->Walk(To.Size2D() > 550.0 ? To.GetSafeNormal2D() * 0.5 : FVector::ZeroVector, false);
		Most = FMath::Max(Most, Story->ManSees(0));
		if (Clock < 8.0f) { return; }
		Shot(TEXT("4-behind"));
		Check(Story->Seen == Had && Most < 0.3f, FString::Printf(TEXT("who walks behind him is not seen, he was %.0f%% sure, %.0f m off"), Most * 100.0f, To.Size2D() / 100.0));
		Next();
		return;
	}
	case 5:	// heard, seen, and away: whoever runs gets off
		if (bFirst) { bFirst = false; Had = Story->Caught; At = 0; }
		if (Story->Lost < 1 && Clock < (After < 0.0f ? 100.0f : After + 60.0f))
		{
			// He runs up behind the first man until that one turns to him, then down the lane, to the square and past it.
			if (After < 0.0f && Story->ManSees(0) < 0.8f)
			{
				const FVector Off = Story->ManAt(0) - Here;
				Man->Walk(Off.Size2D() > 550.0 ? Off.GetSafeNormal2D() : FVector::ZeroVector, true);
				return;
			}
			if (After < 0.0f)
			{
				After = Clock;
				// The place of the lane that is nearest to him on the way down.
				Flight.Reset(); int32 From = 0; double Near = 1.0e12;
				for (int32 i = 0; i < Lane.Num(); i++) { const double Off = FVector::DistSquared2D(There(Lane[i]), Here); if (Off < Near) { Near = Off; From = i; } }
				for (int32 i = From - 1; i >= 0; i--) { Flight.Add(Lane[i]); }
				for (const FVector& On : { FVector(-455, -470, -17), FVector(-420, -460, -17), FVector(-380, -462, -20), FVector(-340, -440, -20) }) { Flight.Add(On); }
			}
			Along(Flight, true); if (At == 1 && !bShot) { bShot = true; Shot(TEXT("5-hunt")); }
			return;
		}
		Check(Story->Lost > 0 && Story->Caught == Had, FString::Printf(TEXT("running shakes them off after %.0f s, caught %d times"), After < 0.0f ? 0.0f : Clock - After, Story->Caught - Had));
		Man->Walk(FVector::ZeroVector, false);
		Next();
		return;
	case 6:	// the box
		if (bFirst)
		{
			// Whoever is clever waits until nobody is near it.
			double Near = 1.0e9; for (int32 i = 0; i < Story->Men(); i++) { Near = FMath::Min(Near, FVector::Dist2D(Story->ManAt(i), Story->BoxAt())); }
			if (Near < 2800.0 && Clock < 90.0f) { return; }
			bFirst = false; Clock = 0.0f; Put(Story->BoxAt() + FVector(60.0, 60.0, 0.0)); Had = Story->Caught; return;
		}
		if (Clock < 1.0f) { return; }
		Shot(TEXT("6-box"));
		Check(Story->Offers(Man->GetActorLocation()).Contains(TEXT("box")), TEXT("the box can be taken"));
		Man->GetIn();
		Check(Story->Step() == UBakuStory::Out, TEXT("he has it, and they are after him"));
		Next();
		return;
	case 7:	// out of the lanes, on foot
	{
		if (Clock < 1.0f) { return; }
		if (Clock > 1.5f && !bFirst) { } else { bFirst = false; Shot(TEXT("7-letter")); }
		TArray<FVector> Down; for (int32 i = Lane.Num() - 1; i >= 0; i--) { Down.Add(Lane[i]); }
		if (!Along(Down, true) && Clock < 110.0f) { return; }
		Check(At >= Down.Num(), FString::Printf(TEXT("he runs out of the lanes in %.0f s, caught %d times on the way, they come as near as %.0f m"), Clock, Story->Caught - Had, Nearest() / 100.0));
		Next();
		return;
	}
	case 8:	// into the car and away
		if (bFirst) { bFirst = false; Put(Car->GetActorLocation() + Car->GetActorRightVector() * -190.0); return; }
		if (Clock < 1.0f) { return; }
		if (Man) { Man->GetIn(); if (Clock > 6.0f) { Check(false, TEXT("he does not get into the car")); Finish(); } return; }
		Car->SetActorLocation(Car->GetActorLocation() + FVector(26000.0, 0.0, 3000.0), false, nullptr, ETeleportType::TeleportPhysics);
		Next();
		return;
	default:
		if (Clock < 2.5f) { return; }
		Shot(TEXT("8-first-mark"));
		if (Clock < 3.5f) { return; }
		Check(Story->Step() == UBakuStory::Over, TEXT("away with the letter: the first mark is done"));
		Finish();
	}
}

void UBakuStoryTester::Finish()
{
	Text += bGood ? TEXT("STORY OK\n") : TEXT("STORY FAILED\n");
	UE_LOG(LogBakuDrive, Display, TEXT("%s"), *Text);
	FString Report;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuReport="), Report)) { FFileHelper::SaveStringToFile(Text, *Report); }
	SetComponentTickEnabled(false);
	FPlatformMisc::RequestExit(false);
}
