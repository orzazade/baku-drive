#include "BakuRamTester.h"
#include "BakuCrash.h"
#include "BakuDrive.h"
#include "BakuCrashSound.h"
#include "BakuDrivePawn.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/OverlapResult.h"
#include "Engine/World.h"
#include "Framework/Application/IInputProcessor.h"
#include "Framework/Application/SlateApplication.h"
#include "HAL/PlatformMisc.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Engine/StaticMesh.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace
{
	constexpr float RunUp = 13.0f;		// metres from the car's middle to the wall
	constexpr float Nose = 2.3f;		// metres from the car's middle to its front
	const FVector Up(0.0, 0.0, 100.0);
}

const UBakuRamTester::FStyle UBakuRamTester::Styles[5] = {
	{ TEXT("straight at 50"), 14.0f, 0.0f, false }, { TEXT("straight at 90"), 25.0f, 0.0f, false }, { TEXT("slanting at 70"), 19.5f, 40.0f, false },
	{ TEXT("backwards at 35"), 10.0f, 0.0f, true }, { TEXT("along the wall at 30"), 8.5f, 65.0f, false } };

UBakuRamTester::UBakuRamTester()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UBakuRamTester::BeginPlay()
{
	Super::BeginPlay();
	FString File, Text;
	TArray<TSharedPtr<FJsonValue>> All;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuHouses="), File) && FFileHelper::LoadFileToString(Text, *File) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), All))
	{
		for (const TSharedPtr<FJsonValue>& One : All)
		{
			// Streets go through these.
			const TArray<TSharedPtr<FJsonValue>>& Rings = One->AsObject()->GetArrayField(TEXT("rings"));
			if (Rings.IsEmpty() || One->AsObject()->GetBoolField(TEXT("arch"))) { continue; }
			TArray<FVector2D>& Line = Houses.AddDefaulted_GetRef();
			for (const TSharedPtr<FJsonValue>& P : Rings[0]->AsArray()) { Line.Add(FVector2D(P->AsArray()[0]->AsNumber() * 100.0, -P->AsArray()[1]->AsNumber() * 100.0)); }
		}
	}
	TryKeys();
	for (const int32 Hit : { 2, 7, 14, 25 }) { BakuCrashSound::Save(BakuCrashSound::Make(float(Hit), Hit), FPaths::ProjectDir() / FString::Printf(TEXT("../target/peek/crash-%02d.wav"), Hit)); }
	int32 Wanted = 40;
	FParse::Value(FCommandLine::Get(), TEXT("BakuRam="), Wanted);
	FindWalls(Wanted);
	UE_LOG(LogBakuDrive, Display, TEXT("Ram: %d walls"), Walls.Num());
	if (Walls.IsEmpty()) { Finish(); return; }
	Place();
}

bool UBakuRamTester::InHouse(const FVector& At) const
{
	for (const TArray<FVector2D>& Line : Houses)
	{
		bool bIn = false;
		for (int32 i = 0, k = Line.Num() - 1; i < Line.Num(); k = i++)
		{
			const FVector2D& A = Line[i], & B = Line[k];
			if ((A.Y > At.Y) != (B.Y > At.Y) && At.X < (B.X - A.X) * (At.Y - A.Y) / (B.Y - A.Y) + A.X) { bIn = !bIn; }
		}
		if (bIn) { return true; }
	}
	return false;
}

// Some ground floors stand back behind pillars. The outline on the map goes round the pillars, so a car between them is inside the outline and still in the open:
// nothing stands between it and the street, and the wall comes right behind. That it has not yet passed the wall it was sent at, `Judge` looks at itself.
bool UBakuRamTester::InRecess(const FVector& At, const FVector& Way) const
{
	FCollisionQueryParams Exact(NAME_None, true, GetOwner());
	const FVector Car = At + FVector(0.0, 0.0, 40.0);
	FVector Out = Car;
	while (InHouse(Out)) { Out -= Way * 25.0; if (FVector::Dist2D(Out, Car) > 500.0) { return false; } }
	FHitResult Hit;
	return !GetWorld()->LineTraceSingleByChannel(Hit, Out, Car, ECC_Visibility, Exact) && GetWorld()->LineTraceSingleByChannel(Hit, Car, Car + Way * 500.0, ECC_Visibility, Exact);
}

