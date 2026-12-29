#include "BakuMetroSigns.h"
#include "BakuDrive.h"
#include "BakuDrivePawn.h"
#include "BakuHelp.h"
#include "BakuMetro.h"
#include "BakuMetroRide.h"
#include "BakuWalker.h"
#include "Components/CapsuleComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"

namespace
{
	constexpr double SignHalf = 60.0;	// cm: half a side of the lit box
	/** The middle of the lit box over the foot of its post; `-BakuMetroSignHigh=` for a city with other posts. */
	double High_() { float Cm = 560.0f; FParse::Value(FCommandLine::Get(), TEXT("BakuMetroSignHigh="), Cm); return Cm; }
	constexpr double Pace_ = 25.0, Lift_ = 45.0;
	FString NameOfPart(const UPrimitiveComponent* What)
	{
		const UStaticMeshComponent* Part = Cast<UStaticMeshComponent>(What);
		return Part && Part->GetStaticMesh() ? Part->GetStaticMesh()->GetName() : GetNameSafe(What);
	}
	/** What a player needs: from so much of the street each M is seen, and our own buildings hide it from no more than so much. Decided on 28 Dec 2026, after the maker said it is hard to find where to enter. The
	 *  map maker leaves out trees up to 80 % (sight.rs); do not lower these to get a green test. */
	constexpr double SeenFrom = 0.6, BuiltUp = 0.1;
	/** Trees stop no ray, but they hide what is behind them. */
	bool IsTree(const FString& Name)
	{
		for (const TCHAR* Kind : { TEXT("Acacia"), TEXT("Plane"), TEXT("Pine"), TEXT("Olive"), TEXT("Mulberry"), TEXT("Cypress"), TEXT("Palm"), TEXT("Oleander"), TEXT("Tree") }) { if (Name.Contains(Kind)) { return true; } }
		return false;
	}
	FString Most(const TMap<FString, int32>& Of)
	{
		TArray<TPair<FString, int32>> All;
		for (const auto& One : Of) { All.Add({ One.Key, One.Value }); }
		All.Sort([](const TPair<FString, int32>& A, const TPair<FString, int32>& B) { return A.Value > B.Value; });
		TArray<FString> Out;
		for (int32 i = 0; i < FMath::Min(5, All.Num()); i++) { Out.Add(FString::Printf(TEXT("%s %d"), *All[i].Key, All[i].Value)); }
		return FString::Join(Out, TEXT(", "));
	}
}

bool UBakuMetroSigns::ShouldCreateSubsystem(UObject* Outer) const { return Super::ShouldCreateSubsystem(Outer) && FParse::Param(FCommandLine::Get(), TEXT("BakuMetroSigns")); }
void UBakuMetroSigns::Check(bool bFine, const FString& What) { Notes.Add((bFine ? TEXT("ok     ") : TEXT("WRONG  ")) + What); Bad += !bFine; UE_LOG(LogBakuDrive, Display, TEXT("%s"), *Notes.Last()); }
FVector UBakuMetroSigns::Feet() const { return He->GetActorLocation() - FVector(0.0, 0.0, He->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()); }

bool UBakuMetroSigns::FindSign(const FVector& Near, FVector& Middle) const
{
	double Least = 1700.0;
	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
	{
		TInlineComponentArray<UInstancedStaticMeshComponent*> Parts(*It);
		for (const UInstancedStaticMeshComponent* Part : Parts)
		{
			if (!NameOfPart(Part).EndsWith(TEXT("SignMetro"))) { continue; }
			for (const int32 i : Part->GetInstancesOverlappingSphere(Near, 2500.0))
			{
				FTransform At;
				Part->GetInstanceTransform(i, At, true);
				const double Far = FVector::Dist2D(At.GetLocation(), Near);
				if (Far < Least) { Least = Far; Middle = At.GetLocation() + FVector(0.0, 0.0, High_()); }
			}
		}
	}
	return Least < 1700.0;
}

