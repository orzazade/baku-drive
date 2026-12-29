#include "BakuParkTester.h"
#include "BakuCrowd.h"
#include "BakuDrive.h"
#include "BakuBreak.h"
#include "BakuDrivePawn.h"
#include "BakuTraffic.h"
#include "Components/BoxComponent.h"
#include "Components/ShapeComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/OverlapResult.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "HAL/PlatformMisc.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"

namespace
{
	/** Speed in km/h, and from where: degrees off the long side of the parked car, 0 from one of its ends, 90 into its door. */
	struct FTry { float Speed, Turn; };
	const FTry Tries[] = { { 50, 0 }, { 30, 0 }, { 50, 90 }, { 70, 45 }, { 90, 0 }, { 15, 90 }, { 50, 20 }, { 70, 90 }, { 100, 45 }, { 40, 60 } };
	constexpr int32 Number = UE_ARRAY_COUNT(Tries);
}

UBakuParkTester::UBakuParkTester()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
}

bool UBakuParkTester::Place()
{
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	const UBakuTraffic* Traffic = Car->GetTraffic();
	TArray<ABakuCrowd*> Crowds;
	// `-BakuInto=RearMini`: all tries with this one.
	FString Only; FParse::Value(FCommandLine::Get(), TEXT("BakuInto="), Only);
	for (TActorIterator<ABakuCrowd> It(GetWorld()); It; ++It) { if (Traffic->Parks(It->Copies) && (Only.IsEmpty() || It->Copies->GetStaticMesh()->GetName() == Only)) { Crowds.Add(*It); } }
	if (Crowds.IsEmpty()) { return false; }
	const FTry& Try = Tries[Part];
	const double Run = 650.0 + Try.Speed * 11.0;
	FCollisionQueryParams Rule(NAME_None, false, Car);
	const FCollisionShape Nose = FCollisionShape::MakeBox(FVector(240, 105, 45));
	for (int32 i = 0; i < 6000; i++)
	{
		const UInstancedStaticMeshComponent* Copies = Crowds[Dice.RandRange(0, Crowds.Num() - 1)]->Copies;
		FTransform At;
		const int32 Copy = Dice.RandRange(0, Copies->GetInstanceCount() - 1);
		if (!Copies->GetInstanceTransform(Copy, At, true) || At.GetScale3D().IsNearlyZero()) { continue; }
		const FBox Box = Copies->GetStaticMesh()->GetBoundingBox();
		const bool bY = Box.GetSize().Y > Box.GetSize().X;
		Way = At.GetUnitAxis(bY ? EAxis::Y : EAxis::X).GetSafeNormal2D().RotateAngleAxis(Try.Turn + (Dice.FRand() < 0.5f ? 180.0f : 0.0f), FVector::UpVector);
		Foot = At.GetLocation();
		const FVector From = Foot - Way * Run, Near = Foot - Way * 560.0, Past = Foot + Way * 620.0, Lift(0, 0, 95);
		FHitResult Down, Under;
		if (!GetWorld()->LineTraceSingleByChannel(Down, From + FVector(0, 0, 300), From - FVector(0, 0, 300), ECC_Visibility, Rule) || FMath::Abs(Down.ImpactPoint.Z - Foot.Z) > 40.0 || Down.ImpactNormal.Z < 0.99) { continue; }
		if (!GetWorld()->LineTraceSingleByChannel(Under, Past + FVector(0, 0, 300), Past - FVector(0, 0, 300), ECC_Visibility, Rule) || FMath::Abs(Under.ImpactPoint.Z - Foot.Z) > 40.0) { continue; }
		const FQuat Turned = Way.ToOrientationQuat();
		// The way to it is free, and there is room behind it for being shoved.
		if (GetWorld()->SweepTestByChannel(Near + Lift, From + Lift, Turned, ECC_Vehicle, Nose, Rule)) { continue; }	// and back: a start inside a house sees no wall from there
		if (GetWorld()->SweepTestByChannel(From + Lift, Near + Lift, Turned, ECC_Vehicle, Nose, Rule) || GetWorld()->OverlapBlockingTestByChannel(Past + Lift, Turned, ECC_Vehicle, Nose, Rule)) { continue; }
		// Looked at from behind, the car itself is the first thing in sight: one that stands in front of a wall cannot be shoved.
		FHitResult Behind;
		if (!GetWorld()->SweepSingleByChannel(Behind, Past + Lift, Foot + Lift, Turned, ECC_Vehicle, Nose, Rule) || !Traffic->Parks(Behind.GetComponent())) { continue; }
		if (!Car->GetBreaks()->Clear(From, Past, 130.0)) { continue; }
		// The player's car is longer than the nose above: not onto another parked one.
		TArray<FOverlapResult> Stands;
		GetWorld()->OverlapMultiByChannel(Stands, Down.ImpactPoint + FVector(0, 0, 95), Turned, ECC_Vehicle, FCollisionShape::MakeBox(FVector(280, 125, 50)), Rule);
		if (Stands.ContainsByPredicate([&](const FOverlapResult& One) { return Traffic->Parks(One.GetComponent()); })) { continue; }
		Name = Copies->GetStaticMesh()->GetName();
		Ground = Down.ImpactPoint.Z;
		{
			TArray<FOverlapResult> Low;
			GetWorld()->OverlapMultiByChannel(Low, Down.ImpactPoint + FVector(0, 0, 80), Turned, ECC_Vehicle, FCollisionShape::MakeBox(FVector(260, 115, 60)), Rule);
			FString What;
			for (const FOverlapResult& One : Low) { const UStaticMeshComponent* Shape = Cast<UStaticMeshComponent>(One.GetComponent()); What += GetNameSafe(Shape ? Cast<UObject>(Shape->GetStaticMesh()) : One.GetComponent()) + TEXT(" of ") + GetNameSafe(One.GetActor()) + TEXT(", "); }
			Notes.Add(FString::Printf(TEXT("    starts at x %.1f y %.1f z %.2f on %s, touches: %s"), From.X / 100.0, -From.Y / 100.0, Ground / 100.0, *GetNameSafe(Down.GetActor()), *What));
		}
		Car->SetActorTransform(FTransform(Turned, Down.ImpactPoint + FVector(0, 0, 25)), false, nullptr, ETeleportType::TeleportPhysics);
		Car->GetMesh()->SetPhysicsLinearVelocity(FVector::ZeroVector);
		Car->GetMesh()->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
		return true;
	}
	return false;
}

