#include "BakuMetro.h"
#include "BakuDrive.h"
#include "BakuMetroApart.h"
#include "BakuMetroTrain.h"
#include "Async/Async.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/AssetManager.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Engine/StreamableManager.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "TimerManager.h"
#include "UnrealClient.h"

namespace
{
	// How far one sees along a straight tunnel, and how much farther a thing may be before it goes again.
	constexpr double SeesTunnel = 36000.0, SeesHall = 42000.0, SeesTrain = 40000.0, Slack = 6000.0;
	/** From the street: the station in the open. */
	constexpr double SeesOpen = 50000.0;
	constexpr int32 MostLamps = 40;
	constexpr double BunchSize = 900.0;		// cm: lamps in such a piece of the hall are one light from afar
	constexpr double OneByOne = 1500.0;		// cm: nearer than this every lamp has its own
	constexpr double LitFar = 13000.0;		// cm: a whole hall, from one end to the other
	const TCHAR* Home = TEXT("/Game/Metro/");
}

// ---- a place

ABakuMetroPlace::ABakuMetroPlace()
{
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

void ABakuMetroPlace::Come(const TArray<FBakuMetroData::FPiece>& What, const FTransform& Where, const FBakuMetroData& All)
{
	Pieces = What;
	SetActorTransform(Where);
	TSet<FName> Names;
	for (const auto& P : Pieces)
	{
		Names.Add(P.What);
		if (const auto* Of = All.Lamps.Find(P.What)) { for (const auto& L : *Of) { Lamps.Add({ Where.TransformPosition(P.Where.TransformPosition(L.At)), L.Lumen, L.Warm }); } }
	}
	Bunch();
	if (Station >= 0) { for (const auto& S : All.Stations[Station].Stairs) { Names.Add(S.Step); } }
	const TArray<FSoftObjectPath> Paths = UBakuMetro::Paths(Names);
	if (Paths.IsEmpty()) { Build(); return; }
	TWeakObjectPtr<ABakuMetroPlace> Self(this);
	Fetched = UAssetManager::GetStreamableManager().RequestAsyncLoad(Paths, FStreamableDelegate::CreateLambda([Self] { if (Self.IsValid()) { Self->Build(); } }));
}

void ABakuMetroPlace::Build()
{
	if (bFetched) { return; }
	bFetched = true;
	TMap<FName, TArray<FTransform>> Kinds;
	for (const auto& P : Pieces) { Kinds.FindOrAdd(P.What).Add(P.Where); }
	Pieces.Empty();
	UE_LOG(LogBakuDrive, Log, TEXT("Metro: %d kinds of pieces come"), Kinds.Num());
	for (auto& Kind : Kinds) { Coming.Add({ Kind.Key, MoveTemp(Kind.Value) }); }
}

void ABakuMetroPlace::Grow(double Until)
{
	if (!bFetched || bThere) { return; }
	while (Coming.Num() && FPlatformTime::Seconds() < Until)
	{
		const auto Kind = Coming.Pop();
		Put(Kind.Key, Kind.Value);
	}
	bThere = Coming.IsEmpty();
	if (bThere) { UE_LOG(LogBakuDrive, Log, TEXT("Metro: %s is there"), *(Station >= 0 ? FString::Printf(TEXT("station %d"), Station) : TEXT("a square"))); }
}

void ABakuMetroPlace::Put(FName What, const TArray<FTransform>& Where)
{
	for (const TCHAR* Skin : { TEXT(""), TEXT("Glass"), TEXT("Leaf"), TEXT("LeafGlass") })
	{
		UStaticMesh* Shape = UBakuMetro::Shape(FName(What.ToString() + Skin));
		if (!Shape) { if (!*Skin) { UE_LOG(LogBakuDrive, Warning, TEXT("Metro: no piece %s"), *What.ToString()); } continue; }
		UInstancedStaticMeshComponent* Copies = NewObject<UInstancedStaticMeshComponent>(this);
		Copies->SetStaticMesh(Shape);
		Copies->SetCollisionProfileName(*Skin ? TEXT("NoCollision") : TEXT("BlockAll"));
		if (!*Skin) { UBakuMetroApart::Mark(Copies); }
		Copies->SetCanEverAffectNavigation(false);
		Copies->SetupAttachment(RootComponent);
		Copies->AddInstances(Where, false);
		if (FCString::Strncmp(Skin, TEXT("Leaf"), 4) == 0)
		{
			Copies->SetMobility(EComponentMobility::Movable);
			Leaves.Add(Copies);
			FLane& Lane = Lanes.AddDefaulted_GetRef();
			Lane.Shut = Where;
			Lane.Open.SetNumZeroed(Where.Num());
			const FBox Box = Shape->GetBoundingBox();
			Lane.Hinge = FMath::Abs(Box.Min.X) < FMath::Abs(Box.Max.X) ? Box.Min.X : Box.Max.X;
		}
		Copies->RegisterComponent();
	}
}

void ABakuMetroPlace::Stairs(const FBakuMetroData::FStation& Of, double Clock)
{
	if (!bThere || Of.Stairs.IsEmpty()) { return; }
	for (int32 k = 0; k < Of.Stairs.Num(); k++)
	{
		const auto& Flight = Of.Stairs[k];
		if (!Steps.IsValidIndex(k))
		{
			UInstancedStaticMeshComponent* New = NewObject<UInstancedStaticMeshComponent>(this);
			New->SetMobility(EComponentMobility::Movable);
			New->SetStaticMesh(UBakuMetro::Shape(Flight.Step));
			// The slope below carries who stands on it; the steps are only seen.
			New->SetCollisionProfileName(TEXT("NoCollision"));
			New->SetCanEverAffectNavigation(false);
			New->SetupAttachment(RootComponent);
			New->RegisterComponent();
			Steps.Add(New);
		}
		else if (!Flight.Runs) { continue; }
		// Along the level, as the lists count: a step lies `Every` farther than the one before it.
		TArray<double> Far = { 0.0 };
		for (int32 i = 1; i < Flight.Path.Num(); i++) { Far.Add(Far.Last() + FVector::Dist(Flight.Path[i], Flight.Path[i - 1])); }
		const FRotator Look(0.0, (Flight.Path.Last() - Flight.Path[0]).Rotation().Yaw, 0.0);
		const int32 Count = FMath::FloorToInt32(Far.Last() / Flight.Every);
		double S = FMath::Fmod(Clock * Flight.Speed * Flight.Runs, Flight.Every);
		if (S < 0.0) { S += Flight.Every; }
		TArray<FTransform> At;
		int32 i = 1;
		for (int32 n = 0; n < Count; n++, S += Flight.Every)
		{
			while (i + 1 < Far.Num() && Far[i] < S) { i++; }
			At.Add(FTransform(Look, FMath::Lerp(Flight.Path[i - 1], Flight.Path[i], FMath::Clamp((S - Far[i - 1]) / FMath::Max(Far[i] - Far[i - 1], 1.0e-6), 0.0, 1.0))));
		}
		if (Steps[k]->GetInstanceCount() != At.Num()) { Steps[k]->ClearInstances(); Steps[k]->AddInstances(At, false); }
		else { Steps[k]->BatchUpdateInstancesTransforms(0, At, false, true, true); }
	}
}

void ABakuMetroPlace::Gates(const FVector& Feet, float Delta)
{
	const FVector Here = GetActorTransform().InverseTransformPosition(Feet);
	for (int32 k = 0; k < Leaves.Num(); k++)
	{
		FLane& Lane = Lanes[k];
		bool bMoved = false;
		for (int32 i = 0; i < Lane.Shut.Num(); i++)
		{
			// The middle of the lane is beside the post.
			const FVector Mid = Lane.Shut[i].TransformPosition(FVector(Lane.Hinge * 3.0, 0.0, 0.0));
			const float Want = FVector::Dist2D(Mid, Here) < 150.0 && FMath::Abs(Mid.Z - Here.Z) < 200.0 ? 1.0f : 0.0f;
			const float Now = FMath::FInterpConstantTo(Lane.Open[i], Want, Delta, 4.0f);
			if (Now == Lane.Open[i]) { continue; }
			Lane.Open[i] = Now;
			bMoved = true;
			// It slides into its post.
			const double Left = 1.0 - 0.97 * Now;
			const FTransform In(FQuat::Identity, FVector(Lane.Hinge * (1.0 - Left), 0.0, 0.0), FVector(Left, 1.0, 1.0));
			Leaves[k]->UpdateInstanceTransform(i, In * Lane.Shut[i], false, false, true);
		}
		if (bMoved) { Leaves[k]->MarkRenderStateDirty(); }
	}
}

// ---- the metro

UBakuMetro* UBakuMetro::Of(const UObject* Who) { const UWorld* World = Who ? Who->GetWorld() : nullptr; return World ? World->GetSubsystem<UBakuMetro>() : nullptr; }

UStaticMesh* UBakuMetro::Shape(FName Name)
{
	const FString File = Home + Name.ToString();
	return FPackageName::DoesPackageExist(File) ? LoadObject<UStaticMesh>(nullptr, *(File + TEXT(".") + Name.ToString())) : nullptr;
}

TArray<FSoftObjectPath> UBakuMetro::Paths(const TSet<FName>& Names)
{
	TArray<FSoftObjectPath> Out;
	for (const FName& Name : Names) { for (const TCHAR* Skin : { TEXT(""), TEXT("Glass"), TEXT("Leaf"), TEXT("LeafGlass") }) { const FString One = Name.ToString() + Skin; if (FPackageName::DoesPackageExist(Home + One)) { Out.Add(FSoftObjectPath(Home + One + TEXT(".") + One)); } } }
	return Out;
}

void UBakuMetro::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	FString File = FPaths::ProjectContentDir() / TEXT("Metro/Data/metro.json");
	FParse::Value(FCommandLine::Get(), TEXT("BakuMetroList="), File);	// another list with the same pieces, for tests
	if (!FPaths::FileExists(File)) { UE_LOG(LogBakuDrive, Display, TEXT("Metro: not in this game, make it with tools/unreal-metro.zsh")); return; }
	FString List;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuMetroViews="), List)) { FFileHelper::LoadFileToStringArray(Views, *List); }
	TWeakObjectPtr<UBakuMetro> Self(this);
	Async(EAsyncExecution::ThreadPool, [File, Self]
	{
		TSharedPtr<const FBakuMetroData> Read = FBakuMetroData::Read(File);
		AsyncTask(ENamedThreads::GameThread, [Read, Self]
		{
			if (!Self.IsValid()) { return; }
			if (!Read) { UE_LOG(LogBakuDrive, Error, TEXT("Metro: its list can't be read")); return; }
			Self->All = Read;
			Self->StepAside();
			int32 Trains = 0;
			for (const auto& S : Read->Services) { Trains += S.Trains; }
			UE_LOG(LogBakuDrive, Display, TEXT("Metro: %d stations, %d trains"), Read->Stations.Num(), Trains);
		});
	});
}

