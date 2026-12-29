#include "BakuBikeTester.h"
#include "BakuBike.h"
#include "BakuDrive.h"
#include "BakuDrivePawn.h"
#include "BakuHelp.h"
#include "BakuNight.h"
#include "BakuPeople.h"
#include "BakuTraffic.h"
#include "BakuWalker.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/BoxComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "UnrealClient.h"

namespace
{
	/** Places in the city, metres, y north. */
	const FVector Straight(-1592.7, -1017.3, 90.7), StraightTo(-2031.2, -642.6, 90.8);				// Parlament Avenue
	const FVector Bend(-1289.8, -1170.9, 72.4), BendTo(-1289.0, -1175.4, 72.5);						// Mehdi Huseyn Street, 52 degrees
	// Out of one street into another: from, where they meet, to. All three to the right or to the left at 90 degrees.
	struct FCross { FVector From, Mid, To; const TCHAR* Name; };
	const FCross Crosses[] = {
		{ FVector(825.6, 949.6, -18.3), FVector(849.0, 891.4, -18.3), FVector(787.8, 868.3, -18.3), TEXT("Pushkin into 28 May Street") },
		{ FVector(223.7, 820.4, -13.3), FVector(203.0, 882.4, -13.7), FVector(263.7, 901.7, -14.1), TEXT("Rashid Behbudov into Shamsi Badalbeyli Street") },
		{ FVector(381.1, 941.7, -17.2), FVector(444.1, 963.6, -16.6), FVector(467.0, 902.3, -15.7), TEXT("Shamsi Badalbeyli Street into Azadlig Avenue") } };
	/** Public stairs as the map has them, one end and the other. */
	const FVector Stairs[][2] = {
		{ FVector(-655.3, -376.2, 0), FVector(-643.1, -385.0, 0) }, { FVector(-719.3, -434.0, 0), FVector(-725.9, -424.9, 0) }, { FVector(-733.3, -448.1, 0), FVector(-721.4, -464.6, 0) }, { FVector(-666.9, -115.3, 0), FVector(-658.7, -111.4, 0) },
		{ FVector(-658.5, -57.3, 0), FVector(-642.5, -52.0, 0) }, { FVector(-968.4, -426.2, 0), FVector(-972.2, -439.5, 0) }, { FVector(-643.0, -2.4, 0), FVector(-635.7, 0.1, 0) }, { FVector(-904.6, -581.7, 0), FVector(-906.8, -591.2, 0) },
		{ FVector(-889.6, -596.8, 0), FVector(-890.0, -589.1, 0) }, { FVector(-906.8, -591.2, 0), FVector(-901.4, -595.6, 0) }, { FVector(-722.9, 63.5, 0), FVector(-725.4, 70.8, 0) }, { FVector(-915.8, -597.7, 0), FVector(-906.8, -591.2, 0) },
		{ FVector(-734.4, 97.9, 0), FVector(-730.7, 86.6, 0) }, { FVector(-713.2, 105.1, 0), FVector(-709.8, 93.9, 0) }, { FVector(-328.0, -509.4, 0), FVector(-339.7, -501.6, 0) }, { FVector(-556.4, 114.7, 0), FVector(-566.1, 118.7, 0) },
		{ FVector(-470.1, -693.7, 0), FVector(-455.8, -702.8, 0) }, { FVector(-841.6, -772.8, 0), FVector(-847.2, -769.4, 0) }, { FVector(-818.1, -781.3, 0), FVector(-828.2, -776.7, 0) }, { FVector(-195.2, -352.9, 0), FVector(-181.0, -371.6, 0) },
		{ FVector(-858.9, -790.1, 0), FVector(-853.4, -793.0, 0) }, { FVector(-842.8, -803.7, 0), FVector(-832.4, -809.1, 0) }, { FVector(-871.6, -809.3, 0), FVector(-863.2, -813.7, 0) }, { FVector(-625.2, -872.1, 0), FVector(-629.8, -879.8, 0) },
		{ FVector(-72.3, -265.8, 0), FVector(-64.4, -277.3, 0) }, { FVector(-554.9, -932.7, 0), FVector(-555.8, -939.5, 0) }, { FVector(-532.9, -935.2, 0), FVector(-533.9, -942.7, 0) }, { FVector(-535.0, -950.4, 0), FVector(-533.9, -942.7, 0) },
		{ FVector(-574.1, -996.2, 0), FVector(-580.0, -995.2, 0) }, { FVector(-544.8, -1013.0, 0), FVector(-546.2, -1023.2, 0) }, { FVector(-577.9, -1027.0, 0), FVector(-584.2, -1026.5, 0) }, { FVector(-583.4, -1068.6, 0), FVector(-575.1, -1070.1, 0) },
		{ FVector(-750.1, -1078.0, 0), FVector(-740.1, -1080.4, 0) }, { FVector(78.6, -192.3, 0), FVector(84.2, -201.8, 0) }, { FVector(-536.8, -1079.9, 0), FVector(-526.7, -1081.1, 0) }, { FVector(-1436.4, -605.0, 0), FVector(-1451.7, -603.5, 0) },
		{ FVector(-1512.5, -99.9, 0), FVector(-1521.3, -99.3, 0) }, { FVector(-856.5, 525.6, 0), FVector(-858.8, 533.0, 0) }, { FVector(-880.6, 530.3, 0), FVector(-884.9, 542.5, 0) }, { FVector(-766.4, 556.9, 0), FVector(-755.5, 561.0, 0) },
		{ FVector(-1233.0, 435.2, 0), FVector(-1242.1, 433.9, 0) }, { FVector(-754.0, 624.9, 0), FVector(-742.8, 628.7, 0) }, { FVector(-779.9, 632.9, 0), FVector(-776.3, 622.6, 0) }, { FVector(-891.1, 653.5, 0), FVector(-881.7, 656.0, 0) },
		{ FVector(-857.5, 676.2, 0), FVector(-854.2, 663.7, 0) }, { FVector(-630.2, 698.6, 0), FVector(-621.8, 701.5, 0) }, { FVector(231.8, 94.9, 0), FVector(229.0, 102.5, 0) }, { FVector(253.5, 44.5, 0), FVector(257.2, 34.9, 0) },
		{ FVector(221.7, 158.5, 0), FVector(224.7, 150.6, 0) }, { FVector(285.7, 12.9, 0), FVector(289.5, 4.1, 0) }, { FVector(-1185.2, -1239.1, 0), FVector(-1196.6, -1245.5, 0) }, { FVector(87.2, 425.7, 0), FVector(99.8, 429.1, 0) },
		{ FVector(-1063.3, -1357.0, 0), FVector(-1065.4, -1377.6, 0) }, { FVector(-1122.2, -1365.6, 0), FVector(-1128.6, -1358.5, 0) }, { FVector(-1070.7, -1395.9, 0), FVector(-1084.2, -1401.7, 0) }, { FVector(-1070.7, -1395.9, 0), FVector(-1061.2, -1386.0, 0) },
		{ FVector(-687.0, -1469.9, 0), FVector(-676.3, -1470.9, 0) }, { FVector(-1142.4, -1389.0, 0), FVector(-1149.6, -1380.3, 0) }, { FVector(-1130.9, -1419.7, 0), FVector(-1143.3, -1430.8, 0) }, { FVector(-1203.7, -1405.4, 0), FVector(-1216.3, -1416.7, 0) } };
	const FVector Hill(-1159.0, -865.0, 30.0), HillTo(-1169.0, -916.0, 37.0);						// Lermontov Street, 13 %
	FVector Game(const FVector& Map) { return FVector(Map.X * 100.0, -Map.Y * 100.0, Map.Z * 100.0); }
	double YawOf(const FVector& From, const FVector& To) { return (Game(To) - Game(From)).Rotation().Yaw; }
	double Apart(double A, double B) { return FMath::FindDeltaAngleDegrees(A, B); }
}

namespace { constexpr int32 LastPart = 27; }

UBakuBikeTester::UBakuBikeTester() { PrimaryComponentTick.bCanEverTick = true; PrimaryComponentTick.TickGroup = TG_PostUpdateWork; }

