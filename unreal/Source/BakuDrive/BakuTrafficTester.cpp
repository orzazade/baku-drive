#include "BakuTrafficTester.h"
#include "BakuCrowd.h"
#include "BakuDrive.h"
#include "BakuBreak.h"
#include "BakuBody.h"
#include "BakuDrivePawn.h"
#include "BakuTraffic.h"
#include "Components/BoxComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/OverlapResult.h"
#include "Engine/World.h"
#include "HAL/PlatformMisc.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"

namespace
{
	/** Metres, y north: a big crossing in the middle, the avenue by the sea, the north, a small street of the west, and a gate in the north. */
	const FVector2D Places[] = { { -352, 2353 }, { -300, -420 }, { 2488, 2616 }, { -510, 3931 }, { 1119.9, 5872.3 } };
	constexpr int32 Watched = UE_ARRAY_COUNT(Places);
	constexpr float Watch[Watched] = { 200.0f, 24.0f, 200.0f, 24.0f, 24.0f };	// seconds at each place; a jam needs minutes to grow
	constexpr int32 Least[Watched] = { 20, 13, 15, 15, 5 };	// cars that must be there; few streets lead past the gate, and beside the Old City it was 16 to 17
	constexpr int32 Hits = 5, Fronts = 12, Meets = 6;	// the first ones meet head-on, the others come from behind and stay on the gas
	constexpr float Against[Fronts] = { 45.0f, 45.0f, 55.0f, 70.0f, 70.0f, 90.0f, 25.0f, 35.0f, 45.0f, 45.0f, 60.0f, 60.0f };	// km/h of the player, or more than the other
	constexpr float Beside[Fronts] = { 90.0f, -90.0f, 130.0f, 60.0f, -130.0f, 100.0f, 0.0f, 80.0f, -80.0f, 120.0f, 40.0f, -110.0f };	// cm to the side
	constexpr float Faster[Hits] = { 30.0f, 50.0f, 70.0f, 50.0f, 90.0f };	// km/h faster than the other one
}

UBakuTrafficTester::UBakuTrafficTester()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
}

void UBakuTrafficTester::BeginPlay() { Super::BeginPlay(); }

void UBakuTrafficTester::Go(const FVector& Where, const FVector& Way)
{
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	Car->SetActorTransform(FTransform(Way.ToOrientationQuat(), Where + FVector(0, 0, 40)), false, nullptr, ETeleportType::TeleportPhysics);
	Car->GetMesh()->SetPhysicsLinearVelocity(FVector::ZeroVector);
	Car->GetMesh()->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
}