void UBakuMetro::StepAside()
{
	if (All->Signs.IsEmpty()) { return; }
	UWorld* World = GetWorld();
	TArray<UInstancedStaticMeshComponent*> Posts;
	for (TActorIterator<AActor> It(World); It; ++It)
	{
		TInlineComponentArray<UInstancedStaticMeshComponent*> Parts(*It);
		for (UInstancedStaticMeshComponent* Part : Parts) { if (Part->GetStaticMesh() && Part->GetStaticMesh()->GetName().EndsWith(TEXT("SignMetro"))) { Posts.Add(Part); } }
	}
	int32 Done = 0;
	for (const FBakuMetroData::FSignMove& Move : All->Signs)
	{
		bool bFound = false;
		for (UInstancedStaticMeshComponent* Part : Posts)
		{
			for (int32 i = 0; i < Part->GetInstanceCount() && !bFound; i++)
			{
				FTransform At;
				if (!Part->GetInstanceTransform(i, At, true) || FVector::DistSquared2D(At.GetLocation(), Move.From) > FMath::Square(50.0)) { continue; }
				// On the pavement that really lies there.
				FVector Foot = Move.To;
				FHitResult Floor;
				FCollisionQueryParams Not(SCENE_QUERY_STAT(BakuMetroPosts), true);
				Not.AddIgnoredComponent(Part);
				if (World->LineTraceSingleByObjectType(Floor, Foot + FVector(0.0, 0.0, 200.0), Foot - FVector(0.0, 0.0, 200.0), FCollisionObjectQueryParams(ECC_WorldStatic), Not)) { Foot.Z = Floor.ImpactPoint.Z; }
				At.SetLocation(Foot);
				bFound = Part->UpdateInstanceTransform(i, At, true, true, true);
			}
		}
		Done += bFound;
		// A new map can have put it elsewhere: then it stays there.
		if (!bFound) { UE_LOG(LogBakuDrive, Warning, TEXT("Metro: no red M stands at %s, so none goes to its better place"), *(Move.From / 100.0).ToCompactString()); }
	}
	UE_LOG(LogBakuDrive, Display, TEXT("Metro: %d of %d posts with the red M went to a better place"), Done, All->Signs.Num());
}

