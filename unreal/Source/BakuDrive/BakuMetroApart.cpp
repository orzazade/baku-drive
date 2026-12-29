#include "BakuMetroApart.h"
#include "BakuDrive.h"
#include "BakuLight.h"
#include "BakuMetro.h"
#include "BakuMetroTrain.h"
#include "Components/CapsuleComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/CollisionProfile.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/SkyLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Character.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "Misc/CommandLine.h"
#include "SceneView.h"
#include "SceneViewExtension.h"
#include "UObject/UObjectHash.h"

/** Leaves the city out of the picture. Nothing in the world changes, so there is nothing to put back. */
class FBakuMetroSight : public FWorldSceneViewExtension
{
public:

	FBakuMetroSight(const FAutoRegister& Register, UWorld* World, UBakuMetroApart* Of) : FWorldSceneViewExtension(Register, World), Apart(Of) {}
	virtual void SetupViewFamily(FSceneViewFamily&) override {}
	virtual void BeginRenderViewFamily(FSceneViewFamily&) override {}
	virtual void SetupView(FSceneViewFamily&, FSceneView& View) override
	{
		if (!Apart.IsValid()) { return; }
		FPostProcessSettings& Eye = View.FinalPostProcessSettings;
		if (!Apart->Hides())
		{
			// Up again: the eye of the street is there at once, not over seconds.
			if (FPlatformTime::Seconds() - Left < 0.5) { Eye.AutoExposureSpeedUp = Eye.AutoExposureSpeedDown = 100.0f; }
			return;
		}
		Left = FPlatformTime::Seconds();
		// The eye of the street is made for the sun, the lamps below would burn out in it. Here it is one and the same by day and by night.
		static const FString Word = [] { FString One; FParse::Value(FCommandLine::Get(), TEXT("BakuMetroEye="), One); return One; }();	// for tests: a number, or off
		const FString& Said = Apart->Eye.IsEmpty() ? Word : Apart->Eye;
		const TOptional<float> Sees = Said == TEXT("off") ? TOptional<float>() : TOptional<float>(Said.IsEmpty() ? Bright : FCString::Atof(*Said));
		if (Sees.IsSet())
		{
			Eye.AutoExposureMethod = AEM_Manual;
			Eye.AutoExposureApplyPhysicalCameraExposure = false;
			Eye.AutoExposureBias = Sees.GetValue();
			Eye.AutoExposureBiasCurve = nullptr;
			// The light of the street lamps at night is painted over the picture, below there is none.
			View.FinalPostProcessSettings.BlendableManager = FBlendableManager();
		}
		TSet<FPrimitiveComponentId> Only;
		Apart->Shown(Only);
		View.ShowOnlyPrimitives = MoveTemp(Only);
	}

private:

	static constexpr float Bright = -5.0f;	// steps of light, chosen out of four on pictures of five places: white walls keep their shape, the tunnels stay dark
	TWeakObjectPtr<UBakuMetroApart> Apart;
	double Left = -10.0;
};

UBakuMetroApart* UBakuMetroApart::Of(const UObject* Who) { const UWorld* World = Who ? Who->GetWorld() : nullptr; return World ? World->GetSubsystem<UBakuMetroApart>() : nullptr; }

void UBakuMetroApart::Initialize(FSubsystemCollectionBase& All)
{
	Super::Initialize(All);
	Sight = FSceneViewExtensions::NewExtension<FBakuMetroSight>(GetWorld(), this);
}

/** For tests, -BakuMetroCityEye: sun, sky and eye of the city on the empty map, as tools/unreal_city.py puts them there. */
void UBakuMetroApart::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	if (!FParse::Param(FCommandLine::Get(), TEXT("BakuMetroCityEye"))) { return; }
	World.SpawnActor<ADirectionalLight>()->GetRootComponent()->SetMobility(EComponentMobility::Movable);
	World.SpawnActor<ASkyLight>()->GetRootComponent()->SetMobility(EComponentMobility::Movable);
	APostProcessVolume* Volume = World.SpawnActor<APostProcessVolume>();
	Volume->bUnbound = true;
	FPostProcessSettings& Set = Volume->Settings;
	Set.bOverride_AutoExposureMinBrightness = Set.bOverride_AutoExposureMaxBrightness = Set.bOverride_AutoExposureBias = true;
	Set.AutoExposureMinBrightness = 1.0f;
	Set.AutoExposureMaxBrightness = 2.0f;
	Set.AutoExposureBias = 1.0f;
	if (UBakuLight* Light = World.GetSubsystem<UBakuLight>()) { Light->OnWorldBeginPlay(World); }
}