void UBakuTrafficTester::Look()
{
	const ABakuDrivePawn* Me = CastChecked<ABakuDrivePawn>(GetOwner());
	const TArray<UBakuTraffic::FCar>& All = Me->GetTraffic()->All();
	Looks++;
	Fewest[Part] = FMath::Min(Fewest[Part], All.Num());
	for (int32 i = 0; i < All.Num(); i++)
	{
		const UBakuTraffic::FCar& A = All[i];
		if (A.bHit) { continue; }
		Seen++; Moving += A.V > 1.0f; Speeds += A.V; if (A.V > 1.0f) { Paces.Add(A.V * 3.6f); }
		// Did it drive over its line at red, and was it red already at the look before?
		const UBakuTraffic* Traffic = Me->GetTraffic();
		if (const int32 Is = Traffic->BusOn(A)) { Buses++; BusesAside += Is == 1; }
		const float ToLine = Traffic->ToLine(A);
		if (const FLine* Was = Lines.Find(A.Who); Was && Was->Light == 0 && Was->Far > 0.0f && (Was->Path != A.Route[0] || ToLine < 0.0f) && Traffic->Light(Was->Path) == 0
			// Who was too near to stop when it turned red drives on, as `UBakuTraffic::Red` says.
			&& Was->Far + A.V * Was->Since > A.V * A.V / 14.0f)
		{
			Ran++;
			if (Notes.Num() < 40) { Notes.Add(FString::Printf(TEXT("  %d drove over a red light at x %.0f, y %.0f, path %d, %.0f km/h, %.1f m before the line a moment ago"), i, A.Body->GetComponentLocation().X / 100, -A.Body->GetComponentLocation().Y / 100, Was->Path, A.V * 3.6f, Was->Far)); }
		}
		Lines.Add(A.Who, { A.Route[0], Traffic->Light(A.Route[0]), ToLine, Traffic->Light(A.Route[0]) ? 0.0f : Traffic->RedFor(A.Route[0]) });
		AtRed += A.bRed && A.V < 0.4f;
		// Who is first in its lane may wait for a gap, never this long. Who stands behind others may wait for a second green.
		int32 First = i;
		for (int32 k = 0; k < All.Num(); k++) { if (!All[k].bHit && All[k].Route[0] == A.Route[0] && All[k].S > All[First].S) { First = k; } }
		// A queue goes on over the end of a piece of road: the first on his piece may stand behind the last on the next one.
		auto Before = [&All, Traffic](int32 Who)
		{
			const FString Why = Traffic->Why(Who);
			for (const TCHAR* Word : { TEXT("sees "), TEXT("behind ") }) { if (const int32 Mark = Why.Find(Word); Mark != INDEX_NONE) { const int32 It = FCString::Atoi(*Why.Mid(Mark + FCString::Strlen(Word))); return All.IsValidIndex(It) && It != Who ? It : INDEX_NONE; } }
			return int32(INDEX_NONE);
		};
		// Nor does he stand alone who waits beside a queue of another lane that stands itself.
		const int32 There = A.Waits > 40.0f ? Before(i) : INDEX_NONE;
		if (There != INDEX_NONE && All[There].Waits > 2.0f) { Queued.Add(A.Who, GetWorld()->GetTimeSeconds()); }
		const double* Then = Queued.Find(A.Who);
		const bool bQueues = First != i || (Then && GetWorld()->GetTimeSeconds() - *Then < 8.0) || (A.Waits > 45.0f && (Traffic->Why(i).Contains(TEXT("behind")) || Traffic->Why(i).Contains(TEXT("the player"))));
		// Nor one behind the player, where the street is too narrow to get by, nor the queue behind that one.
		bool bHis = Traffic->Why(First).Contains(TEXT("the player"));
		for (int32 Ahead = i, Steps = 0; Ahead != INDEX_NONE && Steps < 40 && !bHis; Ahead = Before(Ahead), Steps++) { bHis = Traffic->Why(Ahead).Contains(TEXT("the player")); }
		if (!bHis && (A.Waits > (bQueues ? 90.0f : 45.0f) || A.Stands > 140.0f) && !Told.Contains(A.Who))
		{
			Told.Add(A.Who);
			Stuck++;
			if (Notes.Num() < 40 && First != i) { Notes.Add(FString::Printf(TEXT("  the first in its lane is %d, waits %.0f s: %s"), First, All[First].Waits, *Traffic->Why(First))); }
			if (Notes.Num() < 40) { Notes.Add(FString::Printf(TEXT("  %d stands for %.0f s (%.0f with red lights) at x %.0f, y %.0f on path %d: %s"), i, A.Waits, A.Stands, A.Body->GetComponentLocation().X / 100, -A.Body->GetComponentLocation().Y / 100, A.Route[0], *Traffic->Why(i))); }
			// Who stands before him, and what does that one wait for?
			int32 Who = i;
			for (int32 Hop = 0; Hop < 6 && Notes.Num() < 40; Hop++)
			{
				const int32 Ahead = Before(Who);
				if (Ahead == INDEX_NONE) { break; }
				Who = Ahead;
				Notes.Add(FString::Printf(TEXT("    before it %d at x %.0f, y %.0f on path %d, waits %.0f s: %s"), Who, All[Who].Body->GetComponentLocation().X / 100, -All[Who].Body->GetComponentLocation().Y / 100, All[Who].Route[0], All[Who].Waits, *Traffic->Why(Who)));
			}
		}
		const FTransform At = A.Body->GetComponentTransform();
		for (int32 j = i + 1; j < All.Num(); j++)
		{
			if (All[j].bHit) { continue; }
			// Do their boxes overlap? Asked with the corners of the one in the other, both ways, a hand smaller.
			auto In = [](const UBakuTraffic::FCar& P, const UBakuTraffic::FCar& Q)
			{
				for (int32 c = 0; c < 9; c++)
				{
					const FVector Corner((c % 3 - 1) * (P.Half.X - 12.0), (c / 3 - 1) * (P.Half.Y - 12.0), 0.0);
					const FVector Local = Q.Body->GetComponentTransform().InverseTransformPositionNoScale(P.Body->GetComponentTransform().TransformPositionNoScale(Corner));
					if (FMath::Abs(Local.X) < Q.Half.X - 12.0 && FMath::Abs(Local.Y) < Q.Half.Y - 12.0 && FMath::Abs(Local.Z) < 150.0) { return true; }
				}
				return false;
			};
			if (In(A, All[j]) || In(All[j], A))
			{
				Through++;
				if (Notes.Num() < 40) { Notes.Add(FString::Printf(TEXT("  two in one place at x %.0f, y %.0f, %.0f and %.0f km/h, on paths %d and %d"), At.GetLocation().X / 100, -At.GetLocation().Y / 100, A.V * 3.6f, All[j].V * 3.6f, A.Route[0], All[j].Route[0])); }
			}
		}
		if (FVector::Dist2D(At.GetLocation(), Me->GetActorLocation()) > 9000.0) { continue; }
		// A house, a parked car, a lamp: nothing solid may be inside of it, from knee to roof.
		TArray<FOverlapResult> Near;
		FCollisionQueryParams Rule(NAME_None, true, A.Body->GetOwner());
		Rule.AddIgnoredActor(Me);
		GetWorld()->OverlapMultiByChannel(Near, At.GetLocation() + FVector(0, 0, 25), At.GetRotation(), ECC_Visibility, FCollisionShape::MakeBox(FVector(A.Half.X - 15.0, A.Half.Y - 12.0, A.Half.Z - 40.0)), Rule);
		// The physics knows only the lamps and trees near the player.
		const FVector Half = At.GetUnitAxis(EAxis::X) * (A.Half.X - 15.0);
		if (!Me->GetBreaks()->Clear(At.GetLocation() - Half, At.GetLocation() + Half, A.Half.Y - 12.0)) { Walls++; if (Notes.Num() < 40) { Notes.Add(FString::Printf(TEXT("  one drives through a lamp, a tree or a bench at x %.0f, y %.0f"), At.GetLocation().X / 100, -At.GetLocation().Y / 100)); } continue; }
		for (const FOverlapResult& One : Near)
		{
			if (!One.bBlockingHit || !One.GetActor()) { continue; }
			Walls++;
			if (Notes.Num() < 40) { Notes.Add(FString::Printf(TEXT("  one drives through %s at x %.0f, y %.0f"), *(One.GetComponent() && One.GetActor()->IsA<class ABakuCrowd>() ? One.GetActor()->GetName() : GetNameSafe(One.GetComponent() ? One.GetComponent()->GetOuter() : nullptr)), At.GetLocation().X / 100, -At.GetLocation().Y / 100)); }
			break;
		}
		// Its underside is as high over the ground as it should be.
		FHitResult Down;
		if (!GetWorld()->LineTraceSingleByChannel(Down, At.GetLocation(), At.GetLocation() - FVector(0, 0, 400), ECC_Visibility, Rule) || FMath::Abs(Down.Distance - A.Half.Z) > 35.0) { Air++; }
	}
}

