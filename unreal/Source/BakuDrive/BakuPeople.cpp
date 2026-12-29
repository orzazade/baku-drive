#include "BakuPeople.h"
#include "BakuDrive.h"
#include "BakuBody.h"
#include "BakuBreak.h"
#include "BakuDrivePawn.h"
#include "BakuTraffic.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Dom/JsonObject.h"
#include "BakuNight.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Parse.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace
{
	// Tests that read this: tools/people-test.zsh.
	constexpr int32 Most = 200, Each = 20, Held = 64;	// people at a time, copies of one figure, and of what they hold
	constexpr double Square = 5000.0;			// cm
	constexpr float Apart = 40.0f, Spaced = 3.0f;	// m of a quiet street's pavement to each of its people, and m between two spots of a walk
	constexpr double Gone = 15500.0, Behind = 7000.0, Small = 9500.0;	// cm from the player: nobody is further off; those behind him go sooner; from here on one may appear
	const FTransform Nowhere(FQuat::Identity, FVector(0.0, 0.0, -100000.0), FVector::ZeroVector);
	enum EHeld { Phone, Cup, Bag };
	const TCHAR* const HeldNames[] = { TEXT("Phone"), TEXT("Cup"), TEXT("Bag") };
	/** What is in the hand in this movement, or nothing. */
	int32 HeldIn(int32 Clip, bool bBag) { return bBag ? Bag : Clip == UBakuPeople::Waits || Clip == UBakuPeople::Calls ? Phone : Clip == UBakuPeople::Sips ? Cup : INDEX_NONE; }
}

void UBakuPeople::FGait::Tick(const FFigure& Who, float Speed, float Delta)
{
	const auto Pace = [&](int32 Clip) { const FClip& C = Who.Clips[Clip]; return C.Speed > 1.0f ? FMath::Clamp(Speed / C.Speed, 0.0f, 2.2f) : 1.0f; };
	At += Delta * Pace(Now); WasAt += Delta * Pace(Was);
	Mix = FMath::Min(Mix + Delta * 4.0f, 1.0f);
}

void UBakuPeople::FGait::Write(const FFigure& Who, float Pick, float (&Out)[4]) const
{
	const auto Row = [&](int32 Clip, float Time) { const FClip& C = Who.Clips[Clip]; return C.First + FMath::Fmod(Time * C.Fps, FMath::Max(C.Frames, 1.0f)); };
	Out[0] = Row(Now, At); Out[1] = Row(Was, WasAt); Out[2] = FMath::SmoothStep(0.0f, 1.0f, Mix); Out[3] = Pick;
}

UBakuPeople::UBakuPeople()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
}

const UBakuPeople::FFigure* UBakuPeople::Player() const { return Figures.FindByPredicate([](const FFigure& Who) { return Who.bPlayer; }); }

UInstancedStaticMeshComponent* UBakuPeople::Draw(AActor* Of, const FFigure& Who, int32 Count)
{
	UInstancedStaticMeshComponent* Copies = NewObject<UInstancedStaticMeshComponent>(Of);
	Copies->SetStaticMesh(Who.Shape);
	Copies->SetMobility(EComponentMobility::Movable);
	Copies->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Copies->SetCanEverAffectNavigation(false);
	Copies->SetNumCustomDataFloats(4);
	Copies->SetBoundsScale(1.4f);	// a step reaches out of the shape as it was built
	for (int32 i = 0; i < Count; i++) { Copies->AddInstance(Count == 1 ? FTransform::Identity : Nowhere, false); }
	return Copies;
}