void UBakuMetroSigns::Look(const FVector& In, const FVector& Sign, FCount& Of)
{
	const UWorld* World = GetWorld();
	const FCollisionQueryParams Not(SCENE_QUERY_STAT(BakuMetroSigns), true, He.Get());
	// The crowns of the trees round here.
	TArray<TPair<FBox, FString>> Crowns;
	for (TActorIterator<AActor> It(World); It; ++It)
	{
		TInlineComponentArray<UInstancedStaticMeshComponent*> Parts(*It);
		for (const UInstancedStaticMeshComponent* Part : Parts)
		{
			const FString Name = NameOfPart(Part);
			if (!IsTree(Name)) { continue; }
			const FBox Own = Part->GetStaticMesh()->GetBoundingBox();
			for (const int32 i : Part->GetInstancesOverlappingSphere(Sign, 11000.0))
			{
				FTransform At;
				Part->GetInstanceTransform(i, At, true);
				// As wide as the tree is: the box round a turned box is up to 41 % wider, and hid signs behind leaves that nobody sees.
				const FVector Half = Own.GetExtent() * At.GetScale3D().GetAbs();
				FBox Tree = FBox::BuildAABB(At.TransformPosition(Own.GetCenter()), Half);
				Tree.Min.Z += 0.3 * (Tree.Max.Z - Tree.Min.Z);	// below there is only the trunk
				Crowns.Add({ Tree, Name });
			}
		}
	}
	const auto Clear = [&](const FVector& From, const FVector& To, double Near, FString* Why)
	{
		// What stands there always: no car that drives by, and not the walls that only stop a body and that nobody sees.
		FCollisionQueryParams Skip = Not;
		FHitResult Hit;
		for (int32 i = 0; i < 24 && World->LineTraceSingleByObjectType(Hit, From, To, FCollisionObjectQueryParams(ECC_WorldStatic), Skip); i++)
		{
			const UPrimitiveComponent* What = Hit.GetComponent();
			if (What && (!What->IsVisible() || What->bHiddenInGame || !What->IsA<UStaticMeshComponent>())) { Skip.AddIgnoredComponent(What); continue; }
			if (FVector::Dist(Hit.ImpactPoint, To) <= Near) { break; }
			if (Why) { *Why = NameOfPart(What); }
			return false;
		}
		for (const auto& Crown : Crowns)
		{
			// Leaves fill an egg inside of the box.
			const FVector Half = Crown.Key.GetExtent() * 0.85, Middle = Crown.Key.GetCenter(), A = (From - Middle) / Half, B = (To - Middle) / Half;
			if (FMath::PointDistToSegment(FVector::ZeroVector, A, B) < 1.0) { if (Why) { *Why = Crown.Value; } return false; }
		}
		return true;
	};
	const ABakuDrivePawn* Car = Cast<ABakuWalker>(He.Get()) ? Cast<ABakuWalker>(He.Get())->Car.Get() : nullptr;
	if (!Car) { return; }
	TSet<FIntPoint> Had;
	int32 Views = 0, Seen = 0, Built = 0;
	for (const double Far : { 8000.0, 9000.0, 10000.0 })
	{
		for (int32 k = 0; k < 36; k++)
		{
			FTransform Lane;
			if (!Car->GetHelp()->RoadNear(Sign + FRotator(0.0, 10.0 * k, 0.0).Vector() * Far, 10.0 * k, Lane)) { continue; }
			const double Real = FVector::Dist2D(Lane.GetLocation(), Sign);
			if (Real < 7500.0 || Real > 10500.0) { continue; }
			bool bOld = false;
			Had.Add(FIntPoint(FMath::RoundToInt32(Lane.GetLocation().X / 500.0), FMath::RoundToInt32(Lane.GetLocation().Y / 500.0)), &bOld);
			if (bOld) { continue; }
			// The eye of a driver.
			FHitResult Road;
			if (!World->LineTraceSingleByChannel(Road, Lane.GetLocation() + FVector(0.0, 0.0, 300.0), Lane.GetLocation() - FVector(0.0, 0.0, 500.0), ECC_WorldStatic, Not)) { continue; }
			const FVector Eye = Road.ImpactPoint + FVector(0.0, 0.0, 125.0);
			if (!Clear(Eye, In + FVector(0.0, 0.0, 200.0), 300.0, nullptr)) { continue; }
			Of.Views++; Views++;
			// The middle of the box and four spots round it: three of the five have to be free.
			int32 Free = 0;
			FString Why;
			const FVector Aside = FVector::CrossProduct((Sign - Eye).GetSafeNormal2D(), FVector::UpVector) * SignHalf * 0.7;
			for (const FVector& Spot : { Sign, Sign + Aside + FVector(0.0, 0.0, 42.0), Sign - Aside + FVector(0.0, 0.0, 42.0), Sign + Aside - FVector(0.0, 0.0, 42.0), Sign - Aside - FVector(0.0, 0.0, 42.0) }) { Free += Clear(Eye, Spot, 100.0, &Why); }
			if (Free >= 3) { Of.Clear++; Seen++; } else { Of.Hides.FindOrAdd(Why)++; Built += !IsTree(Why); }
		}
	}
	if (Seen < SeenFrom * Views || Built > BuiltUp * Views) { Of.Dim.Add(FString::Printf(TEXT("the M at %s is seen from %d of %d places, a building hides it from %d"), *(Sign / 100.0).ToCompactString(), Seen, Views, Built)); }
}

