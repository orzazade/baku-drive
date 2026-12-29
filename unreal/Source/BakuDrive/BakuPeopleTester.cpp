#include "BakuPeopleTester.h"
#include "BakuDrivePawn.h"
#include "BakuPeople.h"
#include "BakuTraffic.h"
#include "Components/BoxComponent.h"
#include "Camera/CameraActor.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/OverlapResult.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "UnrealClient.h"

namespace { constexpr int32 Places = 10, Crossings = 5; constexpr float Long = 50.0f; }

UBakuPeopleTester::UBakuPeopleTester() { PrimaryComponentTick.bCanEverTick = true; }

/** The car goes to the kerb of one of the busiest pavements, a different one every time. */
void UBakuPeopleTester::Place()
{
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	FVector At;
	if (!Car->GetPeople()->Busy(Spot * 37 + 5, At, Way)) { Notes.Add(TEXT("  BAD   no walk to go to")); Bad++; return; }
	Car->SetActorTransform(FTransform(Way.ToOrientationQuat(), At + FVector(0, 0, 60)), false, nullptr, ETeleportType::TeleportPhysics);
	Car->GetMesh()->SetPhysicsLinearVelocity(FVector::ZeroVector); Car->GetMesh()->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector);
}

void UBakuPeopleTester::Hang()
{
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	if (!Car->GetPeople()->Stripes(Spot * 11 + 3, Stripe, Way, Number)) { Notes.Add(TEXT("  BAD   no crossing to go to")); Bad++; Finish(); return; }
	// Above it, where he is in nobody's way.
	Car->GetMesh()->SetEnableGravity(false);
	Car->SetActorTransform(FTransform(Way.ToOrientationQuat(), Stripe + FVector(0, 0, 2200)), false, nullptr, ETeleportType::TeleportPhysics);
	Car->GetTraffic()->Again(); Car->GetPeople()->Fill();
	Talked += Car->GetPeople()->Talking();
	Notes.Add(FString::Printf(TEXT("  crossing %d at %.0f %.0f: %d people, %d of them stand together, %d went over a street before"), Spot + 1, Stripe.X / 100.0, -Stripe.Y / 100.0, Car->GetPeople()->Count(), Car->GetPeople()->Talking(), Car->GetPeople()->Crossed));
}