double UBakuMetro::Clock() const { return GetWorld()->GetTimeSeconds() + Shift; }
void UBakuMetro::Set(double Now) { Shift = Now - GetWorld()->GetTimeSeconds(); }

bool UBakuMetro::Holds(const UObject* Who, const FVector& At)
{
	const UBakuMetro* Metro = Of(Who);
	return Metro && Metro->All && (Metro->bUnder || Metro->TrainAt(At));
}

ABakuMetroTrain* UBakuMetro::TrainAt(const FVector& At, int32* Car) const
{
	for (ABakuMetroTrain* Train : Trains) { if (Train) { const int32 In = Train->CarAt(At); if (In >= 0) { if (Car) { *Car = In; } return Train; } } }
	return nullptr;
}

void UBakuMetro::Under(bool bNow)
{
	bUnder = bNow;
	Apart();
}

void UBakuMetro::Apart()
{
	bool bSky = false;
	if (FBakuMetroData::OpenAir()) { for (const auto& S : All->Stations) { bSky |= S.bOpen && S.Far(Sees) < SeesOpen; } }
	if (UBakuMetroApart* From = UBakuMetroApart::Of(this)) { From->Keep(bUnder, bSky); }
}

void UBakuMetro::Around()
{
	UWorld* World = GetWorld();
	// What tunnels and trains are made of, once, before the first of them is seen.
	const auto Fetch = [&]
	{
		if (Shared) { return; }
		TSet<FName> Names = { TEXT("HeadCar"), TEXT("MiddleCar"), TEXT("DoorLeft"), TEXT("DoorRight"), TEXT("Bogie"), TEXT("Wheels"), TEXT("TunnelBend"), TEXT("TunnelBoxBend"), TEXT("TunnelRibBend"), TEXT("TrackBend"), TEXT("TrackNewBend"), TEXT("TrackOpenBend") };
		Shared = UAssetManager::GetStreamableManager().RequestAsyncLoad(Paths(Names));
	};
	const auto Keep = [&](TMap<FIntPoint, TObjectPtr<ABakuMetroPlace>>& There, const TMap<FIntPoint, TArray<FBakuMetroData::FPiece>>& Lists, double Far)
	{
		for (auto It = There.CreateIterator(); It; ++It)
		{
			const FVector2D Mid((It.Key().X + 0.5) * FBakuMetroData::Square, (It.Key().Y + 0.5) * FBakuMetroData::Square);
			if (Far <= 0.0 || (Mid - FVector2D(Sees)).GetAbsMax() > Far + Slack + FBakuMetroData::Square / 2.0) { if (It.Value()) { It.Value()->Destroy(); } It.RemoveCurrent(); }
		}
		if (Far <= 0.0) { return; }
		const int32 Wide = FMath::CeilToInt32(Far / FBakuMetroData::Square);
		const FIntPoint Mid = FBakuMetroData::SquareOf(Sees);
		for (int32 x = -Wide; x <= Wide; x++) { for (int32 y = -Wide; y <= Wide; y++)
		{
			const FIntPoint Key = Mid + FIntPoint(x, y);
			const FVector2D Middle((Key.X + 0.5) * FBakuMetroData::Square, (Key.Y + 0.5) * FBakuMetroData::Square);
			const TArray<FBakuMetroData::FPiece>* List = Lists.Find(Key);
			if (!List || There.Contains(Key) || (Middle - FVector2D(Sees)).GetAbsMax() > Far + FBakuMetroData::Square / 2.0) { continue; }
			ABakuMetroPlace* New = World->SpawnActor<ABakuMetroPlace>();
			New->Come(*List, FTransform::Identity, *All);
			There.Add(Key, New);
		} }
	};
	if (bUnder) { Fetch(); }
	Keep(Tunnels, All->Under, bUnder ? SeesTunnel : 0.0);
	Keep(Outside, All->Open, !FBakuMetroData::OpenAir() ? 0.0 : bUnder ? SeesTunnel : SeesOpen);
	for (int32 i = 0; i < All->Stations.Num(); i++)
	{
		const auto& S = All->Stations[i];
		const double Far = S.Far(Sees), Most = S.bOpen && !FBakuMetroData::OpenAir() ? 0.0 : bUnder ? SeesHall : S.bOpen ? SeesOpen : 0.0;
		TObjectPtr<ABakuMetroPlace>* Found = Halls.Find(i);
		// In the street none is left, however near: its walls would stand there among the houses.
		if (Found && (Most <= 0.0 || Far > Most + Slack)) { if (*Found) { (*Found)->Destroy(); } Halls.Remove(i); }
		else if (!Found && Far < Most)
		{
			Fetch();
			ABakuMetroPlace* New = World->SpawnActor<ABakuMetroPlace>();
			New->Station = i;
			New->Come(S.Pieces, S.Frame, *All);
			Halls.Add(i, New);
		}
	}
}

