#include "BakuWalkTester.h"
#include "BakuHelp.h"
#include "BakuPeople.h"
#include "Components/BoxComponent.h"
#include "BakuBody.h"
#include "BakuCrowd.h"
#include "BakuDrive.h"
#include "BakuDrivePawn.h"
#include "BakuDriving.h"
#include "BakuTraffic.h"
#include "BakuWalker.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "UnrealClient.h"

namespace { constexpr int32 Kinds = 12; }

UBakuWalkTester::UBakuWalkTester() { PrimaryComponentTick.bCanEverTick = true; PrimaryComponentTick.TickGroup = TG_PrePhysics; }

void UBakuWalkTester::Check(bool bFine, const FString& What)
{
	Notes.Add((bFine ? TEXT("  good  ") : TEXT("  BAD   ")) + What);
	Bad += !bFine;
}

void UBakuWalkTester::Picture(const TCHAR* What)
{
	FString Shots;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuShots="), Shots)) { FScreenshotRequest::RequestScreenshot(Shots / FString::Printf(TEXT("%02d_%s_%s.png"), Tried, *Name, What), false, false); }
}

bool UBakuWalkTester::Next()
{
	const ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	const UBakuTraffic* Street = Car->GetTraffic();
	const FVector Me = Car->Here()->GetActorLocation();
	double Best = 1.0e12;
	FString Which;
	FCollisionQueryParams Rule(NAME_None, false, Car);
	for (TActorIterator<ABakuCrowd> It(GetWorld()); It; ++It)
	{
		if (!Street->Parks(It->Copies) || Done.Contains(It->Copies->GetStaticMesh()->GetName())) { continue; }
		for (int32 i = 0; i < It->Copies->GetInstanceCount(); i++)
		{
			FTransform At;
			It->Copies->GetInstanceTransform(i, At, true);
			const double Far = FVector::Dist2D(At.GetLocation(), Me);
			if (Far > 60000.0 || Far >= Best) { continue; }
			UBakuTraffic::FFound Found;
			if (!Street->Nearest(At.GetLocation() + FVector(0, 0, 60), 40.0, Found) || Found.Copy != i) { continue; }
			if (!Street->Nearest(Found.Stands.TransformPositionNoScale(FVector(0, -Found.Half.Y - 70.0, 100.0)), 170.0, Found) || Found.Copy != i) { continue; }	// another one is nearer to that spot
			// Room to stand at its left, and some metres of free road before it.
			const FVector Beside = Found.Stands.TransformPositionNoScale(FVector(0, -Found.Half.Y - 70.0, 100.0)), Nose = Found.Stands.TransformPositionNoScale(FVector(Found.Half.X + 60.0, 0, 90.0));
			if (GetWorld()->OverlapBlockingTestByChannel(Beside, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(32.0f, 88.0f), Rule)) { continue; }
			if (GetWorld()->SweepTestByChannel(Nose, Nose + Found.Stands.GetUnitAxis(EAxis::X) * 1500.0, Found.Stands.GetRotation(), ECC_Vehicle, FCollisionShape::MakeBox(FVector(20, 90, 40)), Rule)) { continue; }
			Best = Far; Which = It->Copies->GetStaticMesh()->GetName(); Goal = Beside; Stood = Found.Stands;
		}
	}
	Name = Which;
	return !Which.IsEmpty();
}