/** Is anybody on the street under a car that drives, and does one brake for him? */
void UBakuPeopleTester::Count()
{
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	Car->GetMesh()->SetPhysicsLinearVelocity(FVector::ZeroVector); Car->GetMesh()->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector);
	const TArray<UBakuPeople::FOver>& There = Car->GetPeople()->OnTheStreet();
	Most = FMath::Max(Most, There.Num());
	// Who steps onto these stripes while the cars have green?
	int32 Now = 0;
	for (const UBakuPeople::FOver& Who : There) { Now += Who.Walk == Number; }
	if (Now > Had && Car->GetTraffic()->Green(Number)) { Late++; Notes.Add(FString::Printf(TEXT("  somebody went on green at crossing %d after %.0f s"), Spot + 1, Clock)); }
	Had = Now;
	const TArray<UBakuTraffic::FCar>& Cars = Car->GetTraffic()->All();
	for (int32 i = 0; i < Cars.Num(); i++)
	{
		const UBakuTraffic::FCar& One = Cars[i];
		if (One.bParked) { continue; }
		for (const UBakuPeople::FOver& Who : There)
		{
			const FVector In = One.Body->GetComponentTransform().InverseTransformPositionNoScale(Who.At);
			if (FMath::Abs(In.Z) > 250.0) { continue; }
			// Has it only just come onto the road, too close to him to stop?
			if (!One.bHit && One.Since < 0.2f && In.X > -One.Half.X && In.X < One.Half.X + 100.0 * One.V * One.V / 5.2 && FMath::Abs(In.Y) < One.Half.Y + 60.0 && !Kind.Contains(One.Who + 0x60000000u))
			{
				Kind.Add(One.Who + 0x60000000u); Sprung++;
				Notes.Add(FString::Printf(TEXT("  a car came out of nothing %.0f m before somebody at %.1f %.1f, %.0f km/h"), In.X / 100.0, Who.At.X / 100.0, -Who.At.Y / 100.0, One.V * 3.6f));
			}
			if (One.V > 0.5f && FMath::Abs(In.X) < One.Half.X && FMath::Abs(In.Y) < One.Half.Y && !Kind.Contains(One.Who))
			{
				Kind.Add(One.Who); Run++;
				Notes.Add(FString::Printf(TEXT("  a car drove into somebody at %.1f %.1f, %.0f km/h, %.0f cm ahead of its middle, %.0f aside, %.1f s on the road"), Who.At.X / 100.0, -Who.At.Y / 100.0, One.V * 3.6f, In.X, In.Y, One.Since));
			}
			if (FMath::Abs(In.X) < One.Half.X - 15.0 && FMath::Abs(In.Y) < One.Half.Y - 15.0 && !Kind.Contains(One.Who + 0x20000000u))
			{
				Kind.Add(One.Who + 0x20000000u); Through++;
				Notes.Add(FString::Printf(TEXT("  somebody inside a car at %.1f %.1f, %.0f km/h, %.0f cm ahead of its middle, %.0f aside, hit %d"), Who.At.X / 100.0, -Who.At.Y / 100.0, One.V * 3.6f, In.X, In.Y, One.bHit));
			}
			if (One.V < 0.5f && In.X > 0.0 && In.X < One.Half.X + 900.0 && FMath::Abs(In.Y) < One.Half.Y + 120.0 && !One.bRed && !Kind.Contains(One.Who + 0x40000000u)) { Kind.Add(One.Who + 0x40000000u); Stood++; }
			if (One.bLets && One.V > 1.0f && !Kind.Contains(One.Who + 0x10000000u)) { Kind.Add(One.Who + 0x10000000u); Braked++; }
		}
	}
	FString Shots;
	if (There.Num() >= 2 && Shots_ < 3 * (Spot + 1) && FMath::Fmod(Clock, 7.0f) < 0.05f && FParse::Value(FCommandLine::Get(), TEXT("BakuShots="), Shots))
	{
		if (!Eye) { Eye = GetWorld()->SpawnActor<ACameraActor>(); }
		const FVector From = Stripe + Way * 1300.0 + FVector(0, 0, 260.0);
		Eye->SetActorLocationAndRotation(From, (Stripe + FVector(0, 0, 60) - From).Rotation());
		if (APlayerController* Hand = GetWorld()->GetFirstPlayerController()) { Hand->SetViewTarget(Eye); }
		FScreenshotRequest::RequestScreenshot(Shots / FString::Printf(TEXT("cross%02d.png"), Shots_++), false, false);
	}
}

/** Everybody who is there: feet on the ground, body in the open? */
void UBakuPeopleTester::Look()
{
	const UBakuPeople* People = CastChecked<ABakuDrivePawn>(GetOwner())->GetPeople();
	FCollisionQueryParams Rule(NAME_None, true, GetOwner());
	int32 Here = 0, Up = 0, In = 0;
	FString Where;
	for (int32 i = 0; i < People->Count(); i++)
	{
		const FVector At = People->Place(i);
		FHitResult Hit;
		Here++;
		const bool bGround = GetWorld()->LineTraceSingleByChannel(Hit, At + FVector(0, 0, 90), At - FVector(0, 0, 120), ECC_WorldStatic, Rule);
		if (!bGround || FMath::Abs(Hit.Location.Z - At.Z) > 18.0) { if (!Up++) { Where += FString::Printf(TEXT(" feet %.0f cm off at %.0f %.0f"), bGround ? At.Z - Hit.Location.Z : 999.0, At.X / 100.0, -At.Y / 100.0); } }
		if (GetWorld()->OverlapBlockingTestByChannel(At + FVector(0, 0, 110), FQuat::Identity, ECC_WorldStatic, FCollisionShape::MakeCapsule(12.0f, 55.0f), Rule)) { 
			TArray<FOverlapResult> What;
			GetWorld()->OverlapMultiByChannel(What, At + FVector(0, 0, 110), FQuat::Identity, ECC_WorldStatic, FCollisionShape::MakeCapsule(12.0f, 55.0f), Rule);
			for (const FOverlapResult& One : What) { if (const UStaticMeshComponent* Shape = Cast<UStaticMeshComponent>(One.GetComponent()); Shape && One.bBlockingHit) { Where += FString::Printf(TEXT(" %s at %.0f %.0f"), *GetNameSafe(Shape->GetStaticMesh()), At.X / 100.0, -At.Y / 100.0); break; } }
			In++; }
	}
	Seen += Here; Floats += Up; Walled += In; Few += Here < 25;
	Notes.Add(FString::Printf(TEXT("  place %d: %d people, %d off the ground, %d in something%s"), Spot + 1, Here, Up, In, *Where));
	FString Shots;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuShots="), Shots)) { FScreenshotRequest::RequestScreenshot(Shots / FString::Printf(TEXT("people%02d.png"), Spot + 1), false, false); }
}