void UBakuMetro::Drive()
{
	const bool bReady = Shared && Shared->HasLoadCompleted();
	for (int32 s = 0; s < All->Services.Num(); s++)
	{
		const auto& Service = All->Services[s];
		for (int32 k = 0; k < Service.Trains; k++)
		{
			const auto When = Service.When(k, Clock());
			const FVector At = Service.Ways[When.Way].Spot(When.Nose - All->NoseToMiddle / 100.0);
			// From the street one sees only the trains of the station in the open.
			bool bSeen = bUnder;
			if (!bSeen) { for (const auto& Hall : Halls) { bSeen |= All->Stations[Hall.Key].bOpen && FVector::Dist2D(All->Stations[Hall.Key].Middle(), At) < 45000.0; } }
			const double Far = FVector::Dist(At, Sees);
			const int32 Have = Trains.IndexOfByPredicate([&](const ABakuMetroTrain* T) { return T && T->GetService() == s && T->GetNumber() == k; });
			if (Have != INDEX_NONE) { if (!bSeen || Far > SeesTrain + Slack) { Trains[Have]->Destroy(); Trains.RemoveAt(Have); } }
			else if (bReady && bSeen && Far < SeesTrain)
			{
				ABakuMetroTrain* New = GetWorld()->SpawnActor<ABakuMetroTrain>();
				New->Be(All, s, k);
				Trains.Add(New);
			}
		}
	}
}