void UBakuBikeTester::Check(bool bFine, const FString& What)
{
	Notes.Add((bFine ? TEXT("  good  ") : TEXT("  BAD   ")) + What);
	UE_LOG(LogBakuDrive, Display, TEXT("BikeTest: %s"), *Notes.Last());
	Bad += !bFine;
}

void UBakuBikeTester::Picture(const TCHAR* What)
{
	FString Shots;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuShots="), Shots)) { FScreenshotRequest::RequestScreenshot(Shots / FString::Printf(TEXT("%02d_%s.png"), Part, What), true, false); }
}

void UBakuBikeTester::Put(const FVector& At, double Yaw, double Kmh)
{
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	ABakuBike* It = Car->GetBike();
	// Whatever the part before left: the next one begins with him on it.
	if (Car->OnFoot() || !It->GetController()) { Car->OntoTheBike(); }
	if (It->Does() != ABakuBike::Ridden) { It->Mount(); }
	// No car in the way, but where the test is about cars.
	if (Part < 12 || Part > 13) { Car->GetTraffic()->Clear(At, 6000.0); }
	It->StandAt(At, Yaw);
	if (Kmh > 0.0) { It->Launch(Kmh / 3.6); }
	bFresh = true;
	Bumps = It->Bumps;
}

/** All the time: does the nose jump, are the wheels in the ground, does the picture stand still? */
void UBakuBikeTester::Watch(float Delta)
{
	const ABakuBike* It = CastChecked<ABakuDrivePawn>(GetOwner())->GetBike();
	const double Real = FApp::GetDeltaTime() * 1000.0;
	if (All > 6.0f) { Frames++; FrameSum += Real; if (Real > FrameWorst) { FrameWorst = Real; FrameWhere = FString::Printf(TEXT("part %d after %.2f s"), Part, Clock); } if (Real > 45.0) { UE_LOG(LogBakuDrive, Display, TEXT("BikeTest: a picture of %.0f ms, part %d after %.2f s"), Real, Part, Clock); } }
	if (!It->IsRidden()) { bFresh = true; return; }
	Seconds += Delta;
	const FTransform Stands = It->Stands();
	// As one sees it: the physics goes in steps of its own, the picture lies between two of them.
	const double Yaw = It->GetActorRotation().Yaw;
	if (!bFresh)
	{
		const double Step = FMath::Abs(Apart(YawWas, Yaw)), Rate = Step / FMath::Max(Delta, 0.001f);
		if (Step > YawStep) { YawStep = Step; YawWhere = FString::Printf(TEXT("part %d, %.0f km/h, x %.0f y %.0f"), Part, It->Physics().speed * 3.6, Stands.GetLocation().X / 100.0, -Stands.GetLocation().Y / 100.0); }
		YawRate = FMath::Max(YawRate, Rate);
		// A jump: far faster than in the picture before. Turning only grows as the lean grows.
		if (FMath::Abs(Rate - Best_) > YawJump) { YawJump = FMath::Abs(Rate - Best_); JumpWhere = FString::Printf(TEXT("part %d after %.2f s, %.0f km/h, touched %s"), Part, Clock, It->Physics().speed * 3.6, *It->Touched); }
		Best_ = Rate;
		Ridden += FVector::Dist2D(AtWas, Stands.GetLocation()) / 100.0;
		HighestStep = FMath::Max(HighestStep, FMath::Abs(Stands.GetLocation().Z - HeightWas));
	}
	else { Best_ = 0.0; }
	bFresh = false;
	YawWas = Yaw; AtWas = Stands.GetLocation(); HeightWas = AtWas.Z;
	const double Deep = FMath::Max(It->DeepFront, It->DeepRear);
	Deepest = FMath::Max(Deepest, Deep);
	if (Deep > 3.0) { DeepTime += Delta; }
	HelpLeast = FMath::Min(HelpLeast, It->HelpNow());
}

/** A kerb near the player with room to ride over it: the road below, a pavement above. `Yaw`: straight up onto it. */
bool UBakuBikeTester::FindKerb(FVector& Low, double& Yaw, double& Up)
{
	const ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	const FVector Me = Car->GetBike()->Stands().GetLocation();
	FCollisionQueryParams Rule(NAME_None, true, Car);
	Rule.AddIgnoredActor(Car->GetBike());
	const auto Floor = [&](const FVector& P, double& Z)
	{
		FHitResult Hit;
		if (!GetWorld()->LineTraceSingleByChannel(Hit, P + FVector(0, 0, 150), P - FVector(0, 0, 150), ECC_Visibility, Rule) || Hit.ImpactNormal.Z < 0.97) { return false; }
		if (Car->GetTraffic()->Parks(Hit.GetComponent())) { return false; }
		Z = Hit.ImpactPoint.Z;
		return true;
	};
	for (int32 Ring = 0; Ring < 60; Ring++)
	{
		for (int32 k = 0; k < 24; k++)
		{
			const double Turn = k * 15.0;
			const FVector Way = FRotator(0.0, Turn, 0.0).Vector();
			FVector P = Me + FRotator(0.0, Ring * 137.5, 0.0).Vector() * (Ring * 130.0);
			double A, B, Z;
			if (!Floor(P, A)) { continue; }
			P.Z = A;
			// Flat before it, one step of 8 to 20 cm, flat behind it.
			bool bFine = true;
			double Step = 0.0, Last = A, Where = 0.0;
			for (double Far = -350.0; Far <= 700.0 && bFine; Far += 8.0)
			{
				if (!Floor(P + Way * Far, Z)) { bFine = false; break; }
				if (Far == -350.0) { Last = Z; continue; }
				const double More = Z - Last;
				Last = Z;
				if (FMath::Abs(More) < 2.0) { continue; }
				if (Step != 0.0 || More < 8.0 || More > 20.0) { bFine = false; } else { Step = More; Where = Far; }
			}
			if (!bFine || Step == 0.0 || Where < 100.0 || Where > 350.0) { continue; }
			const FVector Above(0, 0, 90);
			if (GetWorld()->SweepTestByChannel(P - Way * 330.0 + Above, P + Way * 680.0 + Above, Way.ToOrientationQuat(), ECC_Vehicle, FCollisionShape::MakeBox(FVector(100, 40, 40)), Rule)) { continue; }
			B = Step; Low = P - Way * 220.0; Yaw = Turn; Up = B;
			return true;
		}
	}
	return false;
}

/** A wall along which one can ride: `Along` is its way, `Side` on which side it stands. */
bool UBakuBikeTester::FindWall(FVector& At, double& Along, double& Which)
{
	const ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	const FVector Above(0, 0, 95);
	FCollisionQueryParams Rule(NAME_None, true, Car);
	Rule.AddIgnoredActor(Car->GetBike());
	for (int32 Ring = 0; Ring < 900; Ring++)
	{
		// Round three places in turn, wider and wider.
		const FVector Me = Ring % 3 == 0 ? Car->GetBike()->Stands().GetLocation() : Game(Crosses[Ring % 3].Mid);
		FVector P = Me + FRotator(0.0, Ring * 137.5, 0.0).Vector() * (Ring * 25.0);
		FHitResult Floor;
		if (!GetWorld()->LineTraceSingleByChannel(Floor, P + FVector(0, 0, 300), P - FVector(0, 0, 500), ECC_Visibility, Rule) || Floor.ImpactNormal.Z < 0.985) { continue; }
		P = Floor.ImpactPoint;
		for (int32 k = 0; k < 16; k++)
		{
			const FVector To = FRotator(0.0, k * 22.5, 0.0).Vector();
			FHitResult Wall;
			if (!GetWorld()->LineTraceSingleByChannel(Wall, P + Above, P + Above + To * 900.0, ECC_Vehicle, Rule) || FMath::Abs(Wall.ImpactNormal.Z) > 0.05 || Car->GetTraffic()->Parks(Wall.GetComponent()) || Wall.Distance < 250.0) { continue; }
			const FVector N = Wall.ImpactNormal.GetSafeNormal2D(), Way(-N.Y, N.X, 0.0);
			// Straight for 12 m, with nothing before it.
			bool bFine = true;
			for (double Far = -200.0; Far <= 1000.0 && bFine; Far += 100.0)
			{
				FHitResult Same, Under;
				const FVector Q = Wall.ImpactPoint + Way * Far;
				bFine = GetWorld()->LineTraceSingleByChannel(Same, Q + N * 200.0, Q - N * 20.0, ECC_Vehicle, Rule) && FMath::Abs(Same.Distance - 200.0) < 12.0
					&& GetWorld()->LineTraceSingleByChannel(Under, Q + N * 150.0, Q + N * 150.0 - Above * 2.0, ECC_Visibility, Rule) && FMath::Abs(Under.Distance - 95.0) < 45.0;
			}
			if (!bFine || GetWorld()->SweepTestByChannel(Wall.ImpactPoint + N * 110.0 - Way * 200.0, Wall.ImpactPoint + N * 110.0 + Way * 900.0, Way.ToOrientationQuat(), ECC_Vehicle, FCollisionShape::MakeBox(FVector(100, 48, 40)), Rule)) { continue; }
			At = Wall.ImpactPoint + N * 110.0 - Way * 150.0 - Above;
			Along = Way.Rotation().Yaw;
			Which = 1.0;		// N looks to its left: the wall stands on the right
			return true;
		}
	}
	return false;
}