int32 UBakuTrafficTester::Victim() const
{
	const TArray<UBakuTraffic::FCar>& All = CastChecked<ABakuDrivePawn>(GetOwner())->GetTraffic()->All();
	for (int32 i = 0; i < All.Num(); i++)
	{
		const UBakuTraffic::FCar& A = All[i];
		// On a straight, with nobody close and free ground behind it.
		if (A.bHit || A.V < 6.0f || !A.Body || A.Past == INDEX_NONE) { continue; }
		const FVector At = A.Body->GetComponentLocation(), Way = A.Body->GetForwardVector();
		bool bFree = true;
		for (int32 j = 0; j < All.Num(); j++) { if (j != i && FVector::DistSquared(All[j].Body->GetComponentLocation(), At) < FMath::Square(2500.0)) { bFree = false; } }
		FHitResult Wall;
		FCollisionQueryParams Rule(NAME_None, true, A.Body->GetOwner());
		Rule.AddIgnoredActor(GetOwner());
		bFree &= !GetWorld()->SweepSingleByChannel(Wall, At - Way * 2200.0 + FVector(0, 0, 60), At + Way * 1500.0 + FVector(0, 0, 60), Way.ToOrientationQuat(), ECC_Visibility, FCollisionShape::MakeBox(FVector(100, 110, 40)), Rule);
		if (bFree) { return i; }
	}
	return INDEX_NONE;
}