void ABakuMetroPlace::Bunch()
{
	TMap<FIntVector, int32> Cells;
	Bunches.Reset();
	for (int32 i = 0; i < Lamps.Num(); i++)
	{
		const FVector Cell = Lamps[i].At / BunchSize;
		const FIntVector Key(FMath::FloorToInt32(Cell.X), FMath::FloorToInt32(Cell.Y), FMath::FloorToInt32(Cell.Z));
		const int32* Known = Cells.Find(Key);
		FBunch& B = Known ? Bunches[*Known] : Bunches[Cells.Add(Key, Bunches.AddDefaulted())];
		// The middle of them, the stronger ones count more.
		const float Sum = B.As.Lumen + Lamps[i].Lumen, Share = Sum > 0.0f ? Lamps[i].Lumen / Sum : 1.0f;
		B.As.At = B.Of.Num() ? FMath::Lerp(B.As.At, Lamps[i].At, Share) : Lamps[i].At;
		B.As.Warm = B.Of.Num() ? FMath::Lerp(B.As.Warm, Lamps[i].Warm, Share) : Lamps[i].Warm;
		B.As.Lumen = Sum;
		B.Of.Add(i);
	}
}

/** Real light from the lamps nearest to the eye, one by one; the far ones in bunches. */
void UBakuMetro::Shine()
{
	if (!Lights)
	{
		Lights = GetWorld()->SpawnActor<ABakuMetroPlace>();
		for (int32 i = 0; i < MostLamps; i++)
		{
			UPointLightComponent* Light = NewObject<UPointLightComponent>(Lights);
			Light->SetMobility(EComponentMobility::Movable);
			Light->SetIntensityUnits(ELightUnits::Lumens);
			Light->SetUseTemperature(true);
			Light->SetAttenuationRadius(1700.0f);
			Light->SetSourceRadius(12.0f);
			Light->SetSpecularScale(0.5f);
			Light->SetCastShadows(false);
			Light->SetVisibility(false);
			Light->SetupAttachment(Lights->GetRootComponent());
			Light->RegisterComponent();
			Lamps.Add(Light);
		}
		Held.Init(FVector::ZeroVector, MostLamps);
	}
	struct FNear { double Far; const ABakuMetroPlace* Place; const ABakuMetroPlace::FBunch* Bunch; };
	TArray<FNear> Around;
	const auto Take = [&](const ABakuMetroPlace* Place) { if (Place && Place->IsThere()) { for (const auto& B : Place->Bunches) { const double Far = FVector::Dist(B.As.At, Sees); if (Far < LitFar) { Around.Add({ Far, Place, &B }); } } } };
	for (const auto& P : Halls) { Take(P.Value); }
	for (const auto& P : Tunnels) { Take(P.Value); }
	Around.Sort([](const FNear& A, const FNear& B) { return A.Far < B.Far; });
	Around.SetNum(FMath::Min(Around.Num(), MostLamps));
	// The nearest bunches fall apart into their lamps, as far as there are lights for it and one for each of the others.
	TArray<const FBakuMetroData::FLamp*> Near;
	int32 Spare = MostLamps - Around.Num();
	for (const FNear& N : Around)
	{
		if (N.Far > OneByOne || N.Bunch->Of.Num() - 1 > Spare) { Near.Add(&N.Bunch->As); continue; }
		Spare -= N.Bunch->Of.Num() - 1;
		for (const int32 i : N.Bunch->Of) { Near.Add(&N.Place->Lamps[i]); }
	}
	const UBakuMetroApart* Eyes = UBakuMetroApart::Of(this);
	const float Now = (Eyes ? Eyes->Burn() : 1.0f) * Dims;
	if (Now != Burns) { Burns = Now; Held.Init(FVector::ZeroVector, MostLamps); }
	// A lamp that has its light keeps it, so none of them flickers.
	TArray<int32> Free;
	for (int32 i = 0; i < Lamps.Num(); i++)
	{
		const int32 Same = Near.IndexOfByPredicate([&](const auto& N) { return N->At.Equals(Held[i], 1.0); });
		if (Same == INDEX_NONE) { Free.Add(i); } else { Near.RemoveAt(Same); }
	}
	for (const int32 i : Free)
	{
		Lamps[i]->SetVisibility(Near.Num() > 0);
		Held[i] = FVector::ZeroVector;
		if (Near.IsEmpty()) { continue; }
		const auto* L = Near[0];
		Near.RemoveAt(0);
		Held[i] = L->At;
		Lamps[i]->SetWorldLocation(L->At);
		Lamps[i]->SetIntensity(L->Lumen * Burns);
		Lamps[i]->SetTemperature(L->Warm);
	}
}