void UBakuPeopleTester::Finish()
{
	const UBakuPeople* People = CastChecked<ABakuDrivePawn>(GetOwner())->GetPeople();
	const auto Check = [&](bool bFine, const FString& What) { Notes.Add((bFine ? TEXT("  good  ") : TEXT("  BAD   ")) + What); Bad += !bFine; };
	if (bCross)
	{
		Check(People->Crossed >= 3 * Crossings && Empty_ <= 1, FString::Printf(TEXT("%d went over a street at %d crossings in %.0f s each, up to %d at a time; 3 at each are wanted, and at %d there was nobody, 1 is allowed"), People->Crossed, Crossings, Long, Most, Empty_));
		Check(Late == 0, FString::Printf(TEXT("%d stepped onto the stripes while the cars had green"), Late));
		Check(Through == 0, FString::Printf(TEXT("%d walked into a car"), Through));
		Check(Run == 0, FString::Printf(TEXT("%d under a car that drove"), Run));
		Check(Sprung == 0, FString::Printf(TEXT("%d cars came onto the road too close to somebody to stop"), Sprung));
		Check(Braked + Stood > 0, FString::Printf(TEXT("%d cars braked for somebody on the street, %d stood till he was over"), Braked, Stood));
		Check(Talked > 2 * Crossings, FString::Printf(TEXT("%d people stood together and talked, 2 at each place are wanted"), Talked));
		Check(People->Looked > 0, FString::Printf(TEXT("%d turned round when something banged (%d bangs heard, %d people near)"), People->Looked, People->Bangs, People->InEarshot));
		Check(People->Slowest < 4.0f, FString::Printf(TEXT("the slowest picture took them %.1f ms, 4 are allowed"), People->Slowest));
	}
	else { Check(Few <= 1, FString::Printf(TEXT("%d of %d busy places with less than 25 people"), Few, Places));
	Check(Floats * 50 <= Seen, FString::Printf(TEXT("%d of %d people with their feet off the ground, 2 in 100 are allowed"), Floats, Seen));
	Check(Walled * 50 <= Seen, FString::Printf(TEXT("%d of %d people in a wall or a post, 2 in 100 are allowed"), Walled, Seen));
	Check(People->Dodged > 0, FString::Printf(TEXT("%d jumped aside in %d charges"), People->Dodged, Charges));
	Check(Nearest > 0.0f, FString::Printf(TEXT("the car came as near as %.0f cm to somebody, never into him"), Nearest));
	Check(People->Slowest < 4.0f, FString::Printf(TEXT("the slowest picture took them %.1f ms, 4 are allowed"), People->Slowest));
	Check(People->Shouted > 0, FString::Printf(TEXT("%d of them shouted after the car"), People->Shouted)); }
	Notes.Add(Bad ? FString::Printf(TEXT("PEOPLE BAD %d"), Bad) : FString(TEXT("PEOPLE OK")));
	FString Answer;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuReport="), Answer)) { FFileHelper::SaveStringArrayToFile(Notes, *Answer); }
	Step = EStep::End;
	FPlatformMisc::RequestExit(false);
}