void UBakuWalkTester::Roads()
{
	const ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	FCollisionQueryParams Rule(NAME_None, false, Car);
	FRandomStream Dice(11);
	int32 Asked = 0, None = 0, On = 0;
	for (TActorIterator<ABakuCrowd> It(GetWorld()); It; ++It)
	{
		if (!Car->GetTraffic()->Parks(It->Copies)) { continue; }
		const int32 Num = It->Copies->GetInstanceCount();
		for (int32 i = 0; i < 12 && Num; i++)
		{
			FTransform At, Spot;
			It->Copies->GetInstanceTransform(Dice.RandRange(0, Num - 1), At, true);
			Asked++;
			if (!Car->GetHelp()->RoadNear(At.GetLocation(), Dice.FRandRange(0.0f, 360.0f), Spot, 0.0f)) { None++; continue; }
			// What is under the wheels: the street, or the roof of a car?
			bool bRoof = false;
			for (const double x : { -130.0, 0.0, 130.0 })
			{
				FHitResult Under;
				const FVector Here = Spot.TransformPositionNoScale(FVector(x, 0.0, 60.0));
				const ABakuCrowd* Crowd = GetWorld()->LineTraceSingleByChannel(Under, Here, Here - FVector(0.0, 0.0, 400.0), ECC_Visibility, Rule) ? Cast<ABakuCrowd>(Under.GetActor()) : nullptr;
				bRoof |= Crowd && Car->GetTraffic()->Parks(Crowd->Copies);
			}
			if (bRoof || GetWorld()->OverlapBlockingTestByChannel(Spot.GetLocation() + FVector(0.0, 0.0, 60.0), Spot.GetRotation(), ECC_Vehicle, FCollisionShape::MakeBox(FVector(225.0, 95.0, 40.0)), Rule))
			{
				if (On++ < 5) { Notes.Add(FString::Printf(TEXT("    not free: x %.0f y %.0f"), Spot.GetLocation().X / 100.0, -Spot.GetLocation().Y / 100.0)); }
			}
		}
	}
	Check(On == 0 && Asked > 60, FString::Printf(TEXT("R at %d parked cars: %d times onto something that stands there, %d times no street near"), Asked, On, None));
}

void UBakuWalkTester::Finish()
{
	bDone = true;
	const FString Answer = FString::Join(Notes, TEXT("\n")) + FString::Printf(TEXT("\n%d kinds of cars driven, %d things bad\nWALK %s\n"), Tried, Bad, Bad == 0 && (Tried >= Kinds || Step == EStep::Taken) ? TEXT("OK") : TEXT("FAILED"));
	FString File;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuReport="), File)) { FFileHelper::SaveStringToFile(Answer, *File); }
	UE_LOG(LogBakuDrive, Display, TEXT("%s"), *Answer);
	FPlatformMisc::RequestExit(false);
}