bool UBakuMetroSigns::Begin(const FVector& Sign, FVector& Out, int32 Tries) const
{
	const UWorld* World = GetWorld();
	const FCollisionQueryParams Not(SCENE_QUERY_STAT(BakuMetroSigns), false, He.Get());
	const FVector Foot = Sign - FVector(0.0, 0.0, High_());
	for (const double Far : { 1800.0, 1300.0, 900.0 })
	{
		for (int32 k = 0; k < 24; k++)
		{
			const FVector At = Foot + FRotator(0.0, 15.0 * k, 0.0).Vector() * Far;
			FHitResult Floor, Wall;
			if (!World->LineTraceSingleByChannel(Floor, At + FVector(0.0, 0.0, 250.0), At - FVector(0.0, 0.0, 250.0), ECC_Pawn, Not) || Floor.ImpactNormal.Z < 0.85) { continue; }
			const FVector Chest = Floor.ImpactPoint + FVector(0.0, 0.0, 130.0);
			if (World->LineTraceSingleByChannel(Wall, Chest, Foot + FVector(0.0, 0.0, 130.0), ECC_Pawn, Not) && FVector::Dist2D(Wall.ImpactPoint, Foot) > 60.0) { continue; }
			// Nor the low wall round the stairs.
			if (World->SweepSingleByChannel(Wall, Floor.ImpactPoint + FVector(0.0, 0.0, 85.0), Foot + FVector(0.0, 0.0, 85.0), FQuat::Identity, ECC_Pawn, FCollisionShape::MakeSphere(35.0f), Not) && FVector::Dist2D(Wall.ImpactPoint, Foot) > 60.0) { continue; }
			if (World->OverlapBlockingTestByChannel(Chest, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeSphere(45.0f), Not)) { continue; }
			// No stairwell between him and the post: that he would have to walk round.
			bool bEven = true;
			for (int32 i = 1; i < 12 && bEven; i++)
			{
				const FVector On = FMath::Lerp(Floor.ImpactPoint, Foot, i / 12.0);
				FHitResult Under;
				bEven = World->LineTraceSingleByChannel(Under, On + FVector(0.0, 0.0, 150.0), On - FVector(0.0, 0.0, 100.0), ECC_Pawn, Not);
			}
			if (bEven && Tries-- <= 0) { Out = Floor.ImpactPoint; return true; }
		}
	}
	return false;
}