void UBakuRamTester::TryKeys()
{
	// What the system sends for the keys at W, A, S and D: on an English, an Azeri and a Russian keyboard.
	struct FBoard { const TCHAR* Name; TCHAR Types[4]; };
	const FBoard Boards[] = { { TEXT("English"), { 'w', 'a', 's', 'd' } }, { TEXT("Azeri"), { 0x00FC, 'a', 's', 'd' } }, { TEXT("Russian"), { 0x0446, 0x0444, 0x044B, 0x0432 } } };
	const int32 Places[4] = { 13, 0, 1, 2 };
	const FKey Wanted[4] = { EKeys::W, EKeys::A, EKeys::S, EKeys::D };
	struct FEar : public IInputProcessor
	{
		FKey Heard;
		virtual void Tick(const float, FSlateApplication&, TSharedRef<ICursor>) override {}
		virtual bool HandleKeyDownEvent(FSlateApplication&, const FKeyEvent& Event) override { Heard = Event.GetKey(); return false; }
	};
	if (!FSlateApplication::IsInitialized()) { Keys = TEXT("keys: no window system, not tried"); return; }
	const TSharedRef<FEar> Ear = MakeShared<FEar>();
	FSlateApplication::Get().RegisterInputPreProcessor(Ear);
	for (const FBoard& Board : Boards)
	{
		Keys += FString::Printf(TEXT("%s%s keyboard "), Keys.IsEmpty() ? TEXT("keys: ") : TEXT(", "), Board.Name);
		for (int32 i = 0; i < 4; i++)
		{
			Ear->Heard = EKeys::Invalid;
			FSlateApplication::Get().OnKeyDown(Places[i], Board.Types[i], false);
			FSlateApplication::Get().OnKeyUp(Places[i], Board.Types[i], false);
			Keys += Ear->Heard == Wanted[i] ? Wanted[i].ToString() : TEXT("-");
			bKeysGood &= Ear->Heard == Wanted[i];
		}
	}
	FSlateApplication::Get().UnregisterInputPreProcessor(Ear);
}

/** What a thing is by its shape: "wallsoviet5_3_15", "CrashRail". The finished app knows no other names. */
static FString WhatIs(const UPrimitiveComponent* Part, const AActor* Whole)
{
	const UStaticMeshComponent* Shape = Cast<UStaticMeshComponent>(Part);
	return Shape && Shape->GetStaticMesh() ? Shape->GetStaticMesh()->GetName() : Whole ? Whole->GetActorNameOrLabel() : FString();
}

