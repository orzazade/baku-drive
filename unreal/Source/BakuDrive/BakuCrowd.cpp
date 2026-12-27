#include "BakuCrowd.h"
#include "BakuBreak.h"
#include "BakuDrive.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformFileManager.h"
#include "PhysicsEngine/BodySetup.h"
#include "PhysicsEngine/PhysicsAsset.h"
#include "PhysicsEngine/SkeletalBodySetup.h"

ABakuCrowd::ABakuCrowd()
{
	PrimaryActorTick.bCanEverTick = false;
	Copies = CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Copies"));
	Copies->SetMobility(EComponentMobility::Static);
	Copies->SetCollisionProfileName(UCollisionProfile::NoCollision_ProfileName);
	RootComponent = Copies;
}

int32 ABakuCrowd::Fill(const FString& File, int64 First, int32 Count)
{
	constexpr int32 Numbers = 12;
	TArray<float> Raw;
	Raw.SetNumUninitialized(Count * Numbers);
	const TUniquePtr<IFileHandle> Handle(FPlatformFileManager::Get().GetPlatformFile().OpenRead(*File));
	if (!Handle || !Handle->Seek(First * Numbers * sizeof(float)) || !Handle->Read(reinterpret_cast<uint8*>(Raw.GetData()), Raw.Num() * sizeof(float)))
	{
		UE_LOG(LogBakuDrive, Error, TEXT("Can't read %d copies at %lld from %s"), Count, First, *File);
		return 0;
	}
	TArray<FTransform> Spots;
	Spots.Reserve(Count);
	for (int32 i = 0; i < Count; i++)
	{
		const float* N = &Raw[i * Numbers];
		// Metres with y north become centimetres with y south. Turns are counted the Unreal way already.
		Spots.Emplace(FRotator(N[4], N[3], N[5]), FVector(N[0] * 100.0, -N[1] * 100.0, N[2] * 100.0), FVector(N[6], N[7], N[8]));
	}
	Copies->ClearInstances();
	Copies->SetNumCustomDataFloats(3);
	Copies->AddInstances(Spots, false, false);
	for (int32 i = 0; i < Count; i++) { Copies->SetCustomData(i, MakeArrayView(&Raw[i * Numbers + 9], 3), false); }
	Copies->MarkRenderStateDirty();
	return Copies->GetInstanceCount();
}

void ABakuCrowd::MakeSolid(UStaticMesh* Shape, FVector Size, FVector Middle)
{
	Shape->CreateBodySetup();
	UBodySetup* Body = Shape->GetBodySetup();
	Body->Modify();
	Body->RemoveSimpleCollision();
	FKBoxElem Box(Size.X, Size.Y, Size.Z);
	Box.Center = Middle;
	Body->AggGeom.BoxElems.Add(Box);
	Body->CollisionTraceFlag = CTF_UseSimpleAsComplex;
	Body->InvalidatePhysicsData();
	Body->CreatePhysicsMeshes();
	Shape->MarkPackageDirty();
}

int32 ABakuCrowd::LiftBelly(UPhysicsAsset* Car, float Height)
{
	int32 Moved = 0;
#if WITH_EDITOR
	for (USkeletalBodySetup* Body : Car->SkeletalBodySetups)
	{
		int32 Here = 0;
		for (FKConvexElem& Part : Body->AggGeom.ConvexElems)
		{
			for (FVector& Corner : Part.VertexData) { if (Corner.Z < Height - 0.01) { Corner.Z = Height; Here++; } }
			Part.UpdateElemBox();
		}
		if (!Here) { continue; }
		Body->Modify();
		Body->InvalidatePhysicsData();
		Body->CreatePhysicsMeshes();
		Moved += Here;
	}
	if (Moved) { Car->MarkPackageDirty(); Car->RefreshPhysicsAssetChange(); }
#endif
	return Moved;
}

static TAutoConsoleVariable<float> CVarFar(TEXT("baku.Far"), 1200.0f, TEXT("Metres a copy is seen for each metre of its size, 0 is without end"));

void ABakuCrowd::SetFar(float Factor)
{
	const UStaticMesh* Shape = Copies->GetStaticMesh();
	if (!Shape) { return; }
	const FVector Size = Shape->GetBounds().BoxExtent * 2.0;
	// The two longer sides count: a ledge is long and thin, a window is as high as wide.
	const double Seen = FMath::Sqrt(Size.X * Size.Y * Size.Z / FMath::Max(1.0, Size.GetMin()));
	const double End = Seen * Factor;
	// What would be seen from 4 km on belongs to the view over the city and stays.
	const int32 New = Factor > 0.0f && End < 400000.0 ? int32(FMath::Max(End, 15000.0)) : 0;
	if (New == Copies->InstanceEndCullDistance) { return; }
	Copies->InstanceStartCullDistance = New;
	Copies->InstanceEndCullDistance = New;
	if (Copies->IsRegistered()) { Copies->MarkRenderStateDirty(); }
}

void ABakuCrowd::PreRegisterAllComponents()
{
	Super::PreRegisterAllComponents();
	SetFar(CVarFar.GetValueOnGameThread());
	// What breaks is solid only near the player: UBakuBreak::Near puts the boxes there.
	const UStaticMesh* Shape = Copies->GetStaticMesh();
	if (Shape && GetWorld() && GetWorld()->IsGameWorld() && Copies->IsCollisionEnabled() && UBakuBreak::Breaks(Shape->GetName(), Shape->GetPathName()))
	{
		bNearOnly = true;
		Copies->BodyInstance.SetCollisionEnabled(ECollisionEnabled::NoCollision);
	}
}

void ABakuCrowd::BeginPlay()
{
	Super::BeginPlay();
	// A lamp or a tree between the car and the camera is no reason to jump closer.
	Copies->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
}