bool UBakuMetroSigns::AtGate(int32 Station, const FVector& At) const
{
	const FBakuMetroData& All = *UBakuMetro::Of(this)->Data();
	const auto& S = All.Stations[Station];
	if (S.bOpen) { const FVector Here = S.Frame.InverseTransformPosition(At); return FMath::Abs(Here.Z) < 30.0 && Here.X > 0.0 && Here.X < S.Length; }
	const UBakuMetroRide* Ride = GetWorld()->GetSubsystem<UBakuMetroRide>();
	for (int32 i = 0; i < All.Gates.Num(); i++)
	{
		const auto& G = All.Gates[i];
		if (G.Station == Station && FMath::Abs(G.At.Z - At.Z) < 250.0 && FVector::Dist2D(G.At, At) < 240.0 && Ride->Opens(i)) { return true; }
	}
	return false;
}

bool UBakuMetroSigns::Leads(int32 Station, const FVector& From, FString& Stop) const
{
	const UWorld* World = GetWorld();
	const UCapsuleComponent* Capsule = He->GetCapsuleComponent();
	const double High = Capsule->GetScaledCapsuleHalfHeight();
	const FCollisionShape Shape = FCollisionShape::MakeCapsule(Capsule->GetScaledCapsuleRadius() - 1.0f, High - 1.0);
	const FCollisionQueryParams Not(SCENE_QUERY_STAT(BakuMetroSigns), false, He.Get());
	const FCollisionResponseParams As(Capsule->GetCollisionResponseToChannels());
	const auto Key = [](const FVector& In) { return FIntVector(FMath::RoundToInt32(In.X / Pace_), FMath::RoundToInt32(In.Y / Pace_), FMath::RoundToInt32(In.Z / 100.0)); };
	const FVector Raised(0.0, 0.0, High + Lift_);
	TArray<FVector> Open = { From };
	TSet<FIntVector> Seen = { Key(From) };
	double Low = From.Z, Least = 1.0e12;
	FVector Near = From, Deep = From;
	TArray<TPair<FVector, FString>> Walls;
	const FBakuMetroData& All = *UBakuMetro::Of(this)->Data();
	TArray<FVector> Doors;
	const UBakuMetroRide* Ride = World->GetSubsystem<UBakuMetroRide>();
	for (int32 i = 0; i < All.Gates.Num(); i++) { if (All.Gates[i].Station == Station && !All.Gates[i].bSpare && Ride->Opens(i)) { Doors.Add(All.Gates[i].At); } }
	for (int32 i = 0; i < Open.Num() && Seen.Num() < 250000; i++)
	{
		const FVector Here = Open[i];
		if (Here.Z < Low) { Low = Here.Z; Deep = Here; }
		// Height counts for more: he who stands in the street over a gate is not near it.
		for (const FVector& Door : Doors) { if (const double Far = FVector::Dist2D(Door, Here) + 10.0 * FMath::Abs(Door.Z - Here.Z); Far < Least) { Least = Far; Near = Here; } }
		if (i % 5 == 0 && AtGate(Station, Here)) { return true; }
		for (const FVector& Aside : { FVector(Pace_, 0.0, 0.0), FVector(-Pace_, 0.0, 0.0), FVector(0.0, Pace_, 0.0), FVector(0.0, -Pace_, 0.0) })
		{
			const FVector There = Here + Aside;
			// Under the sky only round the post, for the way in is beside it. Further off only below a ceiling: past the next stair lies the whole city.
			if (FVector::Dist2D(There, From) > 30000.0) { continue; }
			if (FVector::Dist2D(There, From) > 2500.0)
			{
				// Asked from above: the ceilings of the passages are only seen, but the street over them is hard.
				FHitResult Roof;
				if (!World->LineTraceSingleByChannel(Roof, There + FVector(0.0, 0.0, 3000.0), There + FVector(0.0, 0.0, 220.0), ECC_Pawn, Not)) { continue; }
			}
			bool bKnown = false;
			for (const double Z : { -Lift_, 0.0, Lift_ }) { bKnown |= Seen.Contains(Key(There + FVector(0.0, 0.0, Z))); }
			if (bKnown) { continue; }
			FHitResult Hit;
			if (World->SweepSingleByChannel(Hit, Here + Raised, There + Raised, FQuat::Identity, ECC_Pawn, Shape, Not, As)) { Walls.Add({ Here, NameOfPart(Hit.GetComponent()) }); continue; }
			if (!World->SweepSingleByChannel(Hit, There + Raised, There + Raised - FVector(0.0, 0.0, 2.0 * Lift_ + 3.0), FQuat::Identity, ECC_Pawn, Shape, Not, As) || Hit.bStartPenetrating || Hit.ImpactNormal.Z < 0.6)
			{
				Walls.Add({ Here, Hit.bStartPenetrating ? TEXT("inside of ") + NameOfPart(Hit.GetComponent()) : Hit.bBlockingHit ? TEXT("too steep on ") + NameOfPart(Hit.GetComponent()) : FString(TEXT("no floor")) });
				continue;
			}
			const FVector Floor = Hit.Location - FVector(0.0, 0.0, High - 1.0);
			Seen.Add(Key(Floor));
			Open.Add(Floor);
		}
	}
	TMap<FString, int32> Last, Below, First;
	for (const auto& Wall : Walls) { if (FVector::Dist(Wall.Key, All.WaysIn[Way].At) < 300.0) { First.FindOrAdd(Wall.Value)++; } }
	if (FParse::Param(FCommandLine::Get(), TEXT("BakuMetroDump"))) { for (const FVector& At : Open) { if (FVector::Dist2D(At, All.WaysIn[Way].At) < 450.0) { UE_LOG(LogTemp, Display, TEXT("PLACE %d %.2f %.2f %.2f"), Way, At.X / 100.0, -At.Y / 100.0, At.Z / 100.0); } } for (const auto& Wall : Walls) { if (FVector::Dist2D(Wall.Key, All.WaysIn[Way].At) < 450.0) { UE_LOG(LogTemp, Display, TEXT("STOPS %d %.2f %.2f %.2f %s"), Way, Wall.Key.X / 100.0, -Wall.Key.Y / 100.0, Wall.Key.Z / 100.0, *Wall.Value); } } }
	for (const auto& Wall : Walls) { if (FVector::Dist(Wall.Key, Deep) < 250.0) { Below.FindOrAdd(Wall.Value)++; } }
	for (const auto& Wall : Walls) { if (FVector::Dist(Wall.Key, Near) < 250.0) { Last.FindOrAdd(Wall.Value)++; } }
	Stop = FString::Printf(TEXT("%d places, down to %.1f m below the post, %d gates open there, the nearest place to one %.1f m from it (a metre of height for ten), %s; there stop him: %s; at the way in: %s; at his lowest place %s: %s"), Seen.Num(), (From.Z - Low) / 100.0, Doors.Num(), Least / 100.0, *(Near / 100.0).ToCompactString(), *Most(Last), *Most(First), *(Deep / 100.0).ToCompactString(), *Most(Below));
	return false;
}