void UBakuMetro::Dim(float Now)
{
	Now = FMath::Clamp(Now, 0.0f, 1.0f);
	if (Now == Dims) { return; }
	Dims = Now;
	Dull();
	Wait = 0.0f;
}

void UBakuMetro::Dull()
{
	static const FName Glow(TEXT("Glow"));
	const auto Of = [this](AActor* One)
	{
		if (!One) { return; }
		TInlineComponentArray<UStaticMeshComponent*> Parts(One);
		for (UStaticMeshComponent* Part : Parts)
		{
			for (int32 i = 0; i < Part->GetNumMaterials(); i++)
			{
				UMaterialInterface* Has = Part->GetMaterial(i);
				UMaterialInstanceDynamic* Mine = Cast<UMaterialInstanceDynamic>(Has);
				float Own = 0.0f;
				// The signs over the doors have no such number: they go out as a whole.
				if (Mine && !Glows.Contains(Mine)) { Part->SetVisibility(Dims > 0.3f); continue; }
				if (!Mine)
				{
					if (!Has || !Has->GetScalarParameterValue(Glow, Own) || Own <= 0.0f) { continue; }
					Mine = Part->CreateAndSetMaterialInstanceDynamic(i);
					Glows.Add(Mine, Own);
				}
				Mine->SetScalarParameterValue(Glow, Glows[Mine] * Dims);
			}
		}
	};
	for (const auto& P : Halls) { Of(P.Value); }
	for (const auto& P : Tunnels) { Of(P.Value); }
	for (const auto& T : Trains) { Of(T); }
}