void UBakuTrafficTester::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	UBakuTraffic* Traffic = Car->GetTraffic();
	if (!Traffic || Part > Watched + Hits + Fronts) { return; }
	Clock += Delta;
	if (Part < Watched)
	{
		if (Part >= 0 && Clock > Next) { Next += 0.5f; if (Clock > 1.0f) { Look(); } }
		// At the first place, after a while, a wreck with somebody close behind it: he has to find a way round.
		// Where cars are parked on both sides nobody can: then another street, three at the most, and if none is free here the next place where it stays long.
		const bool bTries = Part == 0 || (Part == 2 && (bWreck || Traffic->Rounds == 0));
		if (bTries && bWreck && Traffic->Rounds == 0 && Clock > Lies + 40.0f && Wrecks.Num() < 3) { bWreck = false; }
		if (bTries && Clock > 15.0f && !bWreck)
		{
			const TArray<UBakuTraffic::FCar>& All = Traffic->All();
			for (const UBakuTraffic::FCar& A : All)
			{
				if (A.bHit || A.V < 5.0f || bWreck || FVector::Dist2D(A.Body->GetComponentLocation(), Car->GetActorLocation()) > 14000.0) { continue; }
				// Behind the player's back a wreck is soon taken away.
				const FVector There = A.Body->GetComponentLocation() - Car->GetActorLocation();
				if (There.Size2D() > 8500.0 && (There.GetSafeNormal2D() | Car->GetActorForwardVector()) < 0.35) { continue; }
				if (Wrecks.ContainsByPredicate([&](const FVector& W) { return FVector::Dist2D(W, A.Body->GetComponentLocation()) < 7000.0; })) { continue; }
				// Where cars are parked on both sides nobody can drive round it. Only when no better place comes for a long time.
				const FVector Mid = A.Body->GetComponentLocation(), Way = A.Body->GetForwardVector().GetSafeNormal2D(), Right(-Way.Y, Way.X, 0.0);
				FCollisionQueryParams Rule(NAME_None, false, A.Body->GetOwner());
				Rule.AddIgnoredActor(Car);
				bool bRoom = false;
				for (const double To : { -320.0, 320.0 })
				{
					const FVector Side = Mid + Right * To;
					FHitResult Wall;
					bRoom |= !GetWorld()->SweepSingleByChannel(Wall, Side - Way * 2000.0 + FVector(0, 0, 60), Side + Way * 1600.0 + FVector(0, 0, 60), Way.ToOrientationQuat(), ECC_Visibility, FCollisionShape::MakeBox(FVector(100, 110, 40)), Rule)
						&& Car->GetBreaks()->Clear(Side - Way * 2000.0, Side + Way * 1600.0, 110.0);
				}
				if (!bRoom && (Part == 0 || Clock < Lies + 90.0f)) { continue; }
				const UBakuTraffic::FCar* Follower = All.FindByPredicate([&](const UBakuTraffic::FCar& B) { return !B.bHit && B.Route[0] == A.Route[0] && A.S - B.S > 18.0f && A.S - B.S < 60.0f && FVector::Dist2D(B.Body->GetComponentLocation(), Car->GetActorLocation()) < 14000.0; });
				FVector After;
				if (Follower) { bWreck = true; Tells = 0.0f; Wrecks.Add(A.Body->GetComponentLocation()); Behind = Follower->Who; Lies = Clock; Notes.Add(FString::Printf(TEXT("  a wreck at x %.0f y %.0f"), A.Body->GetComponentLocation().X / 100.0, -A.Body->GetComponentLocation().Y / 100.0)); Traffic->Strike(A.Body, A.Body->GetComponentLocation(), A.Body->GetForwardVector(), -A.Moves, After); break; }
			}
		}
		if (bTries && bWreck && Clock > Lies + 3.0f && Clock < Lies + 40.0f && Clock > Tells)
		{
			Tells = Clock + 5.0f;
			for (int32 i = 0; i < Traffic->All().Num(); i++)
			{
				const UBakuTraffic::FCar& B = Traffic->All()[i];
				if (B.Who != Behind || B.bHit) { continue; }
				Notes.Add(FString::Printf(TEXT("    %.0f s later the one behind it: x %.0f y %.0f, %.0f km/h, waits %.0f s, %.1f m aside: %s"), Clock - Lies, B.Body->GetComponentLocation().X / 100.0, -B.Body->GetComponentLocation().Y / 100.0, B.V * 3.6f, B.Waits, B.Aside, *Traffic->Why(i).Left(160)));
			}
		}
		if (Part >= 0 && Clock < Watch[Part]) { Car->DoHandbrakeStart(); return; }		// the brake would drive it backwards
		if (Part >= 0) { Notes.Add(FString::Printf(TEXT("  place %d: %d horns, %d rounds so far; the last who could not: %s"), Part + 1, Traffic->Horns, Traffic->Rounds, *Traffic->No)); }
		Part++; Clock = 0.0f; Next = 0.0f;
		if (Traffic->Rounds == 0) { bWreck = false; Lies = 0.0f; }
		if (Part < Watched)
		{
			// Beside a car that drives there: first to the place, the cars come round it, and then 30 m before one of them right into its lane.
			Go(FVector(Places[Part].X * 100, -Places[Part].Y * 100, Car->GetActorLocation().Z), FVector::ForwardVector);
			FHitResult Down;
			const FVector High(Places[Part].X * 100, -Places[Part].Y * 100, 30000.0);
			if (GetWorld()->LineTraceSingleByChannel(Down, High, High - FVector(0, 0, 60000), ECC_Visibility)) { Go(Down.ImpactPoint, FVector::ForwardVector); if (Part == 0) { Began = Down.ImpactPoint; } }
			Traffic->Again();
			return;
		}
		StruckThen = Traffic->Struck;
		// Back to the big crossing, where there is always one to run into.
		Go(Began, FVector::ForwardVector); Traffic->Again();
	}
	// Run into five of them from behind.
	Car->DoHandbrakeStop();
	const int32 Which = Part - Watched;
	if (Which >= Hits + Fronts) { Finish(); Part = Watched + Hits + Fronts + 1; return; }
	if (Which >= Hits)
	{
		if (Front(Which - Hits)) { Hit = nullptr; Part++; Clock = 0.0f; Car->DoThrottle(0.0f); Go(Began, FVector::ForwardVector); Traffic->Again(); }
		return;
	}
	if (!Hit)
	{
		const int32 i = Victim();
		if (i == INDEX_NONE)
		{
			if (Clock > 20.0f) { Notes.Add(TEXT("  nobody to run into")); Part++; Go(Began, FVector::ForwardVector); Clock = 0.0f; Traffic->Again(); }
			return;
		}
		const UBakuTraffic::FCar& A = Traffic->All()[i];
		Hit = A.Body; HitName = Traffic->NameOf(A.Look); HitAt = A.Body->GetComponentLocation();
		const FVector Way = A.Body->GetForwardVector();
		Go(HitAt - Way * (A.Half.X + 300.0 + Faster[Which] / 3.6 * 35.0) - FVector(0, 0, A.Half.Z), Way);
		Came = A.V + Faster[Which] / 3.6f;
		Car->GetMesh()->SetPhysicsLinearVelocity(Way * Came * 100.0);
		Clock = 0.0f; Left = Came; Highest = 0.0f; Tipped = 0.0f; Pushed = 0.0f; StruckThen = Traffic->Struck; bRan = false;
		return;
	}
	const UBakuTraffic::FCar* A = Traffic->All().FindByPredicate([&](const UBakuTraffic::FCar& C) { return C.Body.Get() == Hit; });
	if (A && A->bHit)
	{
		if (!bRan) { bRan = true; Clock = 0.0f; HitAt = A->Body->GetComponentLocation(); }
		if (Clock > 0.05f && Clock < 0.6f) { Left = FMath::Min(Left, float(Car->GetVelocity().Size2D() / 100.0)); }
		Pushed = FMath::Max(Pushed, float(FVector::Dist2D(HitAt, A->Body->GetComponentLocation()) / 100.0));
		// Over the ground below it: the street may climb.
			FHitResult Down;
			FCollisionQueryParams Rule(NAME_None, true, A->Body->GetOwner());
			Rule.AddIgnoredActor(Car);
			const FVector At = A->Body->GetComponentLocation();
			if (GetWorld()->LineTraceSingleByChannel(Down, At, At - FVector(0, 0, 2000), ECC_Visibility, Rule)) { if (const float High = float((Down.Distance - A->Half.Z) / 100.0); High > Highest) { Highest = High; HighAt = FString::Printf(TEXT("x %.0f y %.0f z %.1f over %s, %.1f s after"), At.X / 100.0, -At.Y / 100.0, At.Z / 100.0, *GetNameSafe(Down.GetComponent()), Clock); } }
		Tipped = FMath::Max(Tipped, FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(float(A->Body->GetUpVector().Z), -1.0f, 1.0f))));
	}
	if (Clock < (bRan ? 4.0f : 3.0f) && A) { return; }
	// It flies forward, not up; the player's car loses a good part of its speed, but does not stop dead as at a wall.
	Rams++;
	const bool bGood = bRan && Pushed > 1.5f && Highest < 1.2f && Tipped < 60.0f && Left > Came * 0.35f && Left < Came * 0.95f;
	Good += bGood;
	Notes.Add(FString::Printf(TEXT("  into a %s with %.0f km/h more: %s, pushed %.1f m, %.1f m up, tilted %.0f, the player goes on with %.0f of %.0f km/h, highest at %s: %s"), *HitName, Faster[Which], bRan ? TEXT("hit") : TEXT("MISSED"), Pushed, Highest, Tipped, Left * 3.6f, Came * 3.6f, *HighAt, bGood ? TEXT("good") : TEXT("BAD")));
	Hit = nullptr; Part++; Clock = 0.0f; Go(Began, FVector::ForwardVector); Traffic->Again();
}