void UBakuRamTester::FindWalls(int32 Wanted)
{
	bRails = FParse::Param(FCommandLine::Get(), TEXT("BakuRails"));
	Least = Wanted * 4 / 5;
	FString Text;
	TSharedPtr<FJsonObject> City;
	if (!FFileHelper::LoadFileToString(Text, *BakuFile(TEXT("city.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), City)) { return; }
	TArray<FWall> All;
	FCollisionQueryParams Exact(NAME_None, true, GetOwner());
	for (const TSharedPtr<FJsonValue>& Street : City->GetArrayField(TEXT("streets")))
	{
		const TArray<TSharedPtr<FJsonValue>>& Line = Street->AsObject()->GetArrayField(TEXT("line"));
		for (int32 i = 2; i + 1 < Line.Num(); i += 6)
		{
			auto Spot = [&](int32 k) { const TArray<TSharedPtr<FJsonValue>>& P = Line[k]->AsArray(); return FVector(P[0]->AsNumber() * 100.0, -P[1]->AsNumber() * 100.0, P[2]->AsNumber() * 100.0); };
			const FVector At = Spot(i), Along = (Spot(i + 1) - At).GetSafeNormal2D();
			for (const double Side : { -1.0, 1.0 })
			{
				const FVector Way(-Along.Y * Side, Along.X * Side, 0.0);
				FHitResult Hit, Floor;
				if (!GetWorld()->LineTraceSingleByChannel(Hit, At + Up, At + Up + Way * 3000.0, ECC_Visibility, Exact)) { continue; }
				const float Far = Hit.Distance / 100.0f;
				const FString Name = WhatIs(Hit.GetComponent(), Hit.GetActor());
				if (bRails)
				{
					// The rail stands close to the middle of the road, so the car comes from the other edge.
					if (Far < 3.0f || Far > 9.0f || FVector::DotProduct(Hit.ImpactNormal, Way) > -0.7 || !(Name.StartsWith(TEXT("Crash")) || Name.StartsWith(TEXT("Median")))) { continue; }
				}
				else if (Far < 6.0f || FVector::DotProduct(Hit.ImpactNormal, Way) > -0.9 || !(Name.StartsWith(TEXT("wall")) || Name.StartsWith(TEXT("skin")) || Name.StartsWith(TEXT("houses")) || Name.StartsWith(TEXT("tile")))) { continue; }
				const FVector Face = -Hit.ImpactNormal.GetSafeNormal2D();
				FWall Wall{ At + Way * FMath::Max(0.0f, Far - RunUp) * 100.0f, Way, FMath::Min(Far, RunUp), Name, Face };
				if (bRails) { Wall = FWall{ At + Way * (Far - 9.0f) * 100.0f, Way, 9.0f, Name, Face }; }
				// No lamp, tree or parked car in the way.
				const FCollisionShape Body = FCollisionShape::MakeBox(FVector(200.0, 95.0, 40.0));
				if (GetWorld()->SweepSingleByChannel(Hit, Wall.From + Up * 1.3, Wall.From + Up * 1.3 + Way * (Wall.Far - 3.0f) * 100.0f, Way.ToOrientationQuat(), ECC_Vehicle, Body, Exact)) { continue; }
				if (!GetWorld()->LineTraceSingleByChannel(Floor, Wall.From + Up * 2.0, Wall.From - Up * 3.0, ECC_Visibility, Exact)) { continue; }
				Wall.From = Floor.ImpactPoint;
				All.Add(Wall);
			}
		}
	}
	UE_LOG(LogBakuDrive, Display, TEXT("Ram: %d walls stand free along the streets"), All.Num());
	const float Step = FMath::Max(1.0f, All.Num() / float(Wanted));
	for (float i = Step / 2.0f; i < All.Num() && Walls.Num() < Wanted; i += Step) { Walls.Add(All[int32(i)]); }
}

void UBakuRamTester::Place()
{
	ABakuDrivePawn* Car = Cast<ABakuDrivePawn>(GetOwner());
	const FWall& Wall = Walls[Now];
	// A slanting car starts nearer to the wall, so it stays on the free strip.
	const FVector Start = Wall.From + Wall.Way * FMath::Max(0.0f, Wall.Far - (Style().Turn != 0.0f ? 5.0f : RunUp)) * 100.0f;
	Car->DoThrottle(0.0f); Car->DoBrake(0.0f); Car->DoSteering(0.0f); Car->DoBrakeStop();
	Car->SetActorTransform(FTransform((Style().bBackwards ? -Course() : Course()).ToOrientationRotator(), Start + FVector(0.0, 0.0, 40.0)), false, nullptr, ETeleportType::TeleportPhysics);
	Car->GetMesh()->SetPhysicsLinearVelocity(FVector::ZeroVector);
	Car->GetMesh()->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
	Car->GetChaosVehicleMovement()->SetTargetGear(1, true);
	Phase = 0; Clock = 0.0f; Fast = 0.0f; Back = 0.0f;
}

void UBakuRamTester::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	ABakuDrivePawn* Car = Cast<ABakuDrivePawn>(GetOwner());
	if (bDone || !Walls.IsValidIndex(Now) || !Car) { return; }
	Clock += Delta;
	const FWall& Wall = Walls[Now];
	const float Speed = FVector::DotProduct(Car->GetVelocity(), Wall.Way) / 100.0f;	// towards the wall
	// The bounce counts away from the wall itself: along a wall that stands 8 degrees askew, the scrape would look like a bounce.
	const float Off = FVector::DotProduct(Car->GetVelocity(), Wall.Face) / 100.0f;
	auto Drive = [&](bool bAhead) { if (bAhead) { Car->DoThrottle(1.0f); } else { Car->DoBrake(1.0f); } };
	switch (Phase)
	{
	case 0:	// it settles on its wheels
		if (Clock < 1.0f) { return; }
		Car->GetMesh()->WakeAllRigidBodies();	// a standing car sleeps, and then a push does nothing
		Car->GetMesh()->SetPhysicsLinearVelocity(Course() * Style().Speed * 100.0);
		Phase = 1; Clock = 0.0f; Crashes = Car->GetCrash()->Count; Square = 0.0f;
		return;
	case 1:	// full gas until it hits
		Drive(!Style().bBackwards);
		// The wheels stood still when it was thrown forward. All four are driven, so they need a moment to spin as fast as the road runs.
		if (Clock < 0.25f && Speed >= Fast * 0.5f && Car->GetCrash()->Count == Crashes) { Car->GetMesh()->SetPhysicsLinearVelocity(Course() * Style().Speed * 100.0 + FVector(0.0, 0.0, Car->GetVelocity().Z)); }
		Fast = FMath::Max(Fast, Speed);
		if (Clock > 0.1f && Speed < Fast * 0.5f) { Phase = 2; Clock = 0.0f; Car->DoThrottle(0.0f); Car->DoBrake(0.0f); Back = FMath::Min(Off, 0.0f); return; }
		if (Clock > 2.5f) { Missed++; Notes.Add(FString::Printf(TEXT("  missed: %s, went %.0f of %.0f m, fastest %.0f, now %.0f km/h, %s"), Style().Name, FVector::DotProduct(Car->GetActorLocation() - Wall.From, Wall.Way) / 100.0, Wall.Far, Fast * 3.6f, Speed * 3.6f, *Around())); if (++Now < Walls.Num()) { Place(); } else { Finish(); } }
		return;
	case 2:	// feet off, look how far it comes back
		// Later it may roll down a hill, that is no bounce.
		if (Clock < 0.6f)
		{
			// In a corner it may be the other wall that was hit. Sliding off along that one is no bounce, so what counts is the way off the wall that was hit.
			const UBakuCrash* Crash = Car->GetCrash();
			const bool bFelt = Crash->Count > Crashes;
			if (bFelt && Square != Crash->Square) { Square = Crash->Square; Back = 0.0f; }
			Back = FMath::Min(Back, bFelt ? static_cast<float>(FVector::DotProduct(Car->GetVelocity(), -Crash->OffWall()) / 100.0) : Off);
		}
		if (Clock > 1.5f) { Judge(); Phase = 3; Clock = 0.0f; Rest = Car->GetActorLocation(); }
		return;
	default:	// and away again, the way it came
		Drive(Style().bBackwards);
		if (Clock < 4.0f) { return; }
		if (FVector::Dist2D(Rest, Car->GetActorLocation()) < 150.0)
		{
			// By the ground, a kerb or a house: that is our fault. By a parked car or a lamp: that is life, and R helps.
			const FString By = Around();
			const FString Things = By.RightChop(By.Find(TEXT("touching ")) + 9);
			TArray<FString> Names;
			Things.ParseIntoArray(Names, TEXT(" "));
			const bool bThing = Names.ContainsByPredicate([](const FString& Name) { return !Name.Contains(TEXT("_")); });
			(bThing ? ByThing : Held)++;
			Notes.Add(FString::Printf(TEXT("  held at x %.0f, y %.0f, %s, %s"), Rest.X / 100.0, -Rest.Y / 100.0, Style().Name, *Around()));
		}
		// Every fifth time also press R: the car has to stand on a street again, outside every house.
		if (Now % 5 == 0)
		{
			Car->DoResetVehicle();
			if (InHouse(Car->GetActorLocation()) || FVector::Dist2D(Rest, Car->GetActorLocation()) > 20000.0) { Lost++; Notes.Add(FString::Printf(TEXT("  R left it at x %.0f, y %.0f, %.0f m from where it lay"), Car->GetActorLocation().X / 100.0, -Car->GetActorLocation().Y / 100.0, FVector::Dist2D(Rest, Car->GetActorLocation()) / 100.0)); }
		}
		if (++Now < Walls.Num()) { Place(); } else { Finish(); }
	}
}

FString UBakuRamTester::Around() const
{
	const ABakuDrivePawn* Car = Cast<ABakuDrivePawn>(GetOwner());
	const UChaosWheeledVehicleMovementComponent* Wheels = Cast<UChaosWheeledVehicleMovementComponent>(Car->GetChaosVehicleMovement());
	FString Text = FString::Printf(TEXT("%.1f m up, tilted %.0f, gear %d, wheels"), (Car->GetActorLocation().Z - Walls[Now].From.Z) / 100.0, FMath::RadiansToDegrees(FMath::Acos(Car->GetActorUpVector().Z)), Wheels->GetCurrentGear());
	for (int32 i = 0; i < Wheels->GetNumWheels(); i++) { Text += Wheels->GetWheelState(i).bInContact ? TEXT("+") : TEXT("-"); }
	TArray<FOverlapResult> Near;
	GetWorld()->OverlapMultiByObjectType(Near, Car->GetMesh()->Bounds.Origin, Car->GetActorQuat(), FCollisionObjectQueryParams(FCollisionObjectQueryParams::AllObjects),
		FCollisionShape::MakeBox(FVector(230, 100, 45)), FCollisionQueryParams(NAME_None, true, Car));
	TSet<FString> Names;
	for (const FOverlapResult& One : Near) { if (One.GetActor()) { Names.Add(WhatIs(One.GetComponent(), One.GetActor())); } }
	return Text + TEXT(", touching ") + FString::Join(Names.Array(), TEXT(" "));
}

void UBakuRamTester::Judge()
{
	const FWall& Wall = Walls[Now];
	const float Gone = FVector::DotProduct(GetOwner()->GetActorLocation() - Wall.From, Wall.Way) / 100.0f;
	Hits++;
	// Back is measured square off the wall, so it goes with the part of the speed that went square into it.
	const float Into = Square > 0.0f ? Square : Fast * FMath::Max(static_cast<float>(FVector::DotProduct(Wall.Way, Wall.Face)), 0.3f);
	Bounce.Add(-Back / FMath::Max(Into, 1.0f));
	// Real cars bounce relatively more off a wall when slow: about half of a walking speed, a third and less from 25 km/h on.
	bBounceGood &= Bounce.Last() < FMath::GetMappedRangeValueClamped(FVector2f(4.0f, 7.0f), FVector2f(0.55f, 0.35f), Into);
	if (Bounce.Last() > 0.3f) { Notes.Add(FString::Printf(TEXT("  bounced back with %.1f of %.1f m/s at x %.0f, y %.0f, %s, %s"), -Back, Fast, GetOwner()->GetActorLocation().X / 100.0, -GetOwner()->GetActorLocation().Y / 100.0, Style().Name, *Around())); }
	// The furthest corner of the car, whichever way it stands now.
	const FVector Ahead = GetOwner()->GetActorForwardVector(), Right = GetOwner()->GetActorRightVector();
	if (GetOwner()->GetActorUpVector().Z < 0.5) { Rolled++; Notes.Add(FString::Printf(TEXT("  rolled over at x %.0f, y %.0f, %s"), GetOwner()->GetActorLocation().X / 100.0, -GetOwner()->GetActorLocation().Y / 100.0, Style().Name)); }
	const float Deep = Gone + FMath::Abs(FVector::DotProduct(Ahead, Wall.Way)) * Nose + FMath::Abs(FVector::DotProduct(Right, Wall.Way)) * 1.0f - Wall.Far;
	if (bRails ? Gone > Wall.Far + 0.5f : InHouse(GetOwner()->GetActorLocation()) && !(Gone < Wall.Far && InRecess(GetOwner()->GetActorLocation(), Wall.Way)))
	{
		Inside++;
		Notes.Add(FString::Printf(TEXT("  %.1f m inside at x %.0f, y %.0f, %s: %s"), Deep, GetOwner()->GetActorLocation().X / 100.0, -GetOwner()->GetActorLocation().Y / 100.0, Style().Name, *Around()));
	}
}

void UBakuRamTester::Finish()
{
	bDone = true;
	Bounce.Sort();
	FString Text = FString::Printf(TEXT("%d walls hit, %d missed: %d times inside a house, %d times held by the ground or a wall, %d times by a parked car or lamp, %d times rolled over, %d times R did not help, bounce back %.0f%% of the speed (middle), %.0f%% (most)\n"),
		Hits, Missed, Inside, Held, ByThing, Rolled, Lost, Bounce.IsEmpty() ? 0.0f : Bounce[Bounce.Num() / 2] * 100.0f, Bounce.IsEmpty() ? 0.0f : Bounce.Last() * 100.0f);
	for (const FString& Note : Notes) { Text += Note + TEXT("\n"); }
	Text += Keys + TEXT("\n");
	// The robot only backs out straight. One wall in 25 may hold it: a player turns the wheel or presses R. One in 25 may roll it over on a steep bank: it is set up again.
	const bool bGood = (bRails || !Houses.IsEmpty()) && Walls.Num() >= Least && Hits * 2 > Walls.Num() && Inside + Lost == 0 && Held * 25 <= Hits && Rolled * 25 <= Hits && bKeysGood && !Bounce.IsEmpty() && bBounceGood;
	Text += bGood ? TEXT("RAM OK\n") : TEXT("RAM FAILED\n");
	UE_LOG(LogBakuDrive, Display, TEXT("Ram: %s"), *Text);
	FString Report;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuReport="), Report)) { FFileHelper::SaveStringToFile(Text, *Report); }
	FPlatformMisc::RequestExit(false);
}