void UBakuMetroApart::Deinitialize()
{
	Eyes(false);
	Sight.Reset();
	Super::Deinitialize();
}

ECollisionChannel UBakuMetroApart::Looks()
{
	static const bool bKnown = []
	{
		const bool bIs = UCollisionProfile::Get()->ReturnChannelNameFromContainerIndex(ECC_GameTraceChannel3) == TEXT("MetroCamera");
		if (!bIs) { UE_LOG(LogBakuDrive, Warning, TEXT("Metro: DefaultEngine.ini of this app is older than its code, the camera below looks with the channel of the vaults")); }
		return bIs;
	}();
	return bKnown ? ECC_GameTraceChannel3 : ECC_GameTraceChannel1;
}

void UBakuMetroApart::Mark(UPrimitiveComponent* Part)
{
	Part->SetCollisionObjectType(Piece);
	Part->SetCollisionResponseToChannel(Looks(), ECR_Block);
}

FCollisionResponseParams UBakuMetroApart::Meets(const UObject* Who)
{
	const UBakuMetroApart* Apart = Of(Who);
	if (!Apart || !Apart->bApart) { return FCollisionResponseParams::DefaultResponseParam; }
	FCollisionResponseParams Only(ECR_Ignore);
	Only.CollisionResponse.SetResponse(Piece, ECR_Block);
	return Only;
}

float UBakuMetroApart::Burn() const
{
	static const float Open = [] { float One = 0.1f; FParse::Value(FCommandLine::Get(), TEXT("BakuMetroBurn="), One); return One; }();	// for tests: another share
	return Hides() ? 1.0f : Open;
}

bool UBakuMetroApart::IsOurs(const AActor* Thing) { return Thing && (Thing->IsA<ABakuMetroPlace>() || Thing->IsA<ABakuMetroTrain>()); }

void UBakuMetroApart::Keep(bool bBelow, bool bSky)
{
	const bool bHid = Hides();
	bApart = bBelow;
	bAir = bSky;
	const APlayerController* Hand = GetWorld()->GetFirstPlayerController();
	Body(bBelow && Hand ? Cast<ACharacter>(Hand->GetPawn()) : nullptr);
	Eyes(bBelow);
	if (Hides() != bHid) { Day(!Hides()); }
}

/** His capsule meets the pieces of the metro and nothing else. */
void UBakuMetroApart::Body(ACharacter* Who)
{
	if (Whose.Get() == Who) { return; }
	if (Whose.IsValid()) { Whose->GetCapsuleComponent()->SetCollisionResponseToChannels(Was); }
	Whose = Who;
	static const bool bSpoiled = [] { FString Spoil; return FParse::Value(FCommandLine::Get(), TEXT("BakuMetroSpoil="), Spoil) && Spoil == TEXT("city"); }();
	if (!Who || bSpoiled) { return; }
	UCapsuleComponent* Capsule = Who->GetCapsuleComponent();
	Was = Capsule->GetCollisionResponseToChannels();
	FCollisionResponseContainer Only(ECR_Ignore);
	Only.SetResponse(Piece, ECR_Block);
	Capsule->SetCollisionResponseToChannels(Only);
}

/** The camera is Epic's and asks the world by itself, with a channel that stands in its parts. Those are changed, and put back. */
void UBakuMetroApart::Eyes(bool bBelow)
{
	if (!bBelow)
	{
		for (const FNode& One : Nodes) { if (One.What.IsValid()) { *One.Where = One.Had; } }
		Nodes.Reset();
		return;
	}
	const auto Change = [this](UObject* What, uint8* Where)
	{
		if (*Where == Looks()) { return; }
		Nodes.Add({ What, Where, *Where });
		*Where = Looks();
	};
	for (const TPair<const TCHAR*, const TCHAR*>& Kind : { TPair<const TCHAR*, const TCHAR*>(TEXT("/Script/GameplayCameras.CollisionPushCameraNode"), TEXT("CollisionChannel")), TPair<const TCHAR*, const TCHAR*>(TEXT("/Script/GameplayCameras.OcclusionMaterialCameraNode"), TEXT("OcclusionChannel")) })
	{
		const UClass* Class = FindObject<UClass>(nullptr, Kind.Key);
		const FProperty* Channel = Class ? Class->FindPropertyByName(Kind.Value) : nullptr;
		if (!Channel || Channel->GetSize() != 1) { continue; }
		TArray<UObject*> Found;
		GetObjectsOfClass(Class, Found, true, RF_ClassDefaultObject);
		for (UObject* One : Found) { Change(One, Channel->ContainerPtrToValuePtr<uint8>(One)); }
	}
	if (Whose.IsValid())
	{
		TInlineComponentArray<USpringArmComponent*> Arms(Whose.Get());
		for (USpringArmComponent* Arm : Arms) { Change(Arm, reinterpret_cast<uint8*>(&Arm->ProbeChannel)); }
	}
}