bool UBakuPeople::Read()
{
	FString Text;
	TSharedPtr<FJsonObject> All;
	if (!FFileHelper::LoadFileToString(Text, *BakuFile(TEXT("people.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), All)) { return false; }
	for (const TSharedPtr<FJsonValue>& Value : All->GetArrayField(TEXT("people")))
	{
		const TSharedPtr<FJsonObject>& One = Value->AsObject();
		const FString Path = FString::Printf(TEXT("/Game/People/%s"), *One->GetStringField(TEXT("name")));
		UStaticMesh* Shape = FPackageName::DoesPackageExist(Path) ? LoadObject<UStaticMesh>(nullptr, *(Path + TEXT(".") + One->GetStringField(TEXT("name")))) : nullptr;
		if (!Shape) { continue; }
		FFigure& Who = Figures.AddDefaulted_GetRef();
		Who.Shape = Shape; Kept.Add(Shape);
		Who.bPlayer = One->GetBoolField(TEXT("player"));
		const TArray<TSharedPtr<FJsonValue>>& Clips = One->GetArrayField(TEXT("clips"));
		for (int32 c = 0; c < ClipCount; c++)
		{
			// Figures made before a movement was known just stand.
			const TArray<TSharedPtr<FJsonValue>>& N = Clips[c < Clips.Num() ? c : 0]->AsArray();
			Who.Clips[c] = { float(N[0]->AsNumber()), float(N[1]->AsNumber()), float(N[2]->AsNumber()), float(N[3]->AsNumber()) };
		}
		if (const TSharedPtr<FJsonObject>* Hands = nullptr; One->TryGetObjectField(TEXT("hands"), Hands))
		{
			for (const auto& [Clip, Name] : { TPair<int32, const TCHAR*>(Stands, TEXT("stands")), { WalksOn, TEXT("walks") }, { Waits, TEXT("waits") }, { Calls, TEXT("calls") }, { Sips, TEXT("sips") } })
			{
				const TArray<TSharedPtr<FJsonValue>>* Rows = nullptr;
				if (!(*Hands)->TryGetArrayField(Name, Rows)) { continue; }
				for (const TSharedPtr<FJsonValue>& Row : *Rows)
				{
					const TArray<TSharedPtr<FJsonValue>>& N = Row->AsArray();
					for (int32 k = 0; k + 2 < N.Num(); k += 3) { Who.Hand[Clip].Add(FVector3f(N[k]->AsNumber(), -N[k + 1]->AsNumber(), N[k + 2]->AsNumber()) * (k ? 1.0f : 100.0f)); }
				}
				if (Who.Hand[Clip].Num() != 3 * int32(Who.Clips[Clip].Frames)) { Who.Hand[Clip].Reset(); }
			}
		}
	}
	if (Figures.IsEmpty()) { return false; }

	TArray<uint8> Bytes;
	if (!FFileHelper::LoadFileToArray(Bytes, *BakuFile(TEXT("walks.bin"))) || Bytes.Num() < 8) { return false; }
	const int32* Head = reinterpret_cast<const int32*>(Bytes.GetData());
	const int32 Num = Head[0], All_ = Head[1];
	static_assert(sizeof(FWalk) == 20 && sizeof(FVector3f) == 12);
	if (Num <= 0 || Bytes.Num() != 8 + Num * int32(sizeof(FWalk)) + All_ * int32(sizeof(FVector3f))) { return false; }
	Walks.SetNumUninitialized(Num); Spots.SetNumUninitialized(All_);
	FMemory::Memcpy(Walks.GetData(), Head + 2, Num * sizeof(FWalk));
	FMemory::Memcpy(Spots.GetData(), Bytes.GetData() + 8 + Num * sizeof(FWalk), All_ * sizeof(FVector3f));
	for (FVector3f& P : Spots) { P = FVector3f(P.X * 100.0f, -P.Y * 100.0f, P.Z * 100.0f); }
	for (int32 w = 0; w < Num; w++) { for (int32 i = 0; i + 1 < Walks[w].Num; i++) { const FVector3f& P = Spots[Walks[w].First + i]; Squares.FindOrAdd({ FMath::FloorToInt32(P.X / Square), FMath::FloorToInt32(P.Y / Square) }).Add({ w, i }); } }

	// Where the walks pass the ends of the crossings.
	Ends.Init({ INDEX_NONE, 0.0f }, 2 * Num);
	for (int32 w = 0; w < Num; w++)
	{
		if (Walks[w].Busy >= 0.0f) { continue; }
		for (int32 e = 0; e < 2; e++)
		{
			const FVector3f& P = Spots[Walks[w].First + (e ? Walks[w].Num - 1 : 0)];
			double Least_ = 450.0; int32 Spot = INDEX_NONE;
			for (int32 x = -1; x <= 1; x++) { for (int32 y = -1; y <= 1; y++)
			{
				const TArray<TPair<int32, int32>>* In = Squares.Find({ FMath::FloorToInt32(P.X / Square) + x, FMath::FloorToInt32(P.Y / Square) + y });
				if (!In) { continue; }
				for (const TPair<int32, int32>& One : *In)
				{
					const FVector3f& Q = Spots[Walks[One.Key].First + One.Value];
					if (const double Far = FVector2f(Q.X - P.X, Q.Y - P.Y).Size(); Walks[One.Key].Busy > 0.0f && Far < Least_ && FMath::Abs(Q.Z - P.Z) < 40.0f) { Least_ = Far; Ends[2 * w + e].Key = One.Key; Spot = One.Value; }
				}
			} }
			if (Spot != INDEX_NONE) { Ends[2 * w + e].Value = LongOf(Ends[2 * w + e].Key, Spot); }
		}
		if (Ends[2 * w].Key == INDEX_NONE || Ends[2 * w + 1].Key == INDEX_NONE) { continue; }
		for (int32 e = 0; e < 2; e++) { const TPair<int32, float>& At = Ends[2 * w + e]; Doors.Add(At.Key, { At.Key, At.Value, w, e }); }
	}
	return true;
}

float UBakuPeople::LongOf(int32 Walk, int32 To) const
{
	const FWalk& W = Walks[Walk];
	float Long = 0.0f;
	for (int32 i = 0; i + 1 < W.Num && i < To; i++) { Long += FVector2f(Spots[W.First + i + 1].X - Spots[W.First + i].X, Spots[W.First + i + 1].Y - Spots[W.First + i].Y).Size(); }
	return Long;
}

void UBakuPeople::BeginPlay()
{
	Super::BeginPlay();
	const bool bRead = Read();
	// Robots and cameras find empty pavements, unless they ask for people with -BakuPeople. -BakuEmpty takes them away for everybody.
	bOn = bRead && !FParse::Param(FCommandLine::Get(), TEXT("BakuEmpty")) && (!FApp::IsUnattended() || FParse::Param(FCommandLine::Get(), TEXT("BakuPeople")));
	UE_LOG(LogBakuDrive, Log, TEXT("People: %d figures, %d walks, %d crossings to go over, %s"), Figures.Num(), Walks.Num(), Doors.Num() / 2, bOn ? TEXT("on the pavements") : TEXT("nobody there"));
	if (!bOn) { SetComponentTickEnabled(false); return; }
	Dice.Initialize(FApp::IsUnattended() ? 7 : FMath::Rand());
	Street = GetWorld()->SpawnActor<AActor>();
	USceneComponent* Root = NewObject<USceneComponent>(Street);
	Street->SetRootComponent(Root); Root->RegisterComponent();
	for (const FFigure& Who : Figures)
	{
		UInstancedStaticMeshComponent* Copies = Draw(Street, Who, Each);
		Copies->SetupAttachment(Root);
		Copies->RegisterComponent();
		Drawn.Add(Copies);
		TArray<int32>& Free = Spare.AddDefaulted_GetRef();
		for (int32 i = 0; i < Each; i++) { Free.Add(i); }
	}
	for (const TCHAR* Name : HeldNames)
	{
		const FString Path = FString::Printf(TEXT("/Game/People/%s"), Name);
		UInstancedStaticMeshComponent* Copies = nullptr;
		if (UStaticMesh* Shape = FPackageName::DoesPackageExist(Path) ? LoadObject<UStaticMesh>(nullptr, *(Path + TEXT(".") + Name)) : nullptr)
		{
			Copies = NewObject<UInstancedStaticMeshComponent>(Street);
			Copies->SetStaticMesh(Shape);
			Copies->SetMobility(EComponentMobility::Movable);
			Copies->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Copies->SetCanEverAffectNavigation(false);
			Copies->SetNumCustomDataFloats(1);
			// Nobody sees a telephone from across a square.
			Copies->SetCullDistances(5000, 6000);
			for (int32 i = 0; i < Held; i++) { Copies->AddInstance(Nowhere, false); }
			Copies->SetupAttachment(Root);
			Copies->RegisterComponent();
		}
		Things.Add(Copies);
	}
	Fill();
}

FVector UBakuPeople::On(const FWalk& Walk, float S, FVector2D& Way) const
{
	const FVector3f* P = &Spots[Walk.First];
	for (int32 i = 0; i + 1 < Walk.Num; i++)
	{
		const float Long = FVector2f(P[i + 1].X - P[i].X, P[i + 1].Y - P[i].Y).Size();
		if (S <= Long || i + 2 == Walk.Num)
		{
			Way = FVector2D(P[i + 1].X - P[i].X, P[i + 1].Y - P[i].Y).GetSafeNormal();
			return FVector(FMath::Lerp(P[i], P[i + 1], FMath::Clamp(S / FMath::Max(Long, 1.0f), 0.0f, 1.0f)));
		}
		S -= Long;
	}
	return FVector(P[0]);
}

bool UBakuPeople::Busy(int32 Which, FVector& At, FVector& Way) const
{
	TArray<int32> Best;
	for (int32 i = 0; i < Walks.Num(); i++) { if (Walks[i].Busy > 2.5f && Walks[i].Num > 2) { Best.Add(i); } }
	if (!Best.Num()) { return false; }
	FVector2D Along;
	At = On(Walks[Best[(int64(Which) * 7919) % Best.Num()]], 600.0f, Along);
	Way = FVector(Along, 0.0);
	return true;
}

bool UBakuPeople::Near(const FVector& From, double Closest, double Furthest, FVector& At) const
{
	double Best = Furthest;
	for (const FPerson& One : People) { if (const double Far = FVector::Dist2D(One.At, From); Far > Closest && Far < Best) { Best = Far; At = One.At; } }
	return Best < Furthest;
}

int32 UBakuPeople::Belong(const FVector& Here) const
{
	float Sum = 0.0f;
	const int32 X = FMath::FloorToInt32(Here.X / Square), Y = FMath::FloorToInt32(Here.Y / Square), Round = FMath::CeilToInt32(Gone / Square);
	for (int32 i = -Round; i <= Round; i++)
	{
		for (int32 j = -Round; j <= Round; j++)
		{
			const TArray<TPair<int32, int32>>* In = Squares.Find({ X + i, Y + j });
			if (!In) { continue; }
			for (const TPair<int32, int32>& One : *In)
			{
				const FWalk& Walk = Walks[One.Key];
				if (Walk.Busy > 0.0f && FVector::DistSquared2D(FVector(Spots[Walk.First + One.Value]), Here) < Gone * Gone) { Sum += Walk.Busy; }
			}
		}
	}
	// -BakuAlone: nobody walks about, only those a film puts there.
	static const bool bAlone = FParse::Param(FCommandLine::Get(), TEXT("BakuAlone"));
	return bAlone ? 0 : FMath::Min(Most, FMath::RoundToInt32(Sum * Spaced / Apart));
}

bool UBakuPeople::Add(bool bFirst)
{
	const AActor* Me = CastChecked<ABakuDrivePawn>(GetOwner())->Here();
	const FVector Here = Me->GetActorLocation(), Middle = Here + Me->GetVelocity().GetClampedToMaxSize2D(2500.0) * 2.5;
	const TArray<TPair<int32, int32>>* In = Squares.Find({ FMath::FloorToInt32(Middle.X / Square) + Dice.RandRange(-3, 3), FMath::FloorToInt32(Middle.Y / Square) + Dice.RandRange(-3, 3) });
	if (!In) { return false; }
	const TPair<int32, int32> Spot = (*In)[Dice.RandRange(0, In->Num() - 1)];
	const FWalk& Walk = Walks[Spot.Key];
	// A full square of a busy street gets more than a lane behind the houses.
	if (Dice.FRand() * 5.0f > Walk.Busy) { return false; }
	const FVector At(Spots[Walk.First + Spot.Value]);
	const double Far = FVector::Dist2D(At, Here);
	if (Far > Gone - 1500.0 || Far < (bFirst ? 700.0 : 2500.0) || FMath::Abs(At.Z - Here.Z) > 3000.0) { return false; }
	for (const FPerson& Other : People) { if (FVector::DistSquared2D(Other.At, At) < 250.0 * 250.0) { return false; } }
	if (const APlayerController* Hand = GetWorld()->GetFirstPlayerController(); !bFirst && Far < Small && Hand && Hand->PlayerCameraManager)
	{
		// Nobody comes out of nothing before one's eyes.
		const FVector Eye = Hand->PlayerCameraManager->GetCameraLocation(), To = At + FVector(0, 0, 110) - Eye;
		FCollisionQueryParams Rule(NAME_None, false, GetOwner());
		Rule.AddIgnoredActor(Me);
		if ((To.GetSafeNormal() | Hand->PlayerCameraManager->GetCameraRotation().Vector()) > 0.35 && !GetWorld()->LineTraceTestByChannel(Eye, Eye + To, ECC_Visibility, Rule)) { return false; }
	}
	const float S = LongOf(Spot.Key, Spot.Value), Long = LongOf(Spot.Key);
	FVector2D Along;
	const FVector Middle_ = On(Walk, S, Along);
	// Where many walk, some stand together. Round a middle beside the line, so that the others get past.
	if (Dice.FRand() < 0.10f + 0.025f * Walk.Busy && Talk(Spot.Key, S, Long, Middle_, Along)) { return true; }
	int32 Figure, Slot;
	if (!Pick(Figure, Slot)) { return false; }

	FPerson& One = People.AddDefaulted_GetRef();
	One.Figure = Figure; One.Slot = Slot;
	One.Walk = Spot.Key; One.S = S; One.Long = Long;
	One.Way = Dice.FRand() < 0.5f ? 1 : -1;
	One.Speed = Dice.FRandRange(0.86f, 1.16f) * Figures[Figure].Clips[WalksOn].Speed;
	One.Next = Dice.FRandRange(4.0f, 90.0f);
	One.Rests = Dice.FRand() < 0.2f ? Dice.FRandRange(3.0f, 25.0f) : 0.0f;
	One.Pick = Dice.FRand();
	One.bBag = Dice.FRand() < 0.18f;
	One.Aside = FVector2D(Dice.FRandRange(-25.0f, 25.0f), Dice.FRandRange(-25.0f, 25.0f));
	FVector2D Way;
	One.At = On(Walk, One.S, Way) + FVector(One.Aside, 0.0);
	One.Yaw = FMath::RadiansToDegrees(FMath::Atan2(Way.Y * One.Way, Way.X * One.Way));
	One.Gait.Now = One.Gait.Was = One.Rests > 0.0f ? Stands : WalksOn;
	One.Gait.At = Dice.FRandRange(0.0f, 3.0f);
	// One in four walks with somebody: side by side, at the same pace, and they don't stop alone.
	int32 Mate, His;
	if (One.Rests <= 0.0f && Dice.FRand() < 0.25f && Pick(Mate, His, Figure))
	{
		One.bPair = true;
		const FVector2D Beside(-Way.Y * 33.0, Way.X * 33.0);
		One.Next = 400.0f;
		FPerson Two = One;
		One.At += FVector(Beside - One.Aside, 0.0); One.Aside = Beside;
		Two.At += FVector(-Beside - Two.Aside, 0.0); Two.Aside = -Beside;
		Two.Figure = Mate; Two.Slot = His; Two.bBag = false; Two.Pick = Dice.FRand(); Two.Gait.At += Dice.FRandRange(0.2f, 0.9f);
		People.Add(Two);
	}
	return true;
}

bool UBakuPeople::Pick(int32& Figure, int32& Slot, int32 But)
{
	// The street leaves one copy of everybody: the story may want to place Rena while all others are out.
	for (int32 Try = 0; Try < 5; Try++)
	{
		Figure = Dice.RandRange(0, Figures.Num() - 1);
		if (Figure != But && !Figures[Figure].bPlayer && Spare[Figure].Num() > 1) { Slot = Spare[Figure].Pop(); return true; }
	}
	return false;
}

bool UBakuPeople::Talk(int32 Walk, float S, float Long, const FVector& At, const FVector2D& Way)
{
	const UBakuBreak* Breaks = CastChecked<ABakuDrivePawn>(GetOwner())->GetBreaks();
	FCollisionQueryParams Rule(NAME_None, false, GetOwner());
	const FVector Side(-Way.Y, Way.X, 0.0);
	const double First = Dice.FRand() < 0.5f ? 1.0 : -1.0;
	for (const double Sign : { First, -First })
	{
		const FVector Mid = At + Side * (Sign * Dice.FRandRange(125.0f, 185.0f)), Eye = Mid + FVector(0, 0, 95);
		FHitResult Hit;
		if (GetWorld()->SweepSingleByChannel(Hit, At + FVector(0, 0, 95), Eye, FQuat::Identity, ECC_WorldStatic, FCollisionShape::MakeSphere(70.0f), Rule) || !Breaks->Clear(Eye, Eye, 75.0)) { continue; }
		// All on the same ground: not half of them over the kerb.
		bool bFlat = true;
		for (const FVector& Off : { FVector::ZeroVector, Side * (Sign * 75.0), Side.Cross(FVector::UpVector) * 75.0, Side.Cross(FVector::UpVector) * -75.0 })
		{
			bFlat = bFlat && GetWorld()->LineTraceSingleByChannel(Hit, Mid + Off + FVector(0, 0, 80), Mid + Off - FVector(0, 0, 60), ECC_WorldStatic, Rule) && FMath::Abs(Hit.ImpactPoint.Z - At.Z) < 7.0;
		}
		for (const FPerson& Other : People) { bFlat = bFlat && FVector::DistSquared2D(Other.At, Mid) > 220.0 * 220.0; }
		if (!bFlat) { continue; }
		const int32 Num = Dice.RandRange(2, 4);
		const float Turn = Dice.FRandRange(0.0f, 360.0f), Stays = Dice.FRandRange(40.0f, 300.0f);
		int32 Came = 0;
		for (int32 i = 0; i < Num; i++)
		{
			int32 Figure, Slot;
			if (!Pick(Figure, Slot)) { break; }
			FPerson& One = People.AddDefaulted_GetRef();
			Came++;
			One.Figure = Figure; One.Slot = Slot; One.Walk = Walk; One.S = S; One.Long = Long; One.bTalks = true;
			const FVector Out = FRotator(0.0, Turn + i * 360.0f / Num + Dice.FRandRange(-14.0f, 14.0f), 0.0).Vector();
			One.At = Mid + Out * (38.0 + 7.0 * Num); One.Aside = FVector2D(One.At - At);
			One.Yaw = One.Faces = FMath::RadiansToDegrees(FMath::Atan2(-Out.Y, -Out.X)) + Dice.FRandRange(-10.0f, 10.0f);
			One.Way = Dice.FRand() < 0.5f ? 1 : -1; One.Speed = Dice.FRandRange(0.86f, 1.16f) * Figures[Figure].Clips[WalksOn].Speed;
			One.Rests = Stays + Dice.FRandRange(0.0f, 4.0f); One.Next = 400.0f; One.Pick = Dice.FRand(); One.bBag = Dice.FRand() < 0.12f;
			One.Does = Chats; One.Until = Dice.FRandRange(0.0f, 5.0f);
			One.Gait.Now = One.Gait.Was = Chats; One.Gait.At = Dice.FRandRange(0.0f, 7.0f);
		}
		return Came > 0;
	}
	return false;
}

void UBakuPeople::Fill()
{
	for (int32 i = People.Num() - 1; i >= 0; i--) { Remove(i); }
	Wanted = Belong(CastChecked<ABakuDrivePawn>(GetOwner())->Here()->GetActorLocation());
	for (int32 i = 0; i < 1500 && People.Num() < Wanted; i++) { Add(true); }
}

void UBakuPeople::Remove(int32 Which)
{
	const FPerson& One = People[Which];
	Drawn[One.Figure]->UpdateInstanceTransform(One.Slot, Nowhere, true, false, true);
	Spare[One.Figure].Add(One.Slot);
	People.RemoveAtSwap(Which);
}

void UBakuPeople::Scare(FPerson& One, const FVector& Car, const FVector& Moves, const FTransform& Box, float Delta)
{
	const FVector2D To(One.At - Car), Goes(Moves);
	const double Speed = Goes.Size(), Far = To.Size();
	// Who stands on the stairs below the street or on a bridge over it is not near.
	if (const FVector At = Box.InverseTransformPositionNoScale(One.At); FMath::Abs(At.Z) < 250.0)
	{
		const float Gap = FMath::Max(FMath::Abs(At.X) - 225.0, FMath::Abs(At.Y) - 95.0);
		if (Gap < Least) { Least = Gap; if (Gap < 0.0f) { UE_LOG(LogBakuDrive, Log, TEXT("People: the car is in somebody: %.0f ahead, %.0f aside, %.0f up, %.0f km/h, fright %.1f, x %.1f y %.1f"), At.X, At.Y, At.Z, Speed * 0.036, One.Fright, One.At.X / 100.0, -One.At.Y / 100.0); } }
	}
	if (Far > 3500.0) { return; }
	if (Speed > 250.0)
	{
		const FVector2D Way = Goes / Speed, Side(-Way.Y, Way.X);
		const double Ahead = To | Way, Aside = To | Side;
		// He sees it come when it will pass within an arm's length in about a second and a half.
		if (Ahead > -150.0 && Ahead < 250.0 + Speed * 1.5 && FMath::Abs(Aside) < 210.0)
		{
			if (One.Fright <= 0.0f) { Dodged++; }
			One.Fright = 1.6f; One.Scolds_ = 0.0f;
			// Away from the line of the car, faster the less time there is.
			const double Time = FMath::Max((Ahead - 250.0) / Speed, 0.12);
			One.Leaps = Side * ((Aside >= 0.0 ? 1.0 : -1.0) * FMath::Clamp((230.0 - FMath::Abs(Aside)) / Time, 260.0, 900.0));
		}
	}
	// Whatever happens, no car drives through anybody: he is pushed out at its side.
	const FVector In = Box.InverseTransformPositionNoScale(One.At);
	constexpr double Long = 256.0, Wide = 126.0;
	// In front of a fast car the push starts a picture earlier, or its nose is in him before he is moved.
	const double Fore = Box.InverseTransformVectorNoScale(Moves).X;
	const double Reach = In.X * Fore > 0.0 ? FMath::Abs(Fore) * Delta * 1.5 : 0.0;
	if (FMath::Abs(In.X) >= Long + Reach || FMath::Abs(In.Y) >= Wide || FMath::Abs(In.Z) >= 250.0) { return; }
	FVector Out(In.X, In.Y >= 0.0 ? Wide : -Wide, In.Z);
	if (Speed > 150.0) { One.Fright = FMath::Max(One.Fright, 1.2f); }
	else
	{
		// A car that stands across the pavement is walked round: out at the nearest side, then along it to the nearer corner as long as his own line is behind it.
		const FVector Line = Box.InverseTransformPositionNoScale(One.At - FVector(One.Aside, 0.0));
		const double Step = One.Speed * 1.25 * Delta;
		if (Wide - FMath::Abs(In.Y) > Long - FMath::Abs(In.X))
		{
			Out = FVector(In.X >= 0.0 ? Long : -Long, In.Y, In.Z);
			if (Line.X * Out.X < Long * Long) { Out.Y += In.Y >= 0.0 ? Step : -Step; }
		}
		else if (Line.Y * Out.Y < Wide * Wide) { Out.X += In.X >= 0.0 ? Step : -Step; }
	}
	const FVector Push = Box.TransformPositionNoScale(Out) - One.At;
	One.Aside += FVector2D(Push); One.At += FVector(Push.X, Push.Y, 0.0);
}

bool UBakuPeople::Stripes(int32 Which, FVector& At, FVector& Way, int32& Number) const
{
	TArray<TPair<float, int32>> Best;
	for (int32 w = 0; w < Walks.Num(); w++) { if (Walks[w].Busy < 0.0f && Ends[2 * w].Key != INDEX_NONE && Ends[2 * w + 1].Key != INDEX_NONE) { Best.Add({ -Walks[Ends[2 * w].Key].Busy - Walks[Ends[2 * w + 1].Key].Busy, w }); } }
	if (Best.IsEmpty()) { return false; }
	Best.Sort();
	Number = Best[(int64(Which) * 37) % FMath::Min(Best.Num(), 400)].Value;
	const FWalk& Walk = Walks[Number];
	const FVector A(Spots[Walk.First]), B(Spots[Walk.First + Walk.Num - 1]);
	At = (A + B) * 0.5; Way = FVector(-(B - A).Y, (B - A).X, 0.0).GetSafeNormal();
	return true;
}

bool UBakuPeople::PutOut(const FVector& At, const FVector& Away, bool bRoom)
{
	const FIntPoint Cell(FMath::FloorToInt32(At.X / Square), FMath::FloorToInt32(At.Y / Square));
	double Best = FMath::Square(3000.0);
	TPair<int32, int32> Spot(INDEX_NONE, 0);
	for (int32 x = -1; x <= 1; x++)
	{
		for (int32 y = -1; y <= 1; y++)
		{
			const TArray<TPair<int32, int32>>* In = Squares.Find(Cell + FIntPoint(x, y));
			for (int32 i = 0; In && i < In->Num(); i++)
			{
				// A crossing is no pavement.
				if (Walks[(*In)[i].Key].Busy <= 0.0f) { continue; }
				const FVector There(Spots[Walks[(*In)[i].Key].First + (*In)[i].Value]);
				if (const double Far = FVector::DistSquared2D(There, At); Far < Best && FMath::Abs(There.Z - At.Z) < 300.0) { Best = Far; Spot = (*In)[i]; }
			}
		}
	}
	int32 Figure, Slot;
	if (!bOn || Spot.Key == INDEX_NONE || !Pick(Figure, Slot)) { return false; }
	FPerson& One = People.AddDefaulted_GetRef();
	One.Figure = Figure; One.Slot = Slot; One.Walk = Spot.Key; One.S = LongOf(Spot.Key, Spot.Value); One.Long = LongOf(Spot.Key);
	One.Way = Dice.FRand() < 0.5f ? 1 : -1;
	One.Speed = 1.15f * Figures[Figure].Clips[WalksOn].Speed;
	One.Next = 60.0f; One.Pick = Dice.FRand(); One.bOut = true;
	FVector2D Way;
	One.Aside = FVector2D(At - On(Walks[One.Walk], One.S, Way));
	One.At = FVector(At.X, At.Y, On(Walks[One.Walk], One.S, Way).Z);
	One.Yaw = FMath::RadiansToDegrees(FMath::Atan2(-Away.Y, -Away.X));
	One.Fright = 0.6f; One.Leaps = FVector2D(Away) * (bRoom ? 190.0 : 30.0);
	Outs++;
	return true;
}

void UBakuPeople::Bang(const FVector& At)
{
	Noise = At; Bangs++;
	for (FPerson& One : People)
	{
		if (FVector::DistSquared(One.At, At) > 4500.0 * 4500.0) { continue; }
		InEarshot++;
		if (One.Fright > 0.0f || One.bGoes) { continue; }
		Looked++;
		One.Stares = Dice.FRandRange(4.0f, 11.0f);
		One.Rests = FMath::Max(One.Rests, One.Stares);
		// Some take out the telephone.
		One.Does = !One.bBag && Dice.FRand() < 0.35f ? Waits : Stands; One.Until = One.Stares;
	}
}

bool UBakuPeople::May(const FPerson& One) const
{
	const FWalk& Walk = Walks[One.Walk];
	const FVector A(Spots[Walk.First]), B(Spots[Walk.First + Walk.Num - 1]);
	const float Time = One.Long / (One.Speed * 1.2f);
	const ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	// The player: when he comes too fast to stop at his ease, nobody steps out.
	const FVector Moves = Car->PlayerMoves(), At = Car->PlayerStands().GetLocation();
	const double Speed = Moves.Size2D(), Stop = Speed * Speed / 900.0 + 900.0;
	const FVector Near_ = FMath::ClosestPointOnSegment(At, A, B);
	if (FMath::Abs(At.Z - Near_.Z) < 400.0)
	{
		if (FVector::Dist2D(At, Near_) < 330.0) { return false; }
		if (Speed > 150.0 && FVector::Dist2D(At, Near_) < FMath::Max(Stop, Speed * 2.0)) { for (double Far = 0.0; Far < Stop + Speed; Far += 100.0) { const FVector P = At + Moves.GetSafeNormal2D() * Far; if (FMath::PointDistToSegment(FVector(P.X, P.Y, 0.0), FVector(A.X, A.Y, 0.0), FVector(B.X, B.Y, 0.0)) < 250.0) { return false; } } }
	}
	const UBakuTraffic* Traffic = Car->GetTraffic();
	return !Traffic || Traffic->MayCross(One.Walk, A, B, Time);
}

bool UBakuPeople::Pose(const FString& Name, const FVector& At, float Yaw, int32 Does)
{
	const int32 Figure = Figures.IndexOfByPredicate([&](const FFigure& One) { return One.Shape && One.Shape->GetName() == Name; });
	if (Figure == INDEX_NONE || !Drawn.IsValidIndex(Figure) || Spare[Figure].IsEmpty()) { return false; }
	FHitResult Ground;
	FCollisionQueryParams Rule(NAME_None, false, GetOwner());
	FPerson& One = Posed.AddDefaulted_GetRef();
	One.Figure = Figure; One.Slot = Spare[Figure].Pop(); One.Does = Does; One.Yaw = Yaw; One.Pick = 0.3f; One.Speed = 0.0f;
	One.At = GetWorld()->LineTraceSingleByChannel(Ground, At + FVector(0.0, 0.0, 150.0), At - FVector(0.0, 0.0, 600.0), ECC_Visibility, Rule) ? Ground.ImpactPoint : At;
	return true;
}

void UBakuPeople::Direct(int32 Who, const FVector& At, float Yaw, int32 Does, float Speed)
{
	if (!Posed.IsValidIndex(Who)) { return; }
	FPerson& One = Posed[Who];
	One.At = At; One.Does = Does; One.Speed = Speed;
	One.Yaw = Speed > 0.0f ? Yaw : One.Yaw + FMath::FindDeltaAngleDegrees(One.Yaw, Yaw) * 0.08f;
}

void UBakuPeople::Hold(const FPerson& One, const FTransform& Stands_, int32 (&Used)[3])
{
	const FGait& G = One.Gait;
	const int32 Clip = G.Mix > 0.45f ? G.Now : G.Was, What = HeldIn(Clip, One.bBag);
	if (What == INDEX_NONE || !Things[What] || Used[What] >= Held) { return; }
	const FFigure& Who = Figures[One.Figure];
	int32 Of = Clip, Row = 0;
	if (What == Bag && Who.Hand[Of].IsEmpty()) { Of = Stands; }
	else { const FClip& C = Who.Clips[Of]; Row = FMath::FloorToInt32(FMath::Fmod((G.Mix > 0.45f ? G.At : G.WasAt) * C.Fps, FMath::Max(C.Frames, 1.0f))); }
	const TArray<FVector3f>& Hand = Who.Hand[Of];
	if (3 * Row + 2 >= Hand.Num()) { return; }
	const FVector At(Hand[3 * Row]), Fingers(Hand[3 * Row + 1]), Up(Hand[3 * Row + 2]);
	// A telephone lies along the hand with its glass to the thumb, a cup stays upright, a bag hangs.
	const FQuat Turn = What == Phone ? FRotationMatrix::MakeFromZX(Up, FVector::CrossProduct(Fingers, Up)).ToQuat() : What == Cup ? FRotationMatrix::MakeFromZ(Up * 0.35 + FVector::UpVector).ToQuat() : FQuat::Identity;
	const float Look = One.Pick;
	Things[What]->UpdateInstanceTransform(Used[What], FTransform(Turn, At) * Stands_, true, false, true);
	Things[What]->SetCustomData(Used[What]++, MakeArrayView(&Look, 1), false);
}

void UBakuPeople::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	const double Began = FPlatformTime::Seconds();
	Delta = FMath::Min(Delta, 0.1f);
	Pictures++;
	const ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	const AActor* Me = Car->Here();
	const FVector Here = Me->GetActorLocation(), Moves = Car->PlayerMoves();
	const APlayerController* Hand = GetWorld()->GetFirstPlayerController();
	const FVector Sees = Hand && Hand->PlayerCameraManager ? Hand->PlayerCameraManager->GetCameraRotation().Vector() : Me->GetActorForwardVector();
	const FTransform Box = Car->PlayerStands();	// the car, or the motorcycle he rides
	// It ran into something: half a car length of its speed gone in one picture is no braking.
	if (Before.Size() > 500.0 && (Moves - Before).Size() > 420.0 && !Moves.IsZero()) { Bang(Box.GetLocation()); }
	Before = Moves;
	Street_.Reset();
	// Does a car stand there, one of the street or the player's?
	const FTransform Mine = Car->GetBody()->Stands();
	auto Stands_ = [&](const FVector& There)
	{
		const FVector In = Mine.InverseTransformPositionNoScale(There);
		return (FMath::Abs(In.X) < 265.0 && FMath::Abs(In.Y) < 135.0 && FMath::Abs(In.Z) < 250.0) || (Car->GetTraffic() && Car->GetTraffic()->Stands(There, 40.0));
	};
	int32 Used[3] = {};
	for (int32 i = People.Num() - 1; i >= 0; i--)
	{
		const FVector To = People[i].At - Here;
		const double Far = To.Size2D();
		if (Far > Gone || (Far > Behind && (To.GetSafeNormal() | Sees) < 0.1)) { Remove(i); }
	}
	if ((Counts -= Delta) <= 0.0f) { Counts = 0.5f; Wanted = Belong(Here); }
	for (int32 i = 0; i < 12 && People.Num() < Wanted * UBakuNight::Awake(GetWorld()); i++) { if (Add(false)) { break; } }

	for (FPerson& One : People)
	{
		const FWalk* Walk = &Walks[One.Walk];
		FVector2D Way;
		const FVector Was = One.At;
		bool bHalts = false;
		if (One.Fright > 0.0f)
		{
			One.Fright -= Delta;
			One.Aside += One.Leaps * Delta;
			One.Leaps *= FMath::Exp(-1.6f * Delta);
			One.At = On(*Walk, One.S, Way) + FVector(One.Aside, 0.0);
			One.Rests = FMath::Max(One.Rests, 2.0f);	// he stands and looks after it
			if (One.Fright <= 0.0f && !One.bGoes)
			{
				// And most have something to say to that.
				One.Stares = Dice.FRandRange(3.5f, 7.0f); One.Does = Stands; One.Until = One.Stares; Noise = Car->GetActorLocation();
				if (One.bOut || Dice.FRand() < 0.7f) { One.Scolds_ = Figures[One.Figure].Clips[Scolds].Frames / FMath::Max(Figures[One.Figure].Clips[Scolds].Fps, 1.0f) - 0.25f; Shouted++; }
				One.Rests = FMath::Max(One.Rests, One.Stares);
			}
			// In the middle of the street nobody stands about.
			if (One.bGoes) { One.Rests = 0.0f; }
		}
		else
		{
			One.Rests -= Delta; One.Next -= Delta;
			if (One.Next < 0.0f && One.From == INDEX_NONE)
			{
				// He stops: for his telephone, for a call, with a coffee, or just so.
				One.Next = Dice.FRandRange(25.0f, 120.0f); One.Rests = Dice.FRandRange(6.0f, 24.0f); One.Until = One.Rests;
				const float What = Dice.FRand();
				One.Does = One.bBag ? (What < 0.5f ? Stands : Chats) : What < 0.35f ? Waits : What < 0.55f ? Calls : What < 0.72f ? Sips : What < 0.85f ? Chats : Stands;
			}
			if (One.bTalks)
			{
				if (One.Rests <= 0.0f) { One.bTalks = false; One.Next = Dice.FRandRange(25.0f, 120.0f); }
				else if ((One.Until -= Delta) < 0.0f)
				{
					// One talks, the others listen.
					One.Does = One.Does != Tells && Dice.FRand() < 0.45f ? Tells : Dice.FRand() < 0.6f ? Chats : Stands;
					One.Until = One.Does == Tells ? Dice.RandRange(1, 3) * Figures[One.Figure].Clips[Tells].Frames / FMath::Max(Figures[One.Figure].Clips[Tells].Fps, 1.0f) : Dice.FRandRange(2.0f, 7.0f);
				}
			}
			if (One.From != INDEX_NONE && !One.bGoes)
			{
				// To the edge of the pavement, and there he waits until he may.
				const double Off = One.Aside.Size();
				if (Off > 25.0 && One.Rests <= 0.0f) { One.Aside *= FMath::Max(1.0 - One.Speed * Delta / Off, 0.0); One.Until = Dice.FRandRange(0.1f, 0.6f); }
				if ((One.Until -= Delta) < 0.0f || One.Next < -60.0f)
				{
					One.Until = 0.5f;
					// Not while he looks at something else, and only from the edge.
					One.bGoes = Off <= 25.0 && One.Rests <= 0.0f && May(One);
					// After a minute he goes on along the pavement, also when something stands where he wants to wait.
					if (!One.bGoes && One.Next < -60.0f)
					{
						const TPair<int32, float>& Back = Ends[2 * One.Walk + One.From];
						const int32 Came = One.Walk;
						One.Walk = Back.Key; Walk = &Walks[One.Walk]; One.S = Back.Value; One.Long = LongOf(One.Walk); One.From = INDEX_NONE; One.Over_ = Came; One.Next = Dice.FRandRange(25.0f, 90.0f);
						One.Aside = FVector2D(Was - On(*Walk, One.S, Way));
					}
				}
			}
			else if (One.Rests <= 0.0f)
			{
				const float Was_ = One.S;
				On(*Walk, One.S, Way);
				// He does not leave his line behind while he walks round something.
				// On the street he stops for a car that is where he wants to step.
				bHalts = One.bGoes && Car->GetTraffic() && Car->GetTraffic()->Stands(One.At + FVector(Way, 0.0) * (One.Way * 95.0), 45.0);
				// The flank of a long one that turns comes nearer while he stands: a step back, as everybody does.
				if (One.bGoes && Car->GetTraffic() && Car->GetTraffic()->Stands(One.At, 60.0, true))
				{
					bHalts = true;
					if (!Car->GetTraffic()->Stands(One.At - FVector(Way, 0.0) * (One.Way * 95.0), 45.0)) { One.S -= 1.6f * One.Speed * One.Way * Delta; }
				}
				// Put out of his car he goes round what stands between him and the pavement.
				const bool bBlocked = One.bOut && Stands_(One.At - FVector(One.Aside.GetSafeNormal() * 90.0, 0.0));
				if (One.bOut && Stands_(One.At + FVector(Way, 0.0) * (One.Way * 90.0))) { bHalts = true; if (bBlocked && Dice.FRand() < Delta) { One.Way = -One.Way; } }
				if (!bHalts && (bBlocked || One.Aside.SizeSquared() < 420.0 * 420.0)) { One.S += One.Speed * (One.bGoes ? 1.2f : 1.0f) * One.Way * Delta; }
				// Here he could go over the street, and now and then he does.
				if (One.From == INDEX_NONE && !One.bPair && !One.bOut)
				{
					for (auto Door = Doors.CreateConstKeyIterator(One.Walk); Door; ++Door)
					{
						const FDoor& D = Door.Value();
						// Only who passes it: the one who just came over it stands exactly there.
						if (One.Over_ == D.Over || Was_ == One.S || (D.S - Was_) * (D.S - One.S) > 0.0f || Dice.FRand() > 0.4f) { continue; }
						const FVector Now = On(*Walk, One.S, Way) + FVector(One.Aside, 0.0);
						One.Walk = D.Over; Walk = &Walks[One.Walk]; One.Long = LongOf(One.Walk); One.From = D.End; One.bGoes = false; One.Over_ = INDEX_NONE; One.Way = D.End ? -1 : 1; One.S = D.End ? One.Long : 0.0f;
						One.Aside = FVector2D(Now - On(*Walk, One.S, Way)); One.Round = 0.0f; One.Next = 0.0f;
						break;
					}
				}
				// Back to his own line, not faster than he can walk aside.
				const double Off = One.Aside.Size();
				if (One.Round != 0.0f)
				{
					// Round a post, a tree or a bin, and then back.
					const FVector2D Side(FMath::Sin(FMath::DegreesToRadians(-One.Yaw)), FMath::Cos(FMath::DegreesToRadians(-One.Yaw)));
					if (Off < 170.0) { One.Aside += Side * (FMath::Sign(One.Round) * 75.0 * Delta); }
					One.Round = FMath::Abs(One.Round) <= Delta ? 0.0f : One.Round - FMath::Sign(One.Round) * Delta;
				}
				else if (Off > 30.0 && !bBlocked) { One.Aside *= FMath::Max(1.0 - (One.bOut ? One.Speed : 60.0) * Delta / Off, 0.0); }
				if (Off < 150.0) { One.bOut = false; }
				One.Looks -= Delta;
				if (One.Looks < 0.0f && One.From == INDEX_NONE)
				{
					// Somebody stands there or comes towards him: he goes past on the side where there is more room, two who meet both to the right.
					const FVector2D Goes(FMath::Cos(FMath::DegreesToRadians(One.Yaw)), FMath::Sin(FMath::DegreesToRadians(One.Yaw)));
					for (int32 n = 0; n < People.Num() + Posed.Num(); n++)
					{
						const FPerson& Other = n < People.Num() ? People[n] : Posed[n - People.Num()];
						const FVector2D To(Other.At - One.At);
						const double Ahead = To | Goes, Beside = To.Y * Goes.X - To.X * Goes.Y;
						// Two on the same spot: they walk apart.
						if (&Other != &One && !One.bPair && One.Round == 0.0f && To.SizeSquared() < 52.0 * 52.0) { One.Round = (FMath::Abs(Beside) < 1.0 ? &One < &Other : Beside < 0.0) ? 0.4f : -0.4f; continue; }
						if (Ahead < 25.0 || Ahead > 210.0 || FMath::Abs(Beside) > 48.0 || One.Round != 0.0f) { continue; }
						const bool bMeets = Other.Rests <= 0.0f && FMath::Cos(FMath::DegreesToRadians(Other.Yaw - One.Yaw)) < -0.3f;
						if (!bMeets && Other.Rests <= 0.0f && Other.Speed > One.Speed * 0.95f) { continue; }
						One.Round = bMeets || Beside < 0.0 ? 0.7f : -0.7f;
					}
					One.Looks = 0.3f;
					FCollisionQueryParams Rule(NAME_None, false, GetOwner());
					FHitResult Hit;
					const FVector Nose = FRotator(0.0, One.Yaw, 0.0).Vector(), Eye = One.At + FVector(0, 0, 95);
					// The physics knows only the lamps and trees near the player.
					const UBakuBreak* Breaks = CastChecked<ABakuDrivePawn>(GetOwner())->GetBreaks();
					if ((GetWorld()->SweepSingleByChannel(Hit, Eye, Eye + Nose * 190.0, FQuat::Identity, ECC_WorldStatic, FCollisionShape::MakeSphere(24.0f), Rule) && !Hit.bStartPenetrating && FMath::Abs(Hit.ImpactNormal.Z) < 0.6) || (Breaks->Clear(Eye, Eye, 24.0) && !Breaks->Clear(Eye, Eye + Nose * 190.0, 24.0)))
					{
						// To the side where his way is freer.
						const FVector Right(-Nose.Y, Nose.X, 0.0);
						const auto Free = [&](double Way_) { FHitResult Far; return GetWorld()->SweepSingleByChannel(Far, Eye + Right * Way_ * 70.0, Eye + Right * Way_ * 70.0 + Nose * 260.0, FQuat::Identity, ECC_WorldStatic, FCollisionShape::MakeSphere(24.0f), Rule) ? (Far.bStartPenetrating ? 0.0f : Far.Time) : Breaks->Clear(Eye + Right * Way_ * 70.0, Eye + Right * Way_ * 70.0 + Nose * 260.0, 24.0) ? 1.0f : 0.4f; };
						const float R = Free(1.0), L = Free(-1.0);
						One.Round = (R == L ? One.Pick > 0.5f : R > L) ? 0.8f : -0.8f;
					}
				}
				if (One.bGoes && (One.S < 0.0f || One.S > One.Long))
				{
					// Over, and on along the pavement there, left or right.
					const TPair<int32, float>& There = Ends[2 * One.Walk + (One.S > 0.0f ? 1 : 0)];
					const FVector Tip = One.At;
					One.Over_ = One.Walk;
					One.Walk = There.Key; Walk = &Walks[One.Walk]; One.S = There.Value; One.Long = LongOf(One.Walk); One.From = INDEX_NONE; One.bGoes = false;
					One.Way = Dice.FRand() < 0.5f ? 1 : -1; One.Next = Dice.FRandRange(20.0f, 90.0f);
					One.Aside = FVector2D(Tip - On(*Walk, One.S, Way));
					Crossed++;
				}
				else if (One.S < 0.0f || One.S > One.Long)
				{
					const int32 On = Walk->On[One.S > 0.0f ? 1 : 0];
					const FVector Tip = One.At;
					if (On >= 0)
					{
						One.Walk = On / 2; Walk = &Walks[One.Walk]; One.Long = 0.0f;
						for (int32 i = 0; i + 1 < Walk->Num; i++) { const FVector3f D = Spots[Walk->First + i + 1] - Spots[Walk->First + i]; One.Long += FVector2f(D.X, D.Y).Size(); }
						One.Way = On % 2 ? -1 : 1;
						One.S = On % 2 ? One.Long : 0.0f;
					}
					else { One.Way = -One.Way; One.S = FMath::Clamp(One.S, 0.0f, One.Long); }
					// The gap to the next line is walked as a way back to the line.
					One.Aside = FVector2D(Tip - this->On(*Walk, One.S, Way));
				}
			}
			One.At = On(*Walk, One.S, Way) + FVector(One.Aside, 0.0);
			One.At.Z = FMath::FInterpTo(Was.Z, One.At.Z, Delta, 12.0f);
		}
		Scare(One, Box.GetLocation(), Moves, Box, Delta);
		// Nobody walks through the player either.
		if (Me != GetOwner() && !Car->Rides()) { FVector2D Off(One.At - Here); if (const double Far = Off.Size(); Far < 65.0 && Far > 1.0) { const FVector2D Push = Off / Far * (65.0 - Far); One.Aside += Push; One.At += FVector(Push, 0.0); } }

		const FVector2D Step(One.At - Was);
		const float Speed = Step.Size() / FMath::Max(Delta, 0.001f);
		const bool bGoes = Speed > 25.0f;
		One.Scolds_ -= Delta; One.Stares -= Delta;
		if (One.bGoes) { Street_.Add({ One.At, bHalts ? FVector::ZeroVector : FVector(Way * One.Way, 0.0), One.Walk }); }
		else if (One.bOut) { Street_.Add({ One.At, Speed > 25.0f ? FVector(Step.GetSafeNormal(), 0.0) : FVector::ZeroVector }); }
		// Who stands turns to what he looks at: the car that nearly had him, the crash, the others, the other side of the street.
		const FVector Sight = One.Scolds_ > 0.0f ? Car->GetActorLocation() - One.At : Noise - One.At;
		const float Looks_ = One.Scolds_ > 0.0f || One.Stares > 0.0f ? FMath::RadiansToDegrees(FMath::Atan2(Sight.Y, Sight.X)) : One.bTalks ? One.Faces : One.From != INDEX_NONE ? FMath::RadiansToDegrees(FMath::Atan2(Way.Y * One.Way, Way.X * One.Way)) : One.Yaw;
		if (!bGoes) { One.Yaw += FMath::Clamp(FMath::FindDeltaAngleDegrees(One.Yaw, Looks_), -200.0f * Delta, 200.0f * Delta); }
		if (bGoes) { One.Yaw += FMath::Clamp(FMath::FindDeltaAngleDegrees(One.Yaw, float(FMath::RadiansToDegrees(FMath::Atan2(Step.Y, Step.X)))), -420.0f * Delta, 420.0f * Delta); }
		One.Gait.Go(!bGoes ? (One.Scolds_ > 0.0f ? Scolds : One.From != INDEX_NONE ? Stands : One.Does) : Speed > 240.0f ? Runs : Speed > 175.0f ? Hurries : WalksOn);
		One.Gait.Tick(Figures[One.Figure], Speed, Delta);
		float Numbers[4];
		One.Gait.Write(Figures[One.Figure], One.Pick, Numbers);
		UInstancedStaticMeshComponent* Copies = Drawn[One.Figure];
		Copies->UpdateInstanceTransform(One.Slot, FTransform(FRotator(0.0, One.Yaw, 0.0), One.At), true, false, true);
		Copies->SetCustomData(One.Slot, MakeArrayView(Numbers, 4), false);
		if (FVector::DistSquared(One.At, Here) < 6000.0 * 6000.0) { Hold(One, FTransform(FRotator(0.0, One.Yaw, 0.0), One.At), Used); }
	}
	for (FPerson& One : Posed)
	{
		One.Gait.Go(One.Does);
		One.Gait.Tick(Figures[One.Figure], One.Speed, Delta);
		float Numbers[4];
		One.Gait.Write(Figures[One.Figure], One.Pick, Numbers);
		Drawn[One.Figure]->UpdateInstanceTransform(One.Slot, FTransform(FRotator(0.0, One.Yaw, 0.0), One.At), true, false, true);
		Drawn[One.Figure]->SetCustomData(One.Slot, MakeArrayView(Numbers, 4), false);
		Hold(One, FTransform(FRotator(0.0, One.Yaw, 0.0), One.At), Used);
	}
	for (int32 k = 0; k < Things.Num(); k++)
	{
		if (!Things[k]) { continue; }
		for (int32 i = Used[k]; i < Shown[k]; i++) { Things[k]->UpdateInstanceTransform(i, Nowhere, true, false, true); }
		Shown[k] = Used[k];
		Things[k]->MarkRenderInstancesDirty();
	}
	for (UInstancedStaticMeshComponent* Copies : Drawn) { Copies->MarkRenderInstancesDirty(); }
	if (Pictures > 30) { Slowest = FMath::Max(Slowest, float((FPlatformTime::Seconds() - Began) * 1000.0)); }
}