void UBakuMetroSigns::Finish()
{
	bDone = true;
	int32 Ways = 0, Views = 0, Free = 0;
	const UBakuMetro* Metro = UBakuMetro::Of(this);
	for (const auto& One : Counts)
	{
		const FCount& C = One.Value;
		Ways += C.Ways; Views += C.Views; Free += C.Clear;
		const FString Hides = Most(C.Hides), Stops = Most(C.Stops);
		for (const FString& Line : C.Dim) { Notes.Add(FString::Printf(TEXT("       %s: %s"), *Metro->Data()->Stations[One.Key].Name, *Line)); }
		Check(C.Signs == C.Ways && C.Dim.IsEmpty() && C.Arrived == C.Ways && C.Led == C.Ways, FString::Printf(TEXT("%s: %d ways in, %d with an M; seen from %d of %d places in the street 75 to 105 m away%s; straight to the M come %d, from there to an open gate %d%s"),
			*Metro->Data()->Stations[One.Key].Name, C.Ways, C.Signs, C.Clear, C.Views, Hides.IsEmpty() ? TEXT("") : *(TEXT(", hidden by ") + Hides), C.Arrived, C.Led, Stops.IsEmpty() ? TEXT("") : *(TEXT("; stopped by ") + Stops)));
	}
	Check(Ways > 0 && Views > 0, FString::Printf(TEXT("%d stations, %d ways in, the M is seen from %d of %d places that see the way in"), Counts.Num(), Ways, Free, Views));
	Notes.Add(Bad ? FString::Printf(TEXT("METRO SIGNS FAILED: %d wrong"), Bad) : FString(TEXT("METRO SIGNS OK")));
	FString File;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuReport="), File)) { FFileHelper::SaveStringArrayToFile(Notes, *File, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM); }
	FPlatformMisc::RequestExit(false);
}