void UBakuPeopleTester::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	Clock += Delta;
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	const auto Go = [this](EStep To) { Step = To; Clock = 0.0f; };
	switch (Step)
	{
	case EStep::Settle:
		if (!Car->GetPeople() || !Car->GetPeople()->Count()) { if (Clock > 40.0f) { Notes.Add(TEXT("  BAD   there are no people")); Bad++; Finish(); } return; }
		bCross = Car->GetTraffic() && Car->GetTraffic()->IsOn();
		if (Clock > 3.0f && bCross) { Go(EStep::Cross); Hang(); return; }
		if (Clock > 3.0f) { Place(); bFull = false; Go(EStep::Watch); }
		return;
	case EStep::Watch:
		if (!bFull && Clock > 0.3f) { bFull = true; Car->GetPeople()->Fill(); }
		// With pictures: the camera of the car first, then a few steps from the nearest one, as one meets him on foot.
		if (Clock > 6.0f) { Look(); bNear = false; Go(EStep::Meet); }
		return;
	case EStep::Meet:
		{
			FString Shots;
			FVector At;
			if (!FParse::Value(FCommandLine::Get(), TEXT("BakuShots="), Shots) || Clock > 1.6f)
			{
				if (Eye) { if (APlayerController* Hand = GetWorld()->GetFirstPlayerController()) { Hand->SetViewTarget(Car); } }
				Go(EStep::Aim); return;
			}
			if (Clock < 0.2f || bNear) { return; }
			if (!Eye) { Eye = GetWorld()->SpawnActor<ACameraActor>(); }
			if (Clock < 0.9f && Car->GetPeople()->Near(Car->GetActorLocation(), 500.0, 9000.0, At))
			{
				const FVector From = At + FVector(Way.X * 330.0 + Way.Y * 120.0, Way.Y * 330.0 - Way.X * 120.0, 150.0);
				Eye->SetActorLocationAndRotation(From, (At + FVector(0, 0, 95) - From).Rotation());
				if (APlayerController* Hand = GetWorld()->GetFirstPlayerController()) { Hand->SetViewTarget(Eye); }
			}
			if (Clock > 1.1f) { bNear = true; FScreenshotRequest::RequestScreenshot(Shots / FString::Printf(TEXT("near%02d.png"), Spot + 1), false, false); }
		}
		return;
	case EStep::Aim:
		// Straight at the nearest one, along the pavement, 54 km/h.
		{
			FVector At;
			if (Car->GetPeople()->Near(Car->GetActorLocation(), 1200.0, 6000.0, At))
			{
				Gap = FVector::Dist2D(At, Car->GetActorLocation()); Began = Car->GetActorLocation();
				Way = (At - Car->GetActorLocation()).GetSafeNormal2D();
				Car->SetActorRotation(Way.ToOrientationQuat(), ETeleportType::TeleportPhysics);
				Car->GetMesh()->SetPhysicsLinearVelocity(Way * 1500.0);
				Charges++;
			}
		}
		Go(EStep::Charge);
		return;
	case EStep::Charge:
		Top = FMath::Max(Top, float(Car->GetVelocity().Size2D() / 100.0));
		// A car that stands is held by its brakes: one blow does not get it going.
		if (Clock < 0.4f) { Car->GetMesh()->WakeAllRigidBodies(); Car->GetMesh()->SetPhysicsLinearVelocity(Way * 1500.0 + FVector(0, 0, Car->GetVelocity().Z)); }
		// The turn of the car on the spot can put its tail into somebody: that is the test's doing, not the game's.
		if (Clock < 0.1f) { Car->GetPeople()->Least = 1.0e6f; }
		if (Clock < 3.5f) { return; }
		Nearest = FMath::Min(Nearest, Car->GetPeople()->Least);
		Notes.Add(FString::Printf(TEXT("  charge %d: %.0f m far, up to %.0f km/h, went %.0f m, %d jumped so far, nearest %.0f cm"), Spot + 1, Gap / 100.0, Top * 3.6f, FVector::Dist2D(Began, Car->GetActorLocation()) / 100.0, Car->GetPeople()->Dodged, Car->GetPeople()->Least));
		Top = 0.0f;
		if (++Spot >= Places) { Finish(); return; }
		Place(); bFull = false; Go(EStep::Watch);
		return;
	case EStep::Cross:
		Count();
		// At the end a blow, as the car feels it: from 54 km/h to 7 in one picture.
		if (Spot == Crossings - 1 && Clock > Long - 1.0f) { Car->GetMesh()->WakeAllRigidBodies(); Car->GetMesh()->SetPhysicsLinearVelocity(Way * (Clock > Long - 0.5f ? 200.0 : 1500.0)); }
		if (Clock < Long) { return; }
		Empty_ += Spot < Crossings && Car->GetPeople()->Crossed == Before; Before = Car->GetPeople()->Crossed; Had = 0;
		// Who looks before he steps leaves a car the time to roll slower, so hardly one has to stand (29 Dec 2026: none in fifteen crossings with 85 people): it goes on until one braked for somebody.
		if (++Spot >= Crossings && (Braked + Stood > 0 || Spot >= 3 * Crossings)) { Finish(); return; }
		Go(EStep::Cross); Hang();
		return;
	default: return;
	}
}