void UBakuParkTester::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	if (bDone) { return; }
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	UBakuTraffic* Traffic = Car->GetTraffic();
	Clock += Delta;
	if (GetWorld()->GetTimeSeconds() < 3.0) { Clock = -1.0f; return; }
	if (bAway)
	{
		if (Clock < 1.0f) { return; }
		for (const FVector& One : Feet)
		{
			TArray<FOverlapResult> Here;
			GetWorld()->OverlapMultiByChannel(Here, One + FVector(0, 0, 80), FQuat::Identity, ECC_WorldDynamic, FCollisionShape::MakeSphere(40.0f));
			Filled += Here.ContainsByPredicate([&](const FOverlapResult& R) { return Traffic->Parks(R.GetComponent()); });
		}
		Finish(); return;
	}
	if (Clock < 0.0f) { return; }
	if (!bGoes)
	{
		if (Clock > 0.0f && Name.IsEmpty() && !Place()) { Notes.Add(TEXT("  no parked car with room around it")); Part++; Clock = 0.0f; if (Part >= Number) { Finish(); } return; }
		// It settles on its wheels, then it goes.
		if (Clock < 0.5f)
		{
			const double High = (Car->GetActorLocation().Z - Ground) / 100.0;
			if (High > 0.8 && !Rises.Contains(TEXT("by")))
			{
				TArray<FOverlapResult> Under;
				FCollisionQueryParams Rule(NAME_None, false, Car);
				FCollisionObjectQueryParams All(FCollisionObjectQueryParams::AllObjects);
				const FVector At = Car->GetActorLocation();
				GetWorld()->OverlapMultiByObjectType(Under, FVector(At.X, At.Y, Ground + High * 50.0 + 10.0), Way.ToOrientationQuat(), All, FCollisionShape::MakeBox(FVector(280, 130, High * 50.0)), Rule);
				Rises += TEXT(" by");
				for (const FOverlapResult& One : Under) { const UStaticMeshComponent* Shape = Cast<UStaticMeshComponent>(One.GetComponent()); Rises += FString::Printf(TEXT(" %s of %s (%s high at %s)"), *GetNameSafe(Shape ? Cast<UObject>(Shape->GetStaticMesh()) : One.GetComponent()), *GetNameSafe(One.GetActor()), *One.GetComponent()->Bounds.BoxExtent.ToCompactString(), *One.GetComponent()->GetComponentLocation().ToCompactString()); }
			}
			Rises += FString::Printf(TEXT(" %.1f"), High); return;
		}
		Notes.Add(TEXT("    settles:") + Rises); Rises.Reset();
		bGoes = true; Clock = 0.0f; Then = Traffic->Unparked; First = FVector::ZeroVector;
		Came = Tries[Part].Speed / 3.6f; Least = Came; Back = Pushed = Highest = Tipped = Up = 0.0f;
		Car->GetMesh()->SetPhysicsLinearVelocity(Way * Came * 100.0);
		return;
	}
	const FVector Moves = Car->GetVelocity() / 100.0;
	if (Up < 0.9f && Car->GetActorLocation().Z - Ground > 90.0)
	{
		// What threw it up?
		TArray<FOverlapResult> Near;
		FCollisionQueryParams Rule(NAME_None, false, Car);
		const FVector At = Car->GetActorLocation() - Way * 150.0 - FVector(0, 0, 60);
		GetWorld()->OverlapMultiByChannel(Near, At, Way.ToOrientationQuat(), ECC_Vehicle, FCollisionShape::MakeBox(FVector(320, 130, 110)), Rule);
		FString Names;
		for (const FOverlapResult& One : Near) { const UStaticMeshComponent* Shape = Cast<UStaticMeshComponent>(One.GetComponent()); Names += GetNameSafe(Shape ? Cast<UObject>(Shape->GetStaticMesh()) : One.GetComponent()) + TEXT(" "); }
		Notes.Add(FString::Printf(TEXT("    thrown up after %.2f s at x %.1f y %.1f z %.1f, %.1f m from the parked one, by one of: %s"), Clock, At.X / 100.0, -At.Y / 100.0, At.Z / 100.0, FVector::Dist2D(At, Foot) / 100.0, *Names));
	}
	Up = FMath::Max(Up, float((Car->GetActorLocation().Z - Ground) / 100.0));
	if (Traffic->Unparked > Then)
	{
		// The one we aimed at is the one nearest to where it stood; the others were hit by it, or are left from the try before, a few metres away.
		const UBakuTraffic::FCar* Theirs = nullptr;
		for (const UBakuTraffic::FCar& C : Traffic->All())
		{
			if (!C.bParked || (!First.IsZero() && C.Body.Get() != Aimed)) { continue; }
			if (!Theirs || FVector::Dist2D(C.Body->GetComponentLocation(), Foot) < FVector::Dist2D(Theirs->Body->GetComponentLocation(), Foot)) { Theirs = &C; }
		}
		if (First.IsZero() && Theirs) { Aimed = Theirs->Body.Get(); First = Theirs->Body->GetComponentLocation(); Clock = 0.0f; Feet.Add(Foot); }
		if (Theirs)
		{
			Pushed = FMath::Max(Pushed, float(FVector::Dist2D(First, Theirs->Body->GetComponentLocation()) / 100.0));
			Highest = FMath::Max(Highest, float((Theirs->Body->GetComponentLocation().Z - First.Z) / 100.0));
			Tipped = FMath::Max(Tipped, FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(float(Theirs->Body->GetUpVector().Z), -1.0f, 1.0f))));
		}
		if (Clock > 0.03f) { const float Goes = Moves | Way; if (Clock < 0.4f) { Least = FMath::Min(Least, Goes); } Back = FMath::Max(Back, -Goes); }
		if (Clock > 3.5f) { Judge(); }
	}
	else if (Clock > 4.0f) { Judge(); }
	else if (const double Goes = Moves | Way; Goes < Came && FMath::Abs(Moves.Z) < 0.8)
	{
		// Nobody has the gas down: what the road takes comes back as an engine would give it, not in one blow, or every kerb becomes a ramp.
		Car->GetMesh()->SetPhysicsLinearVelocity((Moves + Way * FMath::Min(Came - Goes, 12.0 * Delta)) * 100.0);
	}
}

