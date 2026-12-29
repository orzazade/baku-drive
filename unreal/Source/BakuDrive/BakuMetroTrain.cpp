#include "BakuMetroTrain.h"
#include "BakuDrive.h"
#include "BakuMetro.h"
#include "BakuMetroApart.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/CommandLine.h"

namespace
{
	constexpr double HalfWide = 134.0, HalfLong = 1002.0;
}

ABakuMetroTrain::ABakuMetroTrain()
{
	PrimaryActorTick.bCanEverTick = true;
	// Before everybody who walks: Unreal then carries them along in the same picture.
	PrimaryActorTick.TickGroup = TG_PrePhysics;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	RootComponent->SetMobility(EComponentMobility::Movable);
}

const FBakuMetroData::FCar& ABakuMetroTrain::CarKind(int32 Car) const { return Data->CarKind(Car); }
FTransform ABakuMetroTrain::CarPlace(int32 Car) const { return Bodies.IsValidIndex(Car) ? Bodies[Car]->GetComponentTransform() : FTransform::Identity; }

void ABakuMetroTrain::Be(const TSharedPtr<const FBakuMetroData>& All, int32 Service, int32 Train)
{
	Data = All;
	Which = Service;
	Number = Train;
	UE_LOG(LogBakuDrive, Log, TEXT("Metro: train %d of %s is seen"), Train, *All->Services[Service].Name);
	const auto Make = [&]<class T>(T*, const TCHAR* Shape, USceneComponent* On, bool bTouch) -> T*
	{
		UStaticMesh* Mesh = UBakuMetro::Shape(FName(Shape));
		if (!Mesh) { return nullptr; }
		T* Part = NewObject<T>(this);
		Part->SetMobility(EComponentMobility::Movable);
		Part->SetStaticMesh(Mesh);
		Part->SetCollisionProfileName(bTouch ? TEXT("BlockAllDynamic") : TEXT("NoCollision"));
		if (bTouch) { UBakuMetroApart::Mark(Part); }
		Part->SetCanEverAffectNavigation(false);
		Part->SetupAttachment(On);
		Part->RegisterComponent();
		return Part;
	};
	if (UMaterialInterface* Paint = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Metro/Paint/M_MetroSign.M_MetroSign"))) { NextSign = UMaterialInstanceDynamic::Create(Paint, this); FrontSign = UMaterialInstanceDynamic::Create(Paint, this); for (auto* Sign : { NextSign.Get(), FrontSign.Get() }) { Sign->SetScalarParameterValue(TEXT("Glow"), 9.0f); } }
	for (int32 k = 0; k < Cars; k++)
	{
		const bool bHead = k == 0 || k == Cars - 1;
		const TCHAR* Name = bHead ? TEXT("HeadCar") : TEXT("MiddleCar");
		UStaticMeshComponent* Body = Make(static_cast<UStaticMeshComponent*>(nullptr), Name, RootComponent, true);
		if (!Body) { continue; }
		Body->SetUsingAbsoluteLocation(true);
		Body->SetUsingAbsoluteRotation(true);
		Bodies.Add(Body);
		Make(static_cast<UStaticMeshComponent*>(nullptr), *(FString(Name) + TEXT("Glass")), Body, false);
		if (UStaticMeshComponent* Sign = Make(static_cast<UStaticMeshComponent*>(nullptr), *(FString(Name) + TEXT("Next")), Body, false)) { Sign->SetMaterial(0, NextSign); }
		if (UStaticMeshComponent* Sign = bHead ? Make(static_cast<UStaticMeshComponent*>(nullptr), TEXT("HeadCarFront"), Body, false) : nullptr) { Sign->SetMaterial(0, FrontSign); }
		const FBakuMetroData::FCar& Car = CarKind(k);
		for (const TCHAR* Leaf : { TEXT("DoorLeft"), TEXT("DoorRight") })
		{
			for (const TCHAR* Skin : { TEXT(""), TEXT("Glass") })
			{
				UInstancedStaticMeshComponent* Leaves = Make(static_cast<UInstancedStaticMeshComponent*>(nullptr), *(FString(Leaf) + Skin), Body, !*Skin);
				if (Leaves) { for (const auto& L : Car.Leaves) { if (L.bRight == (FCString::Strcmp(Leaf, TEXT("DoorRight")) == 0)) { Leaves->AddInstance(L.Shut); } } }
				Doors.Add(Leaves);
			}
		}
		if (UInstancedStaticMeshComponent* Frames = Make(static_cast<UInstancedStaticMeshComponent*>(nullptr), TEXT("Bogie"), Body, false)) { for (const FTransform& At : Car.Bogies) { Frames->AddInstance(At); } }
		UInstancedStaticMeshComponent* Wheels = Make(static_cast<UInstancedStaticMeshComponent*>(nullptr), TEXT("Wheels"), Body, false);
		if (Wheels) { for (const FTransform& At : Car.Wheels) { Wheels->AddInstance(At); } }
		Under.Add(Wheels);
	}
	Place();
}

/** The next station while it runs, this one while it stands, and on the nose where it goes. */
void ABakuMetroTrain::Say()
{
	const auto& Service = Data->Services[Which];
	const int32 Next = Service.Next(When.Time);
	const bool bStands = When.Time >= Service.Stops[Next].Arrive;
	const int32 Now = Next * 2 + bStands;
	if (Now == Says || !NextSign || !FrontSign) { return; }
	Says = Now;
	// The end of the line: the last stop before it turns back.
	int32 End = Next;
	for (int32 i = 1; i < Service.Stops.Num(); i++) { const int32 Then = (Next + i) % Service.Stops.Num(); if (Service.Stops[Then].Way != Service.Stops[Next].Way) { break; } End = Then; }
	// The picture of tools/metro_signs.py.
	constexpr double Wide[] = { 720.0, 720.0, 512.0 }, All = 1952.0;
	const auto Show = [&](UMaterialInstanceDynamic* Sign, int32 Column, int32 Station)
	{
		const double Rows = Data->Stations.Num();
		Sign->SetVectorParameterValue(TEXT("At"), FLinearColor(Column * Wide[0] / All, Station / Rows, 0.0f));
		Sign->SetVectorParameterValue(TEXT("Size"), FLinearColor(Wide[Column] / All, 1.0 / Rows, 0.0f));
	};
	Show(NextSign, bStands ? 1 : 0, Service.Stops[Next].Station);
	Show(FrontSign, 2, Service.Stops[End].Station);
}

double ABakuMetroTrain::OpenSide(int32 Car) const { return FBakuMetroData::Side(bLeft, When.Way, Car); }

int32 ABakuMetroTrain::CarAt(const FVector& At) const
{
	for (int32 k = 0; k < Bodies.Num(); k++)
	{
		const FVector In = Bodies[k]->GetComponentTransform().InverseTransformPosition(At);
		if (FMath::Abs(In.X) < HalfLong + 30.0 && FMath::Abs(In.Y) < HalfWide && In.Z > 60.0 && In.Z < 360.0) { return k; }
	}
	return -1;
}

void ABakuMetroTrain::Place()
{
	const UBakuMetro* Metro = UBakuMetro::Of(this);
	if (!Metro || Bodies.Num() != Cars) { return; }
	const FBakuMetroData::FService& Service = Data->Services[Which];
	const double NoseWas = When.Nose;
	const int32 WayWas = When.Way;
	When = Service.When(Number, Metro->Clock());
	if (When.Way == WayWas) { Rolled += When.Nose - NoseWas; }
	for (int32 k = 0; k < Cars; k++) { const FTransform At = Data->CarPlace(Service, When.Way, When.Nose, k); Bodies[k]->SetWorldLocationAndRotation(At.GetLocation(), At.GetRotation()); }
	SetActorLocation(Bodies[Cars / 2]->GetComponentLocation());
	Say();
	// The doors of the stop it stands at.
	Opened = 0.0;
	static const bool bSpoilt = FCString::Stristr(FCommandLine::Get(), TEXT("BakuMetroSpoil=doors")) != nullptr;	// to see the test fail
	if (bSpoilt) { return; }
	for (const FBakuMetroData::FStop& Stop : Service.Stops)
	{
		if (When.Time < Stop.Open || When.Time > Stop.Shut + Stop.Move) { continue; }
		bLeft = Stop.bLeft == (Stop.Way == When.Way);
		Opened = FMath::Clamp(FMath::Min((When.Time - Stop.Open) / Stop.Move, (Stop.Shut + Stop.Move - When.Time) / Stop.Move), 0.0, 1.0);
	}
}

void ABakuMetroTrain::MoveDoors()
{
	if (FMath::IsNearlyEqual(Opened, Shown, 1.0e-4)) { return; }
	Shown = Opened;
	// First a hand's breadth out of the wall, then along it.
	const double Out = FMath::SmoothStep(0.0, 0.2, Opened), Along = FMath::SmoothStep(0.15, 1.0, Opened);
	for (int32 k = 0; k < Cars; k++)
	{
		const double Side = OpenSide(k);
		for (int32 Kind = 0; Kind < 4; Kind++)
		{
			UInstancedStaticMeshComponent* Leaves = Doors[k * 4 + Kind];
			if (!Leaves) { continue; }
			TArray<FTransform> All;
			for (const auto& L : CarKind(k).Leaves)
			{
				if (L.bRight != (Kind >= 2)) { continue; }
				FTransform At = L.Shut;
				// In a car the left is minus y for Unreal.
				if (-At.GetLocation().Y * Side > 0.0) { At.AddToTranslation(L.Out * Out + L.Slide * Along); }
				All.Add(At);
			}
			Leaves->BatchUpdateInstancesTransforms(0, All, false, true, true);
		}
	}
}

void ABakuMetroTrain::Tick(float Delta)
{
	Super::Tick(Delta);
	if (!Data) { return; }
	Place();
	MoveDoors();
	const UBakuMetro* Metro = UBakuMetro::Of(this);
	if (!Metro) { return; }
	const FVector Eye = Metro->Eye();
	// Wheels are seen turning from the platform, not from farther.
	if (When.Speed > 0.01 && FVector::DistSquared(Eye, GetActorLocation()) < FMath::Square(9000.0))
	{
		const double Round = FMath::RadiansToDegrees(Rolled / 0.43);
		for (int32 k = 0; k < Under.Num(); k++) { if (UInstancedStaticMeshComponent* Wheels = Under[k])
		{
			TArray<FTransform> All;
			const double Way = (k != Cars - 1) ? -1.0 : 1.0;
			for (const FTransform& At : CarKind(k).Wheels) { All.Add(FTransform(FRotator(FMath::Fmod(Round * Way * (When.Way == 0 ? 1.0 : -1.0), 360.0), 0.0, 0.0), At.GetLocation())); }
			Wheels->BatchUpdateInstancesTransforms(0, All, false, true, true);
		} }
	}
	// The lamps of a car are pictures that shine. Real light falls only in the car one is in, and from its doors.
	const int32 Mine = CarAt(Eye);
	if (Mine >= 0 && Lights.IsEmpty())
	{
		for (int32 i = 0; i < 5; i++)
		{
			UPointLightComponent* Light = NewObject<UPointLightComponent>(this);
			Light->SetMobility(EComponentMobility::Movable);
			Light->SetIntensityUnits(ELightUnits::Lumens);
			Light->SetUseTemperature(true);
			Light->SetTemperature(5000.0f);
			Light->SetAttenuationRadius(650.0f);
			Light->SetSourceLength(300.0f);
			Light->SetCastShadows(false);
			Light->SetupAttachment(RootComponent);
			Light->RegisterComponent();
			Lights.Add(Light);
		}
	}
	for (int32 i = 0; i < Lights.Num(); i++)
	{
		Lights[i]->SetVisibility(Mine >= 0);
		if (const UBakuMetroApart* Eyes = UBakuMetroApart::Of(this)) { Lights[i]->SetIntensity(4200.0f * Eyes->Burn() * Metro->Dimmed()); }
		if (Mine >= 0) { Lights[i]->AttachToComponent(Bodies[Mine], FAttachmentTransformRules::KeepRelativeTransform); Lights[i]->SetRelativeLocation(FVector((i - 2) * 390.0, 0.0, 305.0)); }
	}
}