void UBakuMetroSigns::Tick(float Delta)
{
	Super::Tick(Delta);
	if (bDone) { return; }
	const UBakuMetro* Metro = UBakuMetro::Of(this);
	Clock += Delta;
	Whole += Delta;
	APlayerController* Hand = GetWorld()->GetFirstPlayerController();
	if (Whole < 8.0f || !Hand) { return; }
	if (!Metro || !Metro->Data() || Metro->Data()->WaysIn.IsEmpty()) { Check(false, TEXT("no metro here, or no ways in on its list")); Finish(); return; }
	if (Step != Begins && !He.IsValid()) { Check(false, TEXT("he is gone")); Finish(); return; }
	const FBakuMetroData& All = *Metro->Data();
	FString From;
	FParse::Value(FCommandLine::Get(), TEXT("BakuMetroFrom="), From, false);
	switch (Step)
	{
	case Begins:
	{
		ABakuDrivePawn* Mine = Cast<ABakuDrivePawn>(Hand->GetPawn());
		if (!Mine) { Check(false, TEXT("needs the city")); Finish(); return; }
		He = Mine->PutOut(Hand, All.WaysIn[0].At + FVector(0.0, 0.0, 110.0), 0.0, 0.0);
		Step = Goes;
		return;
	}
	case Goes:
	{
		do { Way++; } while (All.WaysIn.IsValidIndex(Way) && !(From.IsEmpty() || (TEXT(",") + From + TEXT(",")).Contains(TEXT(",") + All.Stations[All.WaysIn[Way].Station].Name + TEXT(","))));
		if (!All.WaysIn.IsValidIndex(Way)) { Finish(); return; }
		He->GetCharacterMovement()->StopMovementImmediately();
		He->SetActorLocation(All.WaysIn[Way].At + FVector(0.0, 0.0, 400.0), false, nullptr, ETeleportType::TeleportPhysics);
		He->GetCharacterMovement()->GravityScale = 0.0f;
		Step = Looks;
		Clock = 0.0f;
		return;
	}
	case Looks:
	{
		if (Clock < 1.0f) { return; }
		const auto& In = All.WaysIn[Way];
		FCount& Of = Counts.FindOrAdd(In.Station);
		Of.Ways++;
		Step = Goes;
		FVector Sign, Start;
		// -BakuMetroTry=<file>: for the search of a better place. A line is a way in (its number in metro.json) and a spot on the pavement (x y z); each gets what the test would say of an M there.
		FString File;
		if (FParse::Value(FCommandLine::Get(), TEXT("BakuMetroTry="), File))
		{
			TArray<FString> Lines, Words;
			FFileHelper::LoadFileToStringArray(Lines, *File);
			for (const FString& Line : Lines)
			{
				if (Line.ParseIntoArrayWS(Words) != 4 || FCString::Atoi(*Words[0]) != Way) { continue; }
				FVector Foot = FVector(FCString::Atod(*Words[1]), -FCString::Atod(*Words[2]), FCString::Atod(*Words[3])) * 100.0;
				FHitResult Floor;
				if (GetWorld()->LineTraceSingleByObjectType(Floor, Foot + FVector(0.0, 0.0, 200.0), Foot - FVector(0.0, 0.0, 200.0), FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(SCENE_QUERY_STAT(BakuMetroSigns), true, He.Get()))) { Foot.Z = Floor.ImpactPoint.Z; }
				FCount One;
				Look(In.At, Foot + FVector(0.0, 0.0, High_()), One);
				int32 Built = 0;
				for (const auto& Hide : One.Hides) { Built += IsTree(Hide.Key) ? 0 : Hide.Value; }
				Notes.Add(FString::Printf(TEXT("TRY %d %s %s: %d of %d, a building %d, one walks to it %d, %s"), Way, *Words[1], *Words[2], One.Clear, One.Views, Built, Begin(Foot + FVector(0.0, 0.0, High_()), Start, 0), *Most(One.Hides)));
			}
		}
		if (!FindSign(In.At, Sign)) { Notes.Add(FString::Printf(TEXT("       %s: no M at %s"), *All.Stations[In.Station].Name, *(In.At / 100.0).ToCompactString())); return; }
		Of.Signs++;
		Look(In.At, Sign, Of);
		Try = 0;
		if (!Begin(Sign, Start, Try)) { Of.Stops.FindOrAdd(TEXT("no free place before it"))++; return; }
		Post = Sign - FVector(0.0, 0.0, High_());
		He->GetCharacterMovement()->GravityScale = 1.0f;
		He->SetActorLocation(Start + FVector(0.0, 0.0, He->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 5.0), false, nullptr, ETeleportType::TeleportPhysics);
		Step = Walks;
		Clock = 0.0f;
		return;
	}
	case Walks:
	{
		FCount& Of = Counts.FindOrAdd(All.WaysIn[Way].Station);
		if (FVector::Dist2D(Feet(), Post) < 130.0)
		{
			Of.Arrived++;
			FString Stop;
			if (Leads(All.WaysIn[Way].Station, Feet(), Stop)) { Of.Led++; }
			else { Notes.Add(FString::Printf(TEXT("       %s: from the M at %s no gate: %s"), *All.Stations[All.WaysIn[Way].Station].Name, *(Post / 100.0).ToCompactString(), *Stop)); }
			Step = Goes;
			return;
		}
		// A bin or a lamp in his way: whoever plays walks round it. He tries again from another side.
		if (Clock > 14.0f && Try < 24)
		{
			FVector Start;
			Try += 5;
			if (!Begin(Post + FVector(0.0, 0.0, High_()), Start, Try)) { Try = 24; return; }
			He->GetCharacterMovement()->StopMovementImmediately();
			He->SetActorLocation(Start + FVector(0.0, 0.0, He->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 5.0), false, nullptr, ETeleportType::TeleportPhysics);
			Clock = 0.0f;
			return;
		}
		if (Clock > 14.0f)
		{
			Notes.Add(FString::Printf(TEXT("       %s: he comes no nearer than %.1f m to the M at %s, stands at %s"), *All.Stations[All.WaysIn[Way].Station].Name, FVector::Dist2D(Feet(), Post) / 100.0, *(Post / 100.0).ToCompactString(), *(Feet() / 100.0).ToCompactString()));
			Of.Stops.FindOrAdd(TEXT("something before the M"))++;
			Step = Goes;
			return;
		}
		He->AddMovementInput((Post - Feet()).GetSafeNormal2D(), 1.0f);
		return;
	}
	default: return;
	}
}