/** With the city out of the picture its shadows are gone too: the sun would shine into the tunnels. */
void UBakuMetroApart::Day(bool bOn)
{
	if (bOn)
	{
		for (const auto& One : Darkened) { if (One.IsValid()) { One->SetActorHiddenInGame(false); } }
		Darkened.Reset();
		return;
	}
	const auto Off = [this](AActor* One) { if (!One->IsHidden()) { One->SetActorHiddenInGame(true); Darkened.Add(One); } };
	for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It) { Off(*It); }
	for (TActorIterator<ASkyLight> It(GetWorld()); It; ++It) { Off(*It); }
	for (TActorIterator<AExponentialHeightFog> It(GetWorld()); It; ++It) { Off(*It); }
}

void UBakuMetroApart::Shown(TSet<FPrimitiveComponentId>& Out) const
{
	const auto Take = [&Out](const AActor* One) { One->ForEachComponent<UPrimitiveComponent>(false, [&Out](const UPrimitiveComponent* Part) { if (Part->IsRegistered()) { Out.Add(Part->GetPrimitiveSceneId()); } }); };
	for (TActorIterator<ABakuMetroPlace> It(GetWorld()); It; ++It) { Take(*It); }
	for (TActorIterator<ABakuMetroTrain> It(GetWorld()); It; ++It) { Take(*It); }
	for (const auto& One : Guests) { if (One.IsValid() && One->IsRegistered()) { Out.Add(One->GetPrimitiveSceneId()); } }
	if (!Whose.IsValid()) { return; }
	Take(Whose.Get());
	TArray<AActor*> Carried;
	Whose->GetAttachedActors(Carried, true, true);
	for (const AActor* One : Carried) { Take(One); }
}

void UBakuMetroApart::Block(const FTransform& Where)
{
	AStaticMeshActor* Wall = GetWorld()->SpawnActorDeferred<AStaticMeshActor>(AStaticMeshActor::StaticClass(), FTransform::Identity);
	Wall->SetMobility(EComponentMobility::Movable);
	Wall->GetStaticMeshComponent()->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")));
	Wall->GetStaticMeshComponent()->SetCollisionProfileName(TEXT("BlockAll"));
	Wall->FinishSpawning(Where);
}

void UBakuMetroApart::Blocks(const TArray<FTransform>& Where)
{
	AActor* Holder = GetWorld()->SpawnActor<AActor>();
	UInstancedStaticMeshComponent* All = NewObject<UInstancedStaticMeshComponent>(Holder);
	All->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")));
	All->SetCollisionProfileName(TEXT("BlockAll"));
	Holder->SetRootComponent(All);
	All->AddInstances(Where, false, true);
	All->RegisterComponent();
}

void UBakuMetroApart::Walls(int32 Station)
{
	const auto& S = UBakuMetro::Of(this)->Data()->Stations[Station];
	FBox Box(ForceInit);
	for (const auto& One : S.Pieces) { Box += One.Where.GetLocation(); }
	int32 Made = 0;
	for (double X = Box.Min.X + 300.0; X < Box.Max.X; X += 700.0, Made++)
	{
		Block(FTransform(S.Frame.GetRotation(), S.Frame.TransformPosition(FVector(X, 0.0, Box.GetCenter().Z)), FVector(0.3, 60.0, Box.GetSize().Z / 100.0 + 20.0)));
	}
	UE_LOG(LogBakuDrive, Display, TEXT("Metro: %d walls go through %s"), Made, *S.Name);
}