void UBakuParkTester::Judge()
{
	const bool bFree = CastChecked<ABakuDrivePawn>(GetOwner())->GetTraffic()->Unparked > Then;
	Freed += bFree;
	// Over 80 km/h the other one may roll on its side and the own car may spin; below that nobody jumps, flips or springs back faster than a slow walk.
	const bool bHard = Tries[Part].Speed > 80.0f;
	const bool bGood = bFree && Pushed > Came * 0.06f && Back < (bHard ? 2.5f : 1.0f) && Highest < (bHard ? 2.0f : 0.9f) && Tipped < (bHard ? 120.0f : 50.0f) && Up < 1.6f;
	Good += bGood;
	Notes.Add(FString::Printf(TEXT("  %3.0f km/h, %2.0f degrees into a %s: %s, shoved %.1f m, %.1f m up, tilted %.0f; the player had %.0f km/h left, went back with %.1f, %.1f m up: %s"), Came * 3.6f, Tries[Part].Turn, *Name, bFree ? TEXT("loose") : TEXT("STUCK"),
		Pushed, Highest, Tipped, Least * 3.6f, Back * 3.6f, Up, bGood ? TEXT("good") : TEXT("BAD")));
	if (!bGood)
	{
		// What is in the way?
		TArray<FOverlapResult> Near;
		FCollisionQueryParams Rule(NAME_None, false, GetOwner());
		GetWorld()->OverlapMultiByChannel(Near, Foot + FVector(0, 0, 75) + Way * 60.0, Way.ToOrientationQuat(), ECC_WorldDynamic, FCollisionShape::MakeBox(FVector(300, 260, 55)), Rule);
		TSet<FString> Names;
		for (const FOverlapResult& One : Near) { if (One.GetComponent()->GetOwner() == GetOwner() || One.GetComponent()->IsA<UShapeComponent>()) { continue; } const UStaticMeshComponent* Shape = Cast<UStaticMeshComponent>(One.GetComponent()); Names.Add(GetNameSafe(Shape ? Cast<UObject>(Shape->GetStaticMesh()) : One.GetComponent())); }
		Notes.Last() += FString::Printf(TEXT(" (x %.1f y %.1f z %.1f, going %.2f %.2f, the player %.1f m from it; near: %s)"), Foot.X / 100.0, -Foot.Y / 100.0, Foot.Z / 100.0, Way.X, -Way.Y, FVector::Dist2D(Foot, GetOwner()->GetActorLocation()) / 100.0, *FString::Join(Names.Array(), TEXT(", ")));
	}
	Part++; Name.Empty(); bGoes = false; Clock = 0.0f;
	if (Part < Number) { return; }
	// Far away and nobody looks: the places must fill again.
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	Car->SetActorLocation(FVector(0, 0, 90000), false, nullptr, ETeleportType::TeleportPhysics);
	for (const FVector& One : Feet) { if (FVector::Dist2D(One, Car->GetActorLocation()) < 40000.0) { Car->SetActorLocation(FVector(500000, 0, 90000), false, nullptr, ETeleportType::TeleportPhysics); break; } }
	bAway = true;
}

void UBakuParkTester::Finish()
{
	bDone = true;
	const bool bGood = Good >= Number - 1 && Freed == Number && Filled == Feet.Num();
	FString Answer = FString::Join(Notes, TEXT("\n")) + FString::Printf(TEXT("\n%d of %d good, %d came loose, %d of them pushed another one on, %d of %d places filled again\n%s\n"), Good, Number, Freed, CastChecked<ABakuDrivePawn>(GetOwner())->GetTraffic()->Knocked, Filled, Feet.Num(), bGood ? TEXT("PARK OK") : TEXT("PARK FAILED"));
	FString File;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuReport="), File)) { FFileHelper::SaveStringToFile(Answer, *File); }
	UE_LOG(LogBakuDrive, Display, TEXT("%s"), *Answer);
	FPlatformMisc::RequestExit(false);
}