bool UBakuTrafficTester::Front(int32 Which)
{
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	UBakuTraffic* Traffic = Car->GetTraffic();
	if (!Hit)
	{
		const int32 i = Victim();
		if (i == INDEX_NONE) { if (Clock > 20.0f) { Notes.Add(TEXT("  nobody to meet")); return true; } return false; }
		const UBakuTraffic::FCar& A = Traffic->All()[i];
		Hit = A.Body; HitName = Traffic->NameOf(A.Look);
		const FVector Way = A.Body->GetForwardVector();
		const bool bMeets = Which < Meets;
		Came = Against[Which] / 3.6f + (bMeets ? 0.0f : A.V);
		Go(A.Body->GetComponentLocation() + Way * (A.Half.X + 300.0 + Against[Which] / 3.6 * 35.0 + (bMeets ? A.V * 35.0 : 0.0)) * (bMeets ? 1.0 : -1.0) + A.Body->GetRightVector() * Beside[Which] - FVector(0, 0, A.Half.Z), bMeets ? -Way : Way);
		Car->GetMesh()->SetPhysicsLinearVelocity((bMeets ? -Way : Way) * Came * 100.0);
		Clock = 0.0f; Highest = 0.0f; Tipped = 0.0f; Theirs = 0.0f; TheirTip = 0.0f; StruckThen = Traffic->Struck;
		return false;
	}
	// The foot stays on the gas, as that of an angry player.
	Car->DoThrottle(1.0f);
	const FVector At = Car->GetMesh()->GetComponentLocation();
	FHitResult Down;
	if (Clock > 0.3f && GetWorld()->LineTraceSingleByObjectType(Down, At + FVector(0, 0, 60), At - FVector(0, 0, 3000), FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(NAME_None, false, Car)))
	{
		Highest = FMath::Max(Highest, float((At.Z + Car->GetBody()->GroundOfOwn() - Down.ImpactPoint.Z) / 100.0));
		Tipped = FMath::Max(Tipped, FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(float(Car->GetActorUpVector().Z), -1.0f, 1.0f))));
	}
	if (const UBakuTraffic::FCar* A = Traffic->All().FindByPredicate([&](const UBakuTraffic::FCar& C) { return C.Body.Get() == Hit; }); A && A->bHit)
	{
		const FVector There = A->Body->GetComponentLocation();
		if (GetWorld()->LineTraceSingleByObjectType(Down, There, There - FVector(0, 0, 3000), FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(NAME_None, false, Car)))
		{
			Theirs = FMath::Max(Theirs, float((Down.Distance - A->Half.Z) / 100.0));
			TheirTip = FMath::Max(TheirTip, FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(float(A->Body->GetUpVector().Z), -1.0f, 1.0f))));
		}
	}
	if (Clock < 4.0f) { return false; }
	const bool bHit = Traffic->Struck > StruckThen, bGood = bHit && Highest < 0.8f && Tipped < 40.0f && Theirs < 1.0f && TheirTip < 50.0f;
	FrontsGood += bGood;
	Notes.Add(FString::Printf(TEXT("  %s a %s at %.0f km/h, %.1f m beside: %s, the player comes %.1f m up, tilted %.0f, the other %.1f m, tilted %.0f: %s"), Which < Meets ? TEXT("head-on with") : TEXT("on the gas into"), *HitName, Against[Which], Beside[Which] / 100.0f, bHit ? TEXT("hit") : TEXT("missed"), Highest, Tipped, Theirs, TheirTip, bGood ? TEXT("good") : TEXT("BAD")));
	return true;
}