/** A stair that rises at least a metre in steps of 10 to 20 cm, with room before it. `Low`: 5 m before its foot. */
bool UBakuBikeTester::FindStair(FVector& Low, double& Yaw, double& Rises)
{
	const ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	FCollisionQueryParams Rule(NAME_None, true, Car);
	Rule.AddIgnoredActor(Car->GetBike());
	for (const auto& Both : Stairs)
	{
		for (int32 Turn = 0; Turn < 2; Turn++)
		{
			const FVector A = Game(Both[Turn]), B = Game(Both[1 - Turn]), Way = (B - A).GetSafeNormal2D();
			const double Long = FVector::Dist2D(A, B);
			double Last = 0.0, First = 0.0, Foot = -1.0;
			int32 Steps = 0;
			bool bFine = true;
			for (double Far = -520.0; Far <= Long + 250.0 && bFine; Far += 5.0)
			{
				FHitResult Hit;
				const FVector P = A + Way * Far;
				if (!GetWorld()->LineTraceSingleByChannel(Hit, FVector(P.X, P.Y, Far == -520.0 ? 30000.0 : Last + 150.0), FVector(P.X, P.Y, Far == -520.0 ? -30000.0 : Last - 100.0), ECC_Visibility, Rule)) { bFine = false; break; }
				const double Z = Hit.ImpactPoint.Z, More = Z - Last;
				if (Far == -520.0) { First = Last = Z; continue; }
				if (More > 23.0 || More < -12.0 || Hit.bStartPenetrating) { bFine = false; }
				if (More > 9.0) { Steps++; if (Foot < -500.0 || Steps == 1) { Foot = Far; } }
				Last = Z;
			}
			if (!bFine || Steps < 6 || Last - First < 100.0) { continue; }
			Low = FVector(A.X, A.Y, First) - Way * 420.0;
			if (GetWorld()->SweepTestByChannel(Low + FVector(0, 0, 110), Low + Way * 380.0 + FVector(0, 0, 110), Way.ToOrientationQuat(), ECC_Vehicle, FCollisionShape::MakeBox(FVector(98, 26, 40)), Rule)) { continue; }
			Yaw = Way.Rotation().Yaw;
			Rises = Last - First;
			UE_LOG(LogBakuDrive, Display, TEXT("BikeTest: a stair of %d steps at x %.0f y %.0f"), Steps, A.X / 100.0, -A.Y / 100.0);
			return true;
		}
	}
	return false;
}

bool UBakuBikeTester::FindSea(FVector& At)
{
	const double Sea = CastChecked<ABakuDrivePawn>(GetOwner())->SeaAt();
	for (int32 k = 0; k < 4000; k++)
	{
		const FVector P = Game(Crosses[0].Mid) + FRotator(0.0, k * 137.5, 0.0).Vector() * (k * 60.0);
		FHitResult Hit;
		if (GetWorld()->LineTraceSingleByChannel(Hit, FVector(P.X, P.Y, 30000.0), FVector(P.X, P.Y, -30000.0), ECC_Visibility, FCollisionQueryParams(NAME_None, true)) && Hit.ImpactPoint.Z < Sea - 150.0) { At = Hit.ImpactPoint; return true; }
	}
	return false;
}

/** For a picture: from beside the bike, `Eye` as it sees it: ahead, right, up in cm. Without a picture folder nothing happens. */
void UBakuBikeTester::From(const FVector& Eye, float Wide)
{
	FString Shots;
	if (!FParse::Value(FCommandLine::Get(), TEXT("BakuShots="), Shots)) { return; }
	const ABakuBike* It = CastChecked<ABakuDrivePawn>(GetOwner())->GetBike();
	APlayerController* Hand = GetWorld()->GetFirstPlayerController();
	if (!View) { View = GetWorld()->SpawnActor<ACameraActor>(); View->GetCameraComponent()->bConstrainAspectRatio = false; }
	const FTransform Stands = It->Does() == ABakuBike::Lies ? FTransform(FRotator(0.0, It->YawNow(), 0.0), It->GetHull()->GetComponentLocation() - FVector(0, 0, 40)) : It->Stands();
	const FVector At = Stands.TransformPositionNoScale(Eye), To = Stands.TransformPositionNoScale(FVector(0, 0, 78));
	View->SetActorLocationAndRotation(At, (To - At).Rotation());
	View->GetCameraComponent()->SetFieldOfView(Wide);
	if (Hand->GetViewTarget() != View) { Hand->SetViewTarget(View); }
}

/** Back to what the player sees. */
void UBakuBikeTester::His()
{
	if (!View) { return; }
	APlayerController* Hand = GetWorld()->GetFirstPlayerController();
	if (Hand && Hand->GetPawn() && Hand->GetViewTarget() == View) { Hand->SetViewTarget(Hand->GetPawn()); }
}

void UBakuBikeTester::Finish()
{
	const double Mean = FrameSum / FMath::Max(Frames, 1.0);
	const ABakuBike* It = CastChecked<ABakuDrivePawn>(GetOwner())->GetBike();
	Check(YawRate < 235.0, FString::Printf(TEXT("the nose turns at most %.0f degrees a second, %.2f degrees in one picture (%s)"), YawRate, YawStep, *YawWhere));
	Check(YawJump < 60.0, FString::Printf(TEXT("and never jumps: from one picture to the next that changes by at most %.0f degrees a second (%s)"), YawJump, *JumpWhere));
	Check(Deepest < 9.0 && DeepTime < 0.6, FString::Printf(TEXT("a wheel was at most %.1f cm in the ground, %.2f s deeper than 3 cm"), Deepest, DeepTime));
	Check(It->Slowest < 6.0f, FString::Printf(TEXT("its own work takes %.2f ms of a picture, once %.2f"), It->Worked / FMath::Max(It->Ticks, int64(1)), It->Slowest));
	Notes.Add(FString::Printf(TEXT("  %.0f s ridden, %.0f m; a picture took %.1f ms, the longest %.0f ms (%s)"), Seconds, Ridden, Mean, FrameWorst, *FrameWhere));
	Notes.Insert(Bad ? FString::Printf(TEXT("BIKE FAILED, %d bad"), Bad) : bWhole && Part == LastPart ? FString(TEXT("BIKE OK")) : FString::Printf(TEXT("BIKE PART OK, not the whole ride: it ended in part %d of %d%s"), Part, LastPart, bWhole ? TEXT("") : TEXT(" and some were left out")), 0);
	FString File;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuReport="), File)) { FFileHelper::SaveStringToFile(FString::Join(Notes, TEXT("\n")) + TEXT("\n"), *File); }
	SetComponentTickEnabled(false);
	FPlatformMisc::RequestExit(false);
}