bool UBakuMetro::IsSettled() const
{
	if (!All || !Shared || !Shared->HasLoadCompleted() || Halls.IsEmpty() && Tunnels.IsEmpty()) { return false; }
	for (const auto& P : Halls) { if (P.Value && !P.Value->IsThere()) { return false; } }
	for (const auto* Squares : { &Tunnels, &Outside }) { for (const auto& P : *Squares) { if (P.Value && !P.Value->IsThere()) { return false; } } }
	return true;
}

void UBakuMetro::Look(float Delta)
{
	APlayerController* Player = GetWorld()->GetFirstPlayerController();
	if (!Player) { return; }
	constexpr float Settle = 6.0f;
	ViewTime += Delta;
	if (View >= 0 && ViewTime < Settle + 1.0f) { return; }
	View++;
	ViewTime = 0.0f;
	if (!Views.IsValidIndex(View)) { FPlatformMisc::RequestExit(false); Views.Empty(); return; }
	// name, clock at the moment of the picture, from x y z, to x y z; metres on the map.
	TArray<FString> W;
	Views[View].ParseIntoArrayWS(W);
	if (W.Num() < 8) { return; }
	const auto At = [&](int32 i) { return FVector(FCString::Atod(*W[i]), -FCString::Atod(*W[i + 1]), FCString::Atod(*W[i + 2])) * 100.0; };
	if (!Camera) { Camera = GetWorld()->SpawnActor<ACameraActor>(); Camera->GetCameraComponent()->SetFieldOfView(80.0f); Camera->GetCameraComponent()->SetConstraintAspectRatio(false); }
	Camera->SetActorLocationAndRotation(At(2), (At(5) - At(2)).Rotation());
	Player->SetViewTarget(Camera);
	Set(FCString::Atod(*W[1]) - Settle);
	Under(true);
	if (W.Num() > 8) { UBakuMetroApart::Of(this)->Eye = W[8]; }
	FString Folder;
	FParse::Value(FCommandLine::Get(), TEXT("BakuShots="), Folder);
	FTimerHandle Later;
	GetWorld()->GetTimerManager().SetTimer(Later, [File = Folder / W[0] + TEXT(".png")] { FScreenshotRequest::RequestScreenshot(File, false, false); }, Settle, false);
}

void UBakuMetro::Tick(float Delta)
{
	Super::Tick(Delta);
	if (!All) { return; }
	if (Views.Num()) { Look(Delta); }
	FVector Feet = Sees;
	if (const APlayerController* Player = GetWorld()->GetFirstPlayerController()) { FRotator Way; Player->GetPlayerViewPoint(Sees, Way); Feet = Player->GetPawn() ? Player->GetPawn()->GetActorLocation() : Sees; }
	Wait -= Delta;
	if (Wait <= 0.0f) { Wait = 0.2f; Around(); Drive(); Shine(); Apart(); if (Dims < 1.0f) { Dull(); } }
	// Three thousandths of a second for what is coming.
	const double Until = FPlatformTime::Seconds() + 0.003;
	for (const auto& H : Halls) { if (H.Value) { H.Value->Grow(Until); } }
	for (const auto* Squares : { &Tunnels, &Outside }) { for (const auto& T : *Squares) { if (T.Value) { T.Value->Grow(Until); } } }
	// A station in the open is there without going below.
	for (const auto& H : Halls) { if (H.Value && (bUnder || All->Stations[H.Key].bOpen) && All->Stations[H.Key].Far(Sees) < 9000.0) { H.Value->Stairs(All->Stations[H.Key], Clock()); H.Value->Gates(Feet, Delta); } }
}
