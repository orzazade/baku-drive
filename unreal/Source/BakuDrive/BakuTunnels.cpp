#include "BakuTunnels.h"

#include "BakuCrowd.h"
#include "BakuDrive.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"

namespace
{
	constexpr double Square = 6000.0;	// one square of the list, and how far a light may be
	constexpr double Apart = 900.0;	// from one real light to the next
	constexpr int32 Most = 10;
	FIntPoint SquareOf(const FVector& At) { return FIntPoint(FMath::FloorToInt32(At.X / Square), FMath::FloorToInt32(At.Y / Square)); }
}

UBakuTunnels::UBakuTunnels()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickInterval = 0.15f;
}

void UBakuTunnels::BeginPlay()
{
	Super::BeginPlay();
	int32 All = 0;
	for (TActorIterator<ABakuCrowd> It(GetWorld()); It; ++It)
	{
		const UStaticMesh* Shape = It->Copies->GetStaticMesh();
		if (!Shape || !Shape->GetPathName().Contains(TEXT("/Kits/Tunnels/")) || !Shape->GetName().StartsWith(TEXT("Lamps"))) { continue; }
		const FTransform Where = It->Copies->GetComponentTransform();
		const TArray<float>& Paint = It->Copies->PerInstanceSMCustomData;
		const TArray<FInstancedStaticMeshInstanceData>& Each = It->Copies->PerInstanceSMData;
		for (int32 i = 0; i < Each.Num(); i++)
		{
			const FVector At = Where.TransformPosition(FVector(Each[i].Transform.GetOrigin()));
			const FLinearColor Colour = Paint.IsValidIndex(i * 3 + 2) ? FLinearColor(Paint[i * 3], Paint[i * 3 + 1], Paint[i * 3 + 2]) : FLinearColor::White;
			Lamps.FindOrAdd(SquareOf(At)).Add({ FVector3f(At), Colour.ToFColor(true) });
			All++;
		}
	}
	UE_LOG(LogBakuDrive, Log, TEXT("Tunnels: %d lamps"), All);
	if (!All) { SetComponentTickEnabled(false); return; }
	for (int32 i = 0; i < Most; i++)
	{
		UPointLightComponent* Light = NewObject<UPointLightComponent>(GetOwner());
		Light->SetMobility(EComponentMobility::Movable);
		Light->SetUsingAbsoluteLocation(true);
		Light->SetIntensityUnits(ELightUnits::Candelas);
		Light->SetIntensity(34.0f);
		Light->SetAttenuationRadius(1500.0f);
		Light->SetSourceRadius(20.0f);
		Light->SetSpecularScale(0.5f);
		Light->SetCastShadows(false);
		Light->SetVisibility(false);
		Light->SetupAttachment(GetOwner()->GetRootComponent());
		Light->RegisterComponent();
		Lights.Add(Light);
	}
	Held.Init(FVector3f::ZeroVector, Most);
}

void UBakuTunnels::TickComponent(float DeltaSeconds, ELevelTick Kind, FActorComponentTickFunction* Function)
{
	Super::TickComponent(DeltaSeconds, Kind, Function);
	// Where one looks from, and a little ahead: what lies behind the car is seen less.
	FVector Eye;
	FRotator Look;
	const APawn* Pawn = Cast<APawn>(GetOwner());
	if (const APlayerController* Player = Pawn ? Cast<APlayerController>(Pawn->GetController()) : nullptr) { Player->GetPlayerViewPoint(Eye, Look); }
	else { Eye = GetOwner()->GetActorLocation(); Look = GetOwner()->GetActorRotation(); }
	const FVector From = Eye + Look.Vector().GetSafeNormal2D() * 1800.0;
	TArray<TPair<double, const FLamp*>> Near;
	const FIntPoint Mid = SquareOf(From);
	for (int32 x = -1; x <= 1; x++) { for (int32 y = -1; y <= 1; y++)
	{
		if (const TArray<FLamp>* Here = Lamps.Find(Mid + FIntPoint(x, y))) { for (const FLamp& Lamp : *Here)
		{
			const double Far = FVector::DistSquared(FVector(Lamp.At), From);
			if (Far < Square * Square) { Near.Add({ Far, &Lamp }); }
		} }
	} }
	Near.Sort([](const TPair<double, const FLamp*>& A, const TPair<double, const FLamp*>& B) { return A.Key < B.Key; });
	// One that already has a light keeps it, as long as it is among the nearest.
	TArray<const FLamp*> Chosen;
	for (int32 Pass = 0; Pass < 2; Pass++) { for (const auto& One : Near)
	{
		if (Chosen.Num() >= Most) { break; }
		const bool bHeld = Held.Contains(One.Value->At);
		if (Pass == 0 && !bHeld) { continue; }
		if (Pass == 0 && One.Key > FMath::Square(Square * 0.85)) { continue; }
		if (!Chosen.ContainsByPredicate([&](const FLamp* Other) { return FVector3f::DistSquared(Other->At, One.Value->At) < Apart * Apart; })) { Chosen.Add(One.Value); }
	} }
	TArray<const FLamp*> New = Chosen.FilterByPredicate([&](const FLamp* Lamp) { return !Held.Contains(Lamp->At); });
	for (int32 i = 0; i < Lights.Num(); i++)
	{
		if (Chosen.ContainsByPredicate([&](const FLamp* Lamp) { return Lamp->At == Held[i]; })) { continue; }
		if (New.IsEmpty()) { Lights[i]->SetVisibility(false); Held[i] = FVector3f::ZeroVector; continue; }
		const FLamp* Lamp = New.Pop();
		Held[i] = Lamp->At;
		Lights[i]->SetWorldLocation(FVector(Lamp->At) - FVector(0.0, 0.0, 45.0));
		Lights[i]->SetLightColor(Lamp->Colour);
		Lights[i]->SetVisibility(true);
	}
}