void UBakuBikeTester::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	ABakuBike* It = Car->GetBike();
	All += Delta;
	if (All < 5.0f) { return; }
	// -BakuBikeProbe="974,603": the ground round a place on the map, every surface from above, and no ride.
	FString Where, East, North;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuBikeProbe="), Where, false) && Where.Split(TEXT(","), &East, &North))
	{
		for (int32 y = 6; y >= -6; y--)
		{
			FString Row;
			for (int32 x = -6; x <= 6; x++)
			{
				const FVector P(( FCString::Atod(*East) + x * 2.0) * 100.0, -(FCString::Atod(*North) + y * 2.0) * 100.0, 0.0);
				FString Cell;
				double From = 30000.0;
				FHitResult Hit;
				for (int32 k = 0; k < 4 && GetWorld()->LineTraceSingleByChannel(Hit, FVector(P.X, P.Y, From), FVector(P.X, P.Y, -30000.0), ECC_Visibility, FCollisionQueryParams(NAME_None, true)); k++)
				{
					const UStaticMeshComponent* Mesh = Cast<UStaticMeshComponent>(Hit.GetComponent());
					Cell += FString::Printf(TEXT("%s%.2f%s"), k ? TEXT("/") : TEXT(""), Hit.ImpactPoint.Z / 100.0, Mesh ? *GetNameSafe(Mesh->GetStaticMesh()).Left(2) : TEXT("?"));
					From = Hit.ImpactPoint.Z - 2.0;
				}
				Row += FString::Printf(TEXT("%-24s"), *Cell);
			}
			Notes.Add(Row);
		}
		Finish();
		return;
	}
	if (!It) { Check(false, TEXT("there is no motorcycle beside the car")); Finish(); return; }
	Clock += Delta;
	Watch(Delta);
	// The road stays empty but where the test is about cars.
	if (Part > 0 && (Part < 11 || Part > 13) && FMath::FloorToInt32(All * 3.0f) != FMath::FloorToInt32((All - Delta) * 3.0f)) { Car->GetTraffic()->Clear(It->Stands().GetLocation(), 7000.0); }
	const double Kmh = It->Physics().speed * 3.6, Yaw = It->YawNow();
	const FVector Me = It->Stands().GetLocation();
	FString Spoil;
	FParse::Value(FCommandLine::Get(), TEXT("BakuBikeSpoil="), Spoil);

	switch (Part)
	{
	case 0:		// out of the car, to the bike, on it
		if (Mark == 0)
		{
			const FVector In = FTransform(FRotator(0.0, Car->GetActorRotation().Yaw, 0.0), Car->GetActorLocation()).InverseTransformPositionNoScale(Me);
			Check(FMath::Abs(In.Y) > 350.0, FString::Printf(TEXT("it waits %.1f m beside the car and %.1f m ahead of its middle: he can drive off both ways"), FMath::Abs(In.Y) / 100.0, In.X / 100.0));
		}
		if (Mark == 0) { Mark = 1; Check(Car->GetOut(), TEXT("he gets out of the car")); return; }
		if (Clock < 1.0f) { return; }
		if (Mark == 1)
		{
			Mark = 2;
			if (ABakuWalker* Who = Car->OnFoot())
			{
				const FTransform Stands = It->Stands();
				FVector Beside;
				for (const double Aside : { -95.0, 95.0 }) { if (Car->RoomBeside(Stands, FVector(-10.0, Aside, 0.0), Beside, It)) { Who->SetActorLocation(Beside, false, nullptr, ETeleportType::TeleportPhysics); break; } }
				From(FVector(260, 230, 130), 60.0f);
			}
			return;
		}
		if (Mark == 2 && Clock > 1.7f) { Mark = 3; Picture(TEXT("stands_beside_the_car")); }
		if (Clock < 2.0f) { return; }
		His();
		if (ABakuWalker* Who = Car->OnFoot())
		{
			// He looks at it, though the car is as near.
			if (Who->GetController()) { Who->GetController()->SetControlRotation((It->Stands().GetLocation() - Who->GetActorLocation()).Rotation()); }
			Who->GetIn();
		}
		Check(It->IsRidden() && Car->Here() == It, TEXT("F sets him on the motorcycle"));
		if (!It->IsRidden()) { Finish(); return; }
		Put(Game(Straight), YawOf(Straight, StraightTo), 0.0);
		// -BakuBikePart=22: from that part on.
		FParse::Value(FCommandLine::Get(), TEXT("BakuBikePart="), Part);
		if (Part) { bWhole = Part < 2; Part--; }
		Next();
		return;
	case 1:		// from standing to 100 on a straight street
		// First the pictures from near: it takes its time only when there is a folder for them.
		if (FString Shots; Round < 6 && FParse::Value(FCommandLine::Get(), TEXT("BakuShots="), Shots))
		{
			const FVector Eyes[] = { FVector(60, -300, 110), FVector(230, 170, 120), FVector(-230, -150, 130), FVector(110, -90, 135), FVector(20, 260, 60), FVector(-20, 0, 420) };
			It->Told(0.0f, 0.1f, 0.0f);
			From(Eyes[Round], 50.0f);
			if (Clock > 1.0f) { Picture(*FString::Printf(TEXT("near_%d"), Round)); Round++; Clock = 0.0f; }
			if (Round == 6) { His(); }
			return;
		}
		It->Told(1.0f, 0.0f, 0.0f);
		if (Mark == 0 && Kmh > 40.0 && Kmh < 47.0) { From(FVector(120, -330, 100), 55.0f); }
		if (Mark == 0 && Kmh > 46.0) { Mark = 1; Picture(TEXT("riding_50_beside")); }
		if (Kmh > 48.0) { His(); }
		if (Mark == 1 && Kmh > 60.0) { Mark = 2; Picture(TEXT("riding_60")); }
		if (Mark == 2 && Kmh > 97.0) { Mark = 3; Picture(TEXT("riding_100")); }
		if (Kmh > 100.0 || Clock > 14.0f)
		{
			Check(Car->GetHelp()->Offers().IsEmpty(), FString::Printf(TEXT("no word about getting on while he rides (\"%s\")"), *Car->GetHelp()->Offers()));
			Check(Kmh > 100.0 && Clock > 3.0f && Clock < 9.0f, FString::Printf(TEXT("0 to 100 km/h in %.1f s (the browser ride: 5.7)"), Clock));
			Check(FMath::Abs(Apart(Yaw, YawOf(Straight, StraightTo))) < 4.0 && It->HelpNow() > 0.95, FString::Printf(TEXT("the street holds it straight: %.1f degrees off, help %.2f"), Apart(Yaw, YawOf(Straight, StraightTo)), It->HelpNow()));
			if (Spoil == TEXT("yaw")) { It->SpoilYaw(25.0); }
			Best = 0.0; Spot = Me;
			Next();
		}
		return;
	case 2:		// a lane to the side and back, then a full stop
		It->Told(0.3f, 0.0f, Clock < 0.22f ? 1.0f : 0.0f);
		Best = FMath::Max(Best, FMath::Abs(Apart(YawOf(Straight, StraightTo), Yaw)));
		if (Mark == 0 && Clock > 0.3f) { Mark = 1; Picture(TEXT("lean")); }
		if (Clock > 1.8f)
		{
			const FVector Way = FRotator(0.0, YawOf(Straight, StraightTo), 0.0).Vector(), Off = Me - Spot;
			const double Moved = (Way.X * Off.Y - Way.Y * Off.X) / 100.0;
			Check(Moved > 0.8 && Moved < 4.0 && FMath::Abs(Apart(Yaw, YawOf(Straight, StraightTo))) < 2.5, FString::Printf(TEXT("a tap of 0.22 s at %.0f km/h moves it %.1f m to the right, and it is straight again (%.1f degrees)"), Kmh, Moved, Apart(Yaw, YawOf(Straight, StraightTo))));
			Spot = Me; Aim = Kmh;
			Next();
		}
		return;
	case 3:
		It->Told(0.0f, 1.0f, 0.0f);
		if (Mark == 0 && Clock > 0.4f) { Mark = 1; Picture(TEXT("brake")); }
		if (Kmh < 0.5 && Mark < 2)
		{
			Mark = 2;
			Check(true, FString::Printf(TEXT("stops from %.0f km/h in %.1f s and %.0f m"), Aim, Clock, FVector::Dist2D(Me, Spot) / 100.0));
			Spot = Me; Clock = 0.0f;
		}
		if (Mark == 2 && Clock > 3.0f)
		{
			const double Back = -((Me - Spot) | FRotator(0.0, Yaw, 0.0).Vector()) / 100.0;
			Check(Back > 2.0 && Back < 5.0, FString::Printf(TEXT("with the brake held he pushes it %.1f m back in 3 s"), Back));
			Put(Game(Bend), YawOf(Bend, BendTo), 45.0);
			Best = 0.0; Aim = 0.0; Spot = Me;
			Next();
		}
		return;
	case 4:		// through a bend with no key but the gas
		It->Told(Kmh < 45.0 ? 0.6f : 0.0f, 0.0f, 0.0f);
		Best = FMath::Max(Best, FMath::Abs(Apart(YawOf(Bend, BendTo), Yaw)));
		Aim = FMath::Max(Aim, FMath::Abs(It->StreetAside()) / 100.0);
		if (Mark == 0 && Clock > 4.0f) { Mark = 1; Picture(TEXT("bend")); }
		if (Clock > 7.5f)
		{
			Check(Best > 30.0 && Aim < 3.0 && It->HelpNow() > 0.9, FString::Printf(TEXT("the street leads it through a bend of %.0f degrees, at most %.1f m from the middle"), Best, Aim));
			Round = 0;
			Put(Game(Crosses[0].From), YawOf(Crosses[0].From, Crosses[0].Mid), 40.0);
			HelpLeast = 1.0; Best = 0.0;
			Next();
		}
		return;
	case 5:		// right into another street
	{
		const FCross& X = Crosses[Round];
		const FVector Mid = Game(X.Mid);
		const double Old = YawOf(X.From, X.Mid), New = YawOf(X.Mid, X.To), Way = Apart(Old, New) > 0.0 ? 1.0 : -1.0, To = ((Mid - Me) | FRotator(0.0, Old, 0.0).Vector()) / 100.0;
		if (Mark == 0 && To < 9.5) { Mark = 1; HelpLeast = 1.0; Best = Clock; }
		if (Mark == 1 && FMath::Abs(Apart(Yaw, New)) < 14.0) { Mark = 2; Best = Clock - Best; Clock = 0.0f; }
		if (Mark == 1 && Clock - Best > 0.35 && Side > 0.0) { Side = -1.0; Picture(TEXT("crossing")); }
		It->Told(Kmh < 38.0 ? 0.6f : 0.0f, 0.0f, Mark == 1 ? float(Way) : 0.0f);
		if ((Mark == 2 && Clock > 2.0f) || Clock > 14.0f)
		{
			Check(Mark == 2 && HelpLeast < 0.05, FString::Printf(TEXT("%s: turns 90 degrees in %.1f s, meanwhile the street lets go of it (help down to %.2f)"), X.Name, Best, HelpLeast));
			Check(FMath::Abs(Apart(Yaw, New)) < 5.0 && It->HelpNow() > 0.5, FString::Printf(TEXT("2 s later the new street holds it: %.1f degrees off, help %.2f, %.1f m from its middle"), Apart(Yaw, New), It->HelpNow(), It->StreetAside() / 100.0));
			Side = 1.0;
			if (++Round < int32(UE_ARRAY_COUNT(Crosses)))
			{
				Put(Game(Crosses[Round].From), YawOf(Crosses[Round].From, Crosses[Round].Mid), 40.0);
				HelpLeast = 1.0; Best = 0.0; Clock = 0.0f; Mark = 0;
				return;
			}
			It->Told(0.0f, 1.0f, 0.0f);
			if (!FindKerb(Spot, Aim, High)) { Check(false, TEXT("found no kerb to ride over")); Part = 7; Next(); return; }
			Kerb = High;
			Put(Spot, Aim, 18.0);
			High = 0.0; Best = It->Stands().GetLocation().Z;
			Next();
		}
		return;
	}
	case 6:		// up a kerb
	case 7:		// and down again, at an angle
		It->Told(Kmh < 16.0 ? 0.5f : 0.0f, 0.0f, 0.0f);
		High = FMath::Max(High, FMath::Abs(Me.Z - Best));
		if (Mark == 0 && Clock > 0.42f) { Mark = 1; Picture(Part == 6 ? TEXT("kerb_up") : TEXT("kerb_down")); }
		if (Clock > 1.75f || !It->IsRidden())
		{
			Check(It->IsRidden() && High > 0.6 * Kerb, FString::Printf(TEXT("rides %s a kerb of %.0f cm at %.0f km/h%s"), Part == 6 ? TEXT("up") : TEXT("down at 35 degrees"), Kerb, Kmh, It->IsRidden() ? TEXT("") : TEXT(": fell")));
			if (Part == 6)
			{
				const FVector Up = Me;
				Put(Up, Aim + 180.0 + 35.0, 14.0);
				Best = It->Stands().GetLocation().Z; High = 0.0;
				Next();
				return;
			}
			// The street may have been laid anew, a metre or two higher.
			FHitResult Road;
			const FVector Foot = Game(Hill);
			Put(GetWorld()->LineTraceSingleByChannel(Road, Foot + FVector(0, 0, 400), Foot - FVector(0, 0, 400), ECC_Vehicle) ? FVector(Road.ImpactPoint) : Foot, YawOf(Hill, HillTo), 20.0);
			Best = It->Stands().GetLocation().Z;
			Next();
		}
		return;
	case 8:		// up a steep street
		It->Told(1.0f, 0.0f, 0.0f);
		if (Mark == 0 && Clock > 1.5f) { Mark = 1; Picture(TEXT("hill")); }
		if (Clock > 4.0f)
		{
			Check(Me.Z - Best > 300.0 && Kmh > 35.0, FString::Printf(TEXT("climbs %.1f m in 4 s and goes %.0f km/h"), (Me.Z - Best) / 100.0, Kmh));
			It->Told(0.0f, 1.0f, 0.0f);
			if (!FindWall(Spot, Aim, Side)) { Check(false, TEXT("found no wall to touch")); Part = 11; Next(); return; }
			Put(Spot, Aim + 12.0, 40.0);
			Best = High = 0.0;
			Next();
		}
		return;
	case 9:		// a flat touch of a wall
		It->Told(0.3f, 0.0f, 0.0f);
		if (It->Bumps > Bumps && Mark == 0) { Mark = 1; Best = It->Blow; High = Kmh; Picture(TEXT("scrape")); }
		if (Clock > 1.5f)
		{
			Check(It->IsRidden() && Mark == 1 && Kmh > 12.0, FString::Printf(TEXT("a flat touch of a wall (%.1f m/s into it, %s) scrapes: still on it, %.0f km/h of %.0f"), Best, *It->Touched, Kmh, High));
			Put(Spot + FRotator(0.0, Aim, 0.0).Vector() * 350.0 + FRotator(0.0, Aim - 90.0, 0.0).Vector() * 60.0, Aim + 62.0, 36.0);
			Next();
		}
		return;
	case 10:	// straight into it
		It->Told(0.0f, 0.0f, 0.0f);
		if (Mark == 0 && It->Does() == ABakuBike::Lies) { Mark = 1; Best = Clock; Check(It->Blow > 4.5f, FString::Printf(TEXT("%.1f m/s into a wall throws him off"), It->Blow)); }
		if (Mark == 1 && Clock > Best + 0.35 && High != -7.0) { High = -7.0; Picture(TEXT("falling")); }
		if (Mark == 1 && Clock > Best + 1.7) { From(FVector(-60, -380, 190), 60.0f); }
		if (Mark == 1 && Clock > Best + 2.0) { Mark = 2; Picture(TEXT("fallen")); }
		if (Mark == 2 && Clock > Best + 2.3) { His(); }
		if (Mark == 0 && Clock > 3.0f) { Check(false, FString::Printf(TEXT("he rode into a wall and did not fall, %.1f m/s"), It->Blow)); Finish(); return; }
		if (Mark == 2 && Clock > Best + 4.5)
		{
			Mark = 3;
			ABakuWalker* Who = Car->OnFoot();
			Check(Who != nullptr, TEXT("some seconds later he stands on his feet"));
			Picture(TEXT("on_foot"));
			if (!Who) { Finish(); return; }
			const double Far = Car->ToBike(Who->GetActorLocation()) / 100.0;
			Who->GetIn();
			Check(It->IsRidden(), FString::Printf(TEXT("F lifts it up again (it lay %.1f m from him) and he sits on it"), Far));
			if (!It->IsRidden()) { Finish(); return; }
			Clock = 0.0f; Best = 100.0;
		}
		if (Mark == 3 && Clock > 1.5f)
		{
			const FVector Up = It->GetHull()->GetUpVector();
			Check(Up.Z > 0.95, FString::Printf(TEXT("and it stands upright (%.2f)"), Up.Z));
			It->Renew();
			bFresh = true;
			Next();
		}
		return;
	case 11:	// R put it on a road: off with F, on again
		if (Mark == 0 && Clock > 0.5f)
		{
			Mark = 1;
			Check(It->OnStreet() && FMath::Abs(Me.Z - AtWas.Z) < 50.0, TEXT("R puts it on a street"));
			It->Door();
			From(FVector(150, 300, 110), 50.0f);
			Check(Car->OnFoot() != nullptr && !It->IsRidden(), TEXT("F gets off"));
		}
		if (Mark == 1 && Clock > 2.0f)
		{
			Mark = 2;
			Picture(TEXT("parked"));
			Mark = 3;
		}
		if (Mark == 3 && Clock > 2.3f)
		{
			His();
			if (ABakuWalker* Who = Car->OnFoot()) { Who->GetIn(); }
			Check(It->IsRidden(), TEXT("and on again"));
			if (!It->IsRidden()) { Finish(); return; }
			Next();
		}
		if (Clock > 6.0f) { Check(false, TEXT("on and off did not end")); Finish(); }
		return;
	case 12:	// into the traffic
	{
		if (Mark == 0)
		{
			Put(Game(Straight), YawOf(Straight, StraightTo), 0.0);
			if (Clock < 7.0f) { It->Told(0.0f, 0.2f, 0.0f); return; }
			const UBakuTraffic::FCar* Prey = nullptr;
			double Near = 40000.0;
			for (const UBakuTraffic::FCar& One : Car->GetTraffic()->All())
			{
				const double Far = FVector::Dist(One.Body->GetComponentLocation(), Me);
				if (!One.bHit && !One.bLeft && One.V > 3.0f && Far < Near) { Near = Far; Prey = &One; }
			}
			if (!Prey)
			{
				if (Clock < 20.0f) { return; }
				Check(!FParse::Param(FCommandLine::Get(), TEXT("BakuTraffic")), TEXT("no car on the road to run into"));
				Part = 13; Next();
				return;
			}
			Mark = 1; Clock = 0.0f;
			const FVector Way = Prey->Body->GetForwardVector().GetSafeNormal2D();
			Put(Prey->Body->GetComponentLocation() - Way * (Prey->Half.X + 900.0) - FVector(0, 0, Prey->Half.Z), Way.Rotation().Yaw, Prey->V * 3.6 + 32.0);
			Best = Prey->Who;
			Bumps = It->Bumps;
			return;
		}
		It->Told(1.0f, 0.0f, 0.0f);
		if (Mark == 1 && It->Bumps > Bumps) { Mark = 2; Picture(TEXT("traffic")); High = It->Blow; Clock = 0.0f; }
		if ((Mark == 2 && Clock > 1.0f) || Clock > 8.0f)
		{
			const UBakuTraffic::FCar* Prey = Car->GetTraffic()->All().FindByPredicate([this](const UBakuTraffic::FCar& C) { return C.Who == uint32(Best); });
			Check(Mark == 2 && (!Prey || Prey->bHit), FString::Printf(TEXT("ran into the back of a car, %.1f m/s: %s, and the car is shoved"), High, It->Does() == ABakuBike::Lies ? TEXT("he fell") : TEXT("he stayed on")));
			Next();
		}
		return;
	}
	case 13:	// into the flank of a car that drives by
	{
		if (Mark == 0)
		{
			const UBakuTraffic::FCar* Prey = nullptr;
			double Near = 60000.0;
			for (const UBakuTraffic::FCar& One : Car->GetTraffic()->All())
			{
				const double Far = FVector::Dist(One.Body->GetComponentLocation(), Me);
				if (!One.bHit && !One.bLeft && One.V > 3.0f && One.Who != uint32(Best) && Far < Near) { Near = Far; Prey = &One; }
			}
			if (!Prey) { if (Clock > 12.0f) { Check(false, TEXT("no second car to run into")); Next(); } return; }
			Mark = 1; Clock = 0.0f;
			const FVector Way = Prey->Body->GetForwardVector().GetSafeNormal2D(), Right(-Way.Y, Way.X, 0.0);
			Best = Prey->Who;
			// From the side where there is room: both are there after 0.35 s.
			const FVector Meet = Prey->Body->GetComponentLocation() + Way * (Prey->V * 100.0 * 0.35);
			FCollisionQueryParams Rule(NAME_None, false, It);
			Rule.AddIgnoredComponent(Prey->Body.Get());
			const double Flank = GetWorld()->SweepTestByChannel(Meet, Meet - Right * 600.0, FQuat::Identity, ECC_Vehicle, FCollisionShape::MakeSphere(35.0f), Rule) ? 1.0 : -1.0;
			Put(Meet + Right * (Flank * (Prey->Half.Y + 440.0)) - FVector(0, 0, Prey->Half.Z), (Right * -Flank).Rotation().Yaw, 36.0);
			Bumps = It->Bumps;
			return;
		}
		It->Told(0.2f, 0.0f, 0.0f);
		if (Mark == 1 && It->Bumps > Bumps) { Mark = 2; High = It->Blow; Clock = 0.0f; }
		if (Mark == 2 && Clock > 0.45f) { Mark = 3; Picture(TEXT("into_a_car")); }
		if ((Mark == 3 && Clock > 1.0f) || Clock > 4.0f)
		{
			Check(Mark == 3 && High > 4.5 && It->Does() == ABakuBike::Lies, FString::Printf(TEXT("into the flank of a car, %.1f m/s (%s): %s"), High, *It->Touched, It->Does() == ABakuBike::Lies ? TEXT("he fell") : TEXT("he stayed on")));
			Next();
		}
		return;
	}
	case 14:	// along a busy pavement
	{
		UBakuPeople* People = Car->GetPeople();
		if (Mark == 0)
		{
			FVector At, Way;
			// One with nothing standing on it for 25 m.
			bool bFree = false;
			for (int32 k = Walks; k < 90 && !bFree && People && People->Busy(k, At, Way); k++) { Walks = k + 1; bFree = !GetWorld()->SweepTestByChannel(At + FVector(0, 0, 100), At + Way * 2500.0 + FVector(0, 0, 100), Way.ToOrientationQuat(), ECC_Vehicle, FCollisionShape::MakeBox(FVector(90, 45, 45)), FCollisionQueryParams(NAME_None, false, It)); }
			if (!bFree) { Check(!FParse::Param(FCommandLine::Get(), TEXT("BakuPeople")), TEXT("no people on the pavements")); Next(); return; }
			Mark = 1; Clock = 0.0f;
			Put(At, Way.Rotation().Yaw, 0.0);
			People->Fill();
			return;
		}
		It->Told(Clock > 1.0f && Kmh < 25.0 ? 0.5f : 0.0f, 0.0f, 0.0f);
		if (Mark == 1 && Clock > 1.0f) { Mark = 2; Best = People->Dodged; People->Least = 1.0e6f; Spot = Me; }
		if (Mark == 2 && Clock > 3.0f) { Mark = 3; Picture(TEXT("people")); }
		// Nobody was in his way: another pavement.
		if (Clock > 7.0f && People->Dodged <= Best && It->IsRidden() && ++Round < 5) { Mark = 0; Clock = 0.0f; return; }
		if (Clock > 7.0f)
		{
			Round = 0;
			Check(People->Least > 0.0f && People->Dodged > Best, FString::Printf(TEXT("%.0f m along a busy pavement: %.0f people jump aside, the nearest is %.0f cm from the bike; %s"), FVector::Dist2D(Me, Spot) / 100.0, People->Dodged - Best, People->Least, It->IsRidden() ? TEXT("he is still on it") : *(TEXT("he fell at ") + It->Touched)));
			Next();
		}
		return;
	}
	case 15:	// up a stair
	case 16:	// and down
		if (Mark == 0)
		{
			Mark = 1; Clock = 0.0f;
			if (Part == 15 && !FindStair(Spot, Aim, High)) { Check(false, TEXT("found no stair to ride on")); Part = 16; Next(); return; }
			Put(Spot, Aim, Part == 15 ? 22.0 : 14.0);
			Best = It->Stands().GetLocation().Z; Side = 0.0; Bumps = It->Bumps;
			return;
		}
		It->Told(Kmh < (Part == 15 ? 20.0 : 13.0) ? 0.7f : 0.0f, 0.0f, 0.0f);
		Side = FMath::Max(Side, FMath::Abs(Me.Z - Best));
		if (Mark == 1 && Side > High * 0.5) { Mark = 2; Picture(Part == 15 ? TEXT("stairs_up") : TEXT("stairs_down")); }
		if (Side > High * 0.93 || Clock > 6.0f || !It->IsRidden())
		{
			Check(It->IsRidden() && Side > High * 0.8, FString::Printf(TEXT("rides %s a stair of %.1f m: %.1f m in %.1f s, %.0f km/h at the end%s"), Part == 15 ? TEXT("up") : TEXT("down"), High / 100.0, Side / 100.0, Clock, Kmh, It->IsRidden() ? TEXT("") : *(TEXT(", fell at ") + It->Touched)));
			if (Part == 15) { Spot = Me + FRotator(0.0, Aim, 0.0).Vector() * 150.0; Aim += 180.0; }
			Next();
			if (Part == 17) { Round = 0; }
		}
		return;
	case 17:	// the feel in numbers, beside moto/FEEL.md: the key held for 0.6 s at 50 and 0.42 s at 100: more there and he is over at the wall
	{
		const double V = Round ? 100.0 : 50.0, Till = Round ? 1.42 : 1.6, Street = YawOf(Straight, StraightTo), Leans = FMath::RadiansToDegrees(It->Physics().lean), Shown = FMath::RadiansToDegrees(It->Physics().shownLean);
		if (Mark == 0) { Mark = 1; Clock = 0.0f; 
			// Where no street goes off to the right for a while, and from the left lanes: there is room for it.
			const FVector Way = FRotator(0.0, Street, 0.0).Vector();
			FVector At = Game(Straight);
			for (int32 k = 0; k < 40; k++)
			{
				bool bFree = true;
				for (double Far = 0.0; Far < 9000.0 && bFree; Far += 700.0) { bFree = !Car->GetHelp()->Streets.Leaves(Game(Straight) + Way * (k * 1000.0 + Far), Street, 1.0, 1500.0); }
				if (bFree) { At = Game(Straight) + Way * (k * 1000.0); break; }
			}
			At += FVector(Way.Y, -Way.X, 0.0) * 450.0;
			FHitResult Floor;
			if (GetWorld()->LineTraceSingleByChannel(Floor, At + FVector(0, 0, 250), At - FVector(0, 0, 400), ECC_Visibility, FCollisionQueryParams(NAME_None, true, It))) { At.Z = Floor.ImpactPoint.Z; }
			Put(At, Street, V);
			Best = High = Rise = Side = 0.0; Spot = Me;
			return;
		}
		It->Told(Kmh < V ? 0.4f : 0.0f, 0.0f, Clock > 1.0f && Clock < Till ? 1.0f : 0.0f);
		if (Clock > 1.0f && Clock < Till)
		{
			if (Leans > 30.0 && Rise == 0.0) { Rise = Clock - 1.0; }
			Best = FMath::Max(Best, Leans); High = FMath::Max(High, Shown); Side = FMath::Max(Side, FMath::Abs(It->Physics().speed * FMath::Sin(FMath::DegreesToRadians(Apart(Street, Yaw)))));
		}
		if (Round == 0 && Clock > 1.2f && Clock < 1.45f) { From(FVector(330, 20, 90), 50.0f); } else { His(); }
		if (Mark == 1 && Clock > 1.35f) { Mark = 2; Picture(Round ? TEXT("leaning_100") : TEXT("leaning_50")); }
		if (Clock > Till + 0.05 && ((FMath::Abs(Apart(Street, Yaw)) < 2.0 && FMath::Abs(Leans) < 3.0) || Clock > 5.0f))
		{
			const double Straightens = Clock - Till;
			Check(Best > (Round ? 34.0 : 28.0) && Best < 42.0 && Rise > 0.05 && Rise < 0.35 && Straightens < 1.6 && Side < 13.5, FString::Printf(TEXT("at %.0f km/h: leans %.0f degrees (FEEL: 38 at most), 30 of them after %.2f s (about 0.2), one sees %.0f; goes %.1f m/s aside (13 at most); let go, it is straight after %.2f s (0.5 to 1)"), V, Best, Rise, High, Side, Straightens));
			Mark = 0;
			if (++Round > 1) { Round = 0; Next(); }
		}
		return;
	}
	case 18:	// how high the nose goes: by full gas alone, then pulled
	{
		if (Mark == 0) { Mark = 1; Clock = 0.0f; Put(Game(Straight), YawOf(Straight, StraightTo), 28.0); Best = 0.0; return; }
		It->Told(1.0f, 0.0f, 0.0f, Round == 1);
		const double Up = FMath::RadiansToDegrees(It->Physics().wheelie);
		Best = FMath::Max(Best, Up);
		if (Mark == 1 && Round == 1 && Up > 20.0) { Mark = 2; Picture(TEXT("wheelie")); }
		if (Clock > 3.0f)
		{
			Check(It->IsRidden() && Best < (Round ? 39.5 : 12.5), FString::Printf(TEXT("%s the nose goes up %.0f degrees (FEEL: %d at most)"), Round ? TEXT("pulled") : TEXT("by full gas alone"), Best, Round ? 38 : 11));
			Mark = 0;
			if (++Round > 1) { Round = 0; Next(); }
		}
		return;
	}
	case 19:	// out of the rider's eyes, straight and leaning; and no wall between the camera behind and him
	{
		const double Street = YawOf(Straight, StraightTo);
		if (Mark == 0) { Mark = 1; Clock = 0.0f; Put(Game(Straight), Street, 60.0); It->Eyes(true); return; }
		It->Told(Kmh < 60.0 ? 0.5f : 0.0f, 0.0f, Clock > 2.0f && Clock < 2.45f ? -1.0f : 0.0f);
		if (Mark == 1 && Clock > 1.5f) { Mark = 2; Picture(TEXT("eyes")); Check(FMath::Abs(It->EyeAt().Z - Me.Z - 139.0) < 8.0, FString::Printf(TEXT("the rider's eyes are %.0f cm over the road (FEEL: 139)"), It->EyeAt().Z - Me.Z)); }
		if (Mark == 2 && Clock > 2.4f) { Mark = 3; Picture(TEXT("eyes_leaning")); }
		if (Clock > 3.2f)
		{
			It->Eyes(false);
			if (!FindWall(Spot, Aim, Side)) { Check(false, TEXT("found no wall for the camera")); Part = 20; Next(); return; }
			// Its back to the wall: the camera wants to be four metres inside the house.
			Put(Spot + FRotator(0.0, Aim, 0.0).Vector() * 350.0 + FRotator(0.0, Aim - 90.0, 0.0).Vector() * 70.0, Aim - 90.0, 0.0);
			Next();
		}
		return;
	}
	case 20:
		It->Told(0.0f, 0.1f, 0.0f);
		if (Clock > 1.2f)
		{
			FHitResult Wall;
			const bool bHidden = GetWorld()->LineTraceSingleByChannel(Wall, Me + FVector(0, 0, 130), It->EyeAt(), ECC_Visibility, FCollisionQueryParams(NAME_None, true, It));
			Check(!bHidden, FString::Printf(TEXT("with its back to a wall the camera stays before it, %.1f m from him"), FVector::Dist(Me + FVector(0, 0, 130), It->EyeAt()) / 100.0));
			Picture(TEXT("back_to_a_wall"));
			Next();
		}
		return;
	case 21:	// into the sea: back to dry land
		if (Mark == 0)
		{
			Mark = 1; Clock = 0.0f;
			if (!FindSea(Spot)) { Check(false, TEXT("found no deep water near")); Next(); return; }
			Best = Spot.Z;
			It->StandAt(Spot, 0.0);
			bFresh = true;
			return;
		}
		It->Told(0.0f, 0.1f, 0.0f);
		if (Clock > 1.6f)
		{
			Check(Me.Z > Car->SeaAt() + 50.0 && FVector::Dist2D(Me, Spot) > 1000.0, FString::Printf(TEXT("out of the sea (%.1f m deep) it is put back on dry land, %.0f m away"), (Car->SeaAt() - Best) / 100.0, FVector::Dist2D(Me, Spot) / 100.0));
			Next();
		}
		bFresh = true;
		return;
	case 22:	// a second fall, 50 m after the first: it lies where it fell, not where it lay before
	{
		const double Street = YawOf(Straight, StraightTo);
		if (Mark == 0) { Mark = 1; Clock = 0.0f; Put(Game(Straight), Street, 40.0); return; }
		It->Told(Kmh < 45.0 ? 0.6f : 0.0f, 0.0f, 0.0f);
		if (Mark == 1 && Clock > 0.5f) { Mark = 2; Clock = 0.0f; It->Topple(); return; }
		if (Mark == 2 && Car->OnFoot())
		{
			Car->OntoTheBike();
			It->SpoilYaw(Street - It->YawNow());
			Mark = 3; Clock = 0.0f; Spot = It->Stands().GetLocation(); bFresh = true;
			return;
		}
		if (Mark == 3 && (FVector::Dist2D(Me, Spot) > 5000.0 || Clock > 12.0f)) { Mark = 4; Clock = 0.0f; Aim = FVector::Dist2D(Me, Spot) / 100.0; Spot = Me; It->Topple(); return; }
		if ((Mark == 4 && Clock > 0.3f) || Clock > 20.0f)
		{
			const double Off = FVector::Dist2D(It->Lying(), Spot) / 100.0;
			Check(Mark == 4 && Aim > 45.0 && Off < 9.0, FString::Printf(TEXT("%.0f m after the first fall it falls again and lies %.1f m from there"), Aim, Off));
			Next();
		}
		return;
	}
	case 23:	// it falls into the sea
	{
		if (Mark == 0)
		{
			Mark = 1; Clock = 0.0f;
			if (!FindSea(Spot)) { Check(false, TEXT("found no deep water to fall into")); Next(); return; }
			Put(Spot, 0.0, 0.0);
			It->Topple();
			return;
		}
		bFresh = true;
		if (Clock > 6.0f)
		{
			const double Up = It->Does() == ABakuBike::Lies ? It->Lying().Z : Me.Z;
			Check(Up > Car->SeaAt() + 50.0 && Car->Here()->GetActorLocation().Z > Car->SeaAt(), FString::Printf(TEXT("fallen into the sea: 6 s later it is %.1f m over the water, and so is he (%.1f)"), (Up - Car->SeaAt()) / 100.0, (Car->Here()->GetActorLocation().Z - Car->SeaAt()) / 100.0));
			Next();
		}
		return;
	}
	case 24:	// R while he lies
	case 25:	// no room to get up, and he does not press R
		if (Mark == 0) { Mark = 1; Clock = 0.0f; Put(Game(Straight), YawOf(Straight, StraightTo), 40.0); It->bNoRoom = Part == 25; It->Topple(); return; }
		if (Part == 24 && Mark == 1 && Clock > 0.6f) { Mark = 2; It->Renew(); }
		if (Clock > (Part == 24 ? 1.2f : 9.0f))
		{
			It->bNoRoom = false;
			Check(It->Does() != ABakuBike::Lies && It->GetHull()->GetUpVector().Z > 0.95 && (Car->OnFoot() || It->IsRidden()), FString::Printf(TEXT("%s: it stands again (upright %.2f) and %s"), Part == 24 ? TEXT("R while he lies") : TEXT("no room to get up"), It->GetHull()->GetUpVector().Z, Car->OnFoot() ? TEXT("he is beside it") : It->IsRidden() ? TEXT("he sits on it") : TEXT("HE STILL LIES")));
			bFresh = true;
			Next();
		}
		return;
	case 26:	// he drives his car into it
	{
		const FTransform Its(FRotator(0.0, Car->GetActorRotation().Yaw, 0.0), Car->GetActorLocation());
		if (Mark == 0)
		{
			Mark = 1; Clock = 0.0f;
			Put(Car->GetActorLocation() + Its.TransformVectorNoScale(FVector(0, 420, 0)), Its.Rotator().Yaw, 0.0);
			It->Door();
			if (ABakuWalker* Who = Car->OnFoot())
			{
				FVector Beside;
				for (const FVector& Try : { FVector(10, -150, 0), FVector(-60, -160, 0), FVector(10, 150, 0) }) { if (Car->RoomBeside(Its, Try, Beside, It)) { Who->SetActorLocation(Beside, false, nullptr, ETeleportType::TeleportPhysics); break; } }
				if (Who->GetController()) { Who->GetController()->SetControlRotation((Car->GetActorLocation() - Who->GetActorLocation()).Rotation()); }
				Who->GetIn();
			}
			if (!Car->IsDriven()) { Check(false, TEXT("he does not get back into the car")); Next(); return; }
			// Across before the nose.
			It->StandAt(Car->GetActorLocation() + Its.TransformVectorNoScale(FVector(760, 0, 0)), Its.Rotator().Yaw + 90.0);
			Spot = It->Stands().GetLocation();
			return;
		}
		bFresh = true;
		if (Mark == 1 && Clock > 0.4f) { Mark = 2; Clock = 0.0f; Car->GetMesh()->SetPhysicsLinearVelocity(Its.TransformVectorNoScale(FVector(1000, 0, 0))); }
		if (Mark == 2) { Car->DoThrottle(0.6f); }
		if (Mark == 2) { Best = Clock < 0.05f ? 0.0 : Best; if (It->Does() == ABakuBike::Lies && Best == 0.0) { Best = Clock; } if (Clock > 0.95f && Side != -5.0) { Side = -5.0; Aim = Car->GetVelocity().Size2D() / 100.0; Picture(TEXT("car_hits_it")); } }
		if (Clock > 2.5f)
		{
			Side = 1.0;
			Car->DoThrottle(0.0f);
			Check(It->Does() == ABakuBike::Lies && !It->HasPlayer() && !Car->Rides() && Car->IsDriven() && Aim > 7.0, FString::Printf(TEXT("his car hits the parked bike at 10 m/s: %s, the car still goes %.1f m/s, and %s"), It->Does() == ABakuBike::Lies ? TEXT("it is knocked over") : TEXT("IT STANDS LIKE A WALL"), Aim, It->HasPlayer() ? TEXT("THE GAME THINKS HE IS ON IT") : TEXT("nobody is thrown off it")));
			Next();
		}
		return;
	}
	case 27:	// at night
		if (Mark == 0)
		{
			Mark = 1; Clock = 0.0f;
			if (UBakuNight* Night = GetWorld()->GetSubsystem<UBakuNight>()) { Night->Set(23.0); }
			Put(Game(Straight), YawOf(Straight, StraightTo), 0.0);
			return;
		}
		It->Told(Clock > 3.0f && Kmh < 50.0 ? 0.6f : 0.0f, Clock < 3.0f ? 0.2f : Clock > 6.5f ? 0.6f : 0.0f, 0.0f);
		if (Mark == 1 && Clock > 2.5f) { Mark = 2; Picture(TEXT("night_standing")); }
		if (Mark == 2 && Clock > 2.8f && Clock < 3.4f) { From(FVector(330, -170, 90), 55.0f); }
		if (Mark == 2 && Clock > 3.2f && Side > -7.0) { Side = -7.0; Picture(TEXT("night_front")); }
		if (Mark == 2 && Clock > 3.5f) { His(); }
		if (Mark == 2 && Clock > 5.2f && Side == -7.0) { Side = -8.0; It->Eyes(true); }
		if (Mark == 2 && Clock > 5.6f && Side == -8.0) { Side = -9.0; Picture(TEXT("night_eyes")); }
		if (Mark == 2 && Clock > 5.8f && Side == -9.0) { Side = -10.0; It->Eyes(false); }
		if (Mark == 2 && Clock > 6.3f) { Mark = 3; Picture(TEXT("night_riding")); }
		if (Mark == 3 && Clock > 6.8f) { Mark = 4; Picture(TEXT("night_brake")); }
		if (Clock > 7.5f)
		{
			Check(UBakuNight::In(GetWorld()) > 0.9f, FString::Printf(TEXT("it is night (%.1f)"), UBakuNight::In(GetWorld())));
			Finish();
		}
		return;
	default: Finish();
	}
}