void UBakuWalkTester::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	if (bDone || GetWorld()->GetTimeSeconds() < 3.0) { return; }
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	UBakuTraffic* Street = Car->GetTraffic();
	ABakuWalker* Who = Car->OnFoot();
	Clock += Delta;
	const float Speed = Car->GetVelocity().Size() / 100.0f;
	switch (Step)
	{
	case EStep::Settle:
		if (Clock > 1.5f) { Own = Car->GetBody()->Stands(); Go(EStep::Out); }
		break;
	case EStep::Out:
		if (!Who)
		{
			Check(Car->GetOut(), TEXT("got out of the own car"));
			if (!Car->OnFoot()) { Finish(); }
			return;
		}
		if (Clock > 1.5f)
		{
			Check(Who->GetCharacterMovement()->IsMovingOnGround(), FString::Printf(TEXT("stands on the ground, %.1f m from the middle of the car"), FVector::Dist2D(Who->GetActorLocation(), Car->GetActorLocation()) / 100.0));
			if (Who->IsEpics()) { Check(Who->ArmsHang(), TEXT("he moves as Epic's player does, and his arms hang down")); } else { Notes.Add(TEXT("        he walks by our own code, Epic's is not there")); }
			Picture(TEXT("out")); From = Who->GetActorLocation(); Way = -Car->GetActorForwardVector().GetSafeNormal2D();
			// Back from the car, or the nearest way to it with nothing parked on the 18 m he needs.
			FCollisionQueryParams Rule(NAME_None, false, Who);
			Rule.AddIgnoredActor(Car);	// he stands at its door
			double Longest = -1.0;
			const FVector Back = Way, Off = (From - Car->GetActorLocation()).GetSafeNormal2D();
			const FVector Side = Car->GetActorRightVector().GetSafeNormal2D() * (FVector::DotProduct(Off, Car->GetActorRightVector()) < 0.0 ? -1.0 : 1.0);
			for (const double Turn : { 0.0, 20.0, -20.0, 40.0, -40.0, 60.0, -60.0, 90.0, -90.0, 120.0, -120.0 })
			{
				const FVector Try = Back.RotateAngleAxis(Turn, FVector::UpVector);
				if (FVector::DotProduct(Try, Side) < -0.05) { continue; }	// through his own car
				FHitResult Hit;
				const bool bHits = GetWorld()->SweepSingleByChannel(Hit, From, From + Try * 1800.0, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(45.0f, 60.0f), Rule);
				const double Free = bHits ? Hit.Distance : 1800.0;
				if (Free > Longest + 1.0) { Longest = Free; Way = Try; }
			}
			Notes.Add(FString::Printf(TEXT("        %.0f m free before him"), Longest / 100.0));
			Go(EStep::Walk);
		}
		break;
	case EStep::Walk:
		Who->Walk(Clock < 4.0f ? Way : FVector::ZeroVector, Clock > 2.0f);
		if (Clock > 3.4f && Clock - Delta <= 3.4f) { Picture(TEXT("runs")); }
		for (const float When : { 1.8f, 3.4f })
		{
			if (Clock <= When || Clock - Delta > When) { continue; }
			const bool bWalks = When < 2.0f;
			const float Quick = Who->GetVelocity().Size2D() / 100.0f;
			// Epic's figure finds the move that fits its speed by itself: there only the speed can be measured.
			if (Who->IsEpics()) { Check(bWalks ? FMath::IsWithin(Quick, 1.0f, 2.6f) : FMath::IsWithin(Quick, 4.5f, 8.5f), FString::Printf(TEXT("%s at %.1f m/s"), bWalks ? TEXT("walks") : TEXT("runs"), Quick)); }
			else { Check(FMath::IsWithin(Who->Pace(), 0.8f, 1.35f), FString::Printf(TEXT("%s at %.1f m/s, the move is played at %.2f of its speed"), bWalks ? TEXT("walks") : TEXT("runs"), Quick, Who->Pace())); }
		}
		if (Clock > 5.0f)
		{
			const double Gone = FVector::Dist2D(From, Who->GetActorLocation()) / 100.0;
			Check(Gone > 9.0 && Gone < 21.0, FString::Printf(TEXT("walked and ran %.1f m in 4 s"), Gone));
			Check(FMath::Abs((Car->GetBody()->Stands().GetLocation() - Own.GetLocation()).Size()) < 25.0, TEXT("the car stayed where it was"));
			Who->Back();
			const double Off = FVector::Dist2D(Who->GetActorLocation(), Car->GetActorLocation());
			Check(Off > 100.0 && Off < 330.0, FString::Printf(TEXT("R brings him back to his car, %.1f m from its middle"), Off / 100.0));
			Go(Street->IsOn() ? EStep::Light : EStep::Seek);
		}
		break;
	case EStep::Seek:
		if (Tried >= Kinds || !Next()) { Go(EStep::Home); return; }
		Done.Add(Name); Tried++;
		Who->SetActorLocation(Goal, false, nullptr, ETeleportType::TeleportPhysics);
		Go(EStep::In);
		break;
	case EStep::In:
		if (Clock < 0.6f) { return; }
		if (Who)
		{
			Picture(TEXT("before"));
			// The one he drove before may have pushed this one away, or another one here: then he takes the next.
			UBakuTraffic::FFound Near;
			if (!Street->Nearest(Who->GetActorLocation(), 340.0, Near, Who->GetControlRotation().Vector()) || FVector::Dist2D(Near.Stands.GetLocation(), Stood.GetLocation()) > 60.0) { Tried--; Go(EStep::Seek); return; }
			if (!Who->GetIn()) { Check(false, Name + TEXT(": he did not get in")); Go(EStep::Seek); return; }
			Clock = 0.61f;
			return;
		}
		if (const APlayerController* Hand = Cast<APlayerController>(Car->GetController())) { FVector Eye; FRotator Sees; Hand->GetPlayerViewPoint(Eye, Sees); Nearest = FMath::Min(Nearest, FVector::Dist(Eye, Car->GetActorLocation())); }
		if (Clock > 2.4f)
		{
			Check(Nearest > 150.0 && Nearest < 1.0e8, Nearest < 1.0e8 ? FString::Printf(TEXT("%s: while he gets in the view stays out of the car, %.1f m from its middle and more"), *Name, Nearest / 100.0) : Name + TEXT(": nobody could say where the view was while he got in")); Nearest = 1.0e9;
			const FTransform Now = Car->GetBody()->Stands();
			const double Off = FVector::Dist2D(Now.GetLocation(), Stood.GetLocation()), High = Now.GetLocation().Z - Stood.GetLocation().Z;
			Check(Street->NameOf(Car->GetBody()->Worn()) == Name, FString::Printf(TEXT("%s: he sits in it"), *Name));
			Check(Off < 60.0 && FMath::Abs(High) < 14.0 && Car->GetActorUpVector().Z > 0.93, FString::Printf(TEXT("%s: stands %.0f cm from where it was parked, %.0f cm higher"), *Name, Off, High));
			if (Tried == 1) { Check(Street->OwnCar() != nullptr, TEXT("the own car waits")); }
			Picture(TEXT("in")); Top = 0.0f; Turned = Car->GetActorRotation().Yaw; Go(EStep::Drive);
		}
		break;
	case EStep::Drive:
		Car->GetDriving()->Gas(1.0f);
		Car->GetDriving()->Steer(Clock > 0.7f && Clock < 1.6f ? -1.0f : 0.0f);
		Top = FMath::Max(Top, Speed);
		if (Clock > 1.5f && Clock - Delta <= 1.5f) { Picture(TEXT("drives")); }
		if (Clock > 2.2f) { Check(Top > 3.0f, FString::Printf(TEXT("%s: %.0f km/h after 2 s, turned %.0f degrees"), *Name, Top * 3.6f, FMath::Abs(FMath::FindDeltaAngleDegrees(Turned, float(Car->GetActorRotation().Yaw))))); Go(EStep::Stop); }
		break;
	case EStep::Stop:
		Car->GetDriving()->Gas(0.0f); Car->GetDriving()->Steer(0.0f); Car->GetDriving()->Hand(true);
		if (Speed < 0.6f || Clock > 6.0f) { Car->GetDriving()->Hand(false); Stood = Car->GetBody()->Stands(); Go(EStep::Leave); }
		break;
	case EStep::Leave:
		if (!Who)
		{
			if (Clock < 0.4f) { return; }
			if (!Car->GetOut())
			{
				// Between a wall and a car no door opens. The car is moved to its first place then.
				if (Clock < 3.0f) { return; }
				Refused++; Notes.Add(TEXT("        no room for a door here")); Car->GetBody()->StandAt(Own); Clock = -1.0f;
				if (Refused > 4) { Check(false, TEXT("too often no room for a door")); Finish(); }
				return;
			}
			Clock = 0.5f;
			return;
		}
		if (Clock > 1.4f) { Check(Who->GetCharacterMovement()->IsMovingOnGround(), Name + TEXT(": got out")); Go(EStep::Seek); }
		break;
	case EStep::Home:
		if (!Street->OwnCar()) { Check(false, TEXT("the own car is lost")); Finish(); return; }
		if (Clock - Delta <= 0.0f) { const FTransform Waits = *Street->OwnCar(); /* the cars he tries bump into others in the car park, and one pushes the next */ Check(FVector::Dist2D(Waits.GetLocation(), Own.GetLocation()) < 400.0, FString::Printf(TEXT("the own car waits %.0f cm from where it was left"), FVector::Dist2D(Waits.GetLocation(), Own.GetLocation()))); Who->SetActorLocation(Waits.TransformPositionNoScale(FVector(0, -170, 110)), false, nullptr, ETeleportType::TeleportPhysics); }
		if (Clock > 1.0f) { Name = TEXT("OwnCar"); Picture(TEXT("waits")); Go(EStep::HomeIn); }
		break;
	case EStep::HomeIn:
		if (Who) { if (Clock > 0.2f && !Who->GetIn()) { // Another car was pushed to this door: the other door then.
			if (!bOther) { bOther = true; Clock = 0.0f; Who->SetActorLocation(Street->OwnCar()->TransformPositionNoScale(FVector(0, 170, 110)), false, nullptr, ETeleportType::TeleportPhysics); return; }
			Check(false, TEXT("could not get into the own car again")); Finish(); } return; }
		if (Clock > 1.6f)
		{
			Check(Car->GetBody()->Worn().Kind == INDEX_NONE && !Street->OwnCar(), TEXT("back in the own car"));
			int32 Seen = 0;
			TInlineComponentArray<UStaticMeshComponent*> Parts(Car);
			for (const UStaticMeshComponent* Part : Parts) { Seen += Part->GetClass() == UStaticMeshComponent::StaticClass() && Part->IsVisible(); }
			Check(Seen >= 6 && Car->GetActorUpVector().Z > 0.93, FString::Printf(TEXT("%d parts of it are to be seen, and it stands on its wheels (%.2f)"), Seen, Car->GetActorUpVector().Z));
			Picture(TEXT("home")); Go(EStep::End);
		}
		break;
	case EStep::End:
		if (Clock > 1.0f) { Roads(); Finish(); }
		break;
	case EStep::Light:
		// A car with somebody in it that waits: he stands at its door and takes it.
		for (const UBakuTraffic::FCar& One : Street->All())
		{
			if (One.bHit || One.bParked || One.V > 0.2f || !One.Body || FVector::Dist2D(One.Body->GetComponentLocation(), Who->GetActorLocation()) > 25000.0) { continue; }
			const FVector Beside = One.Body->GetComponentTransform().TransformPositionNoScale(FVector(0.0, -One.Half.Y - 75.0, 20.0));
			UBakuTraffic::FFound Found;
			if (!Street->Nearest(Beside, 120.0, Found) || !Found.bDriven || Found.Who != One.Who) { continue; }
			Name = Street->NameOf(One.Look); Stood = Found.Stands;
			Who->SetActorLocation(Beside, false, nullptr, ETeleportType::TeleportPhysics);
			if (Who->GetController()) { Who->GetController()->SetControlRotation(FRotator(0.0, One.Body->GetComponentRotation().Yaw + 90.0, 0.0)); }
			if (!Who->GetIn()) { continue; }
			Go(EStep::Taken);
			return;
		}
		if (Clock > 90.0f) { Check(false, TEXT("no car waited anywhere for 90 s")); Finish(); }
		break;
	case EStep::Taken:
		if (Clock - Delta <= 0.0f)
		{
			Check(Street->NameOf(Car->GetBody()->Worn()) == Name, FString::Printf(TEXT("he took a %s out of the traffic"), *Name));
			Check(Car->GetPeople()->Outs == 1, FString::Printf(TEXT("%d was put out of his car"), Car->GetPeople()->Outs));
		}
		if (Clock > 1.0f && Clock - Delta <= 1.0f) { Check(Car->GetPeople()->Within(Stood.TransformPositionNoScale(FVector(15.0, 0.0, 0.0)), 420.0) > 0, TEXT("and stands beside it")); Picture(TEXT("taken")); }
		if (Clock > 2.5f && Clock <= 5.0f) { Car->DoThrottle(1.0f); Top = FMath::Max(Top, float(Car->GetVelocity().Size() / 100.0)); }
		if (Clock > 5.0f && Clock - Delta <= 5.0f) { Car->DoThrottle(0.0f); Car->DoBrake(1.0f); Check(Top > 3.0f, FString::Printf(TEXT("and drives away, %.0f km/h"), Top * 3.6f)); }
		// The one who had to get out walks to the pavement and does not stay on the street.
		if (Clock > 5.0f && (Car->GetPeople()->StillOut() == 0 || Clock > 45.0f)) { Check(Car->GetPeople()->StillOut() == 0, FString::Printf(TEXT("the other one is on the pavement after %.0f s"), Clock)); Finish(); }
		break;
	}
}