void UBakuTrafficTester::Finish()
{
	const UBakuTraffic* Traffic = CastChecked<ABakuDrivePawn>(GetOwner())->GetTraffic();
	const float Mean = Seen ? Speeds / Seen * 3.6 : 0.0;
	Paces.Sort();
	if (Paces.Num()) { Notes.Insert(FString::Printf(TEXT("  of those that drive every second is faster than %.0f km/h, every tenth faster than %.0f, the fastest %.0f"), Paces[Paces.Num() / 2], Paces[Paces.Num() * 9 / 10], Paces.Last()), 0); }
	bool bMany = true;
	FString Count;
	for (int32 i = 0; i < Watched; i++) { bMany &= Fewest[i] >= Least[i] && Fewest[i] < 1000; Count += FString::Printf(TEXT("%s%d"), i ? TEXT(", ") : TEXT(""), Fewest[i]); }
	FString Text = FString::Printf(TEXT("%d places, %d looks, at least %s cars there; %.0f%% of them drive, %.0f km/h on average; %d times two in one place, %d times through something solid, %d times not on the ground, %d of them stood too long; %.0f%% wait at a red light, %d drove over one; %d horns, %d drove round something, %d knocked on; slowest picture %.1f ms, %d over 6\n"),
		Watched, Looks, *Count, Seen ? 100.0 * Moving / Seen : 0.0, Mean, Through, Walls, Air, Stuck, Seen ? 100.0 * AtRed / Seen : 0.0, Ran, Traffic->Horns, Traffic->Rounds, Traffic->Knocked, Traffic->Slowest, Traffic->Slow);
	for (const FString& Note : Notes) { Text += Note + TEXT("\n"); }
	Text += FString::Printf(TEXT("  buses: seen %d times, %.0f%% of that in a small street (some are needed, 25%% allowed)\n"), Buses, Buses ? 100.0 * BusesAside / Buses : 0.0);
	const bool bGood = Traffic->IsOn() && Buses > 0 && BusesAside * 4 <= Buses && bMany && Mean > 12.0f && Moving * 10 > Seen * 5 && Through * 200 <= Seen && Walls * 200 <= Seen && Air * 50 <= Seen && Stuck == 0 && Ran == 0 && AtRed > 0 && Wrecks.Num() > 0 && Traffic->Rounds > 0 && Rams == Hits && Good >= Hits - 1 && FrontsGood == Fronts && Traffic->SlowShare() < 0.01f && Traffic->Slowest < 100.0f;
	Text += bGood ? TEXT("TRAFFIC OK\n") : TEXT("TRAFFIC FAILED\n");
	UE_LOG(LogBakuDrive, Display, TEXT("%s"), *Text);
	FString Report;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuReport="), Report)) { FFileHelper::SaveStringToFile(Text, *Report); }
	FPlatformMisc::RequestExit(false);
}
