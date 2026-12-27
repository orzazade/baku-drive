#include "BakuKeepTester.h"
#include "AudioDevice.h"
#include "BakuCrash.h"
#include "BakuDrive.h"
#include "BakuDrivePawn.h"
#include "BakuDriving.h"
#include "BakuEpicDrive.h"
#include "BakuSounds.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "Components/AudioComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "HAL/PlatformMisc.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Sound/SoundWaveProcedural.h"
#include "UObject/UObjectIterator.h"

namespace
{
	const FVector Square(0.0, 0.0, 60000.0);
	constexpr int32 Enough = 60;	// more than Unreal plays at once
	const int32 Kinds[] = { 0, 3, 7, 2, 6 };	// 0: as the game begins
}

UBakuKeepTester::UBakuKeepTester()
{
	PrimaryComponentTick.bCanEverTick = true;
	// Before the physics, where the keys are too: a new car while the physics still counts with the old one ends the game.
	PrimaryComponentTick.TickGroup = TG_PrePhysics;
}

void UBakuKeepTester::BeginPlay()
{
	Super::BeginPlay();
	UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
	const auto Put = [&](const FVector& At, const FVector& Big)
	{
		AStaticMeshActor* Block = GetWorld()->SpawnActor<AStaticMeshActor>(At, FRotator::ZeroRotator);
		Block->SetMobility(EComponentMobility::Movable);
		Block->GetStaticMeshComponent()->SetStaticMesh(Cube);
		Block->SetActorScale3D(Big);
	};
	Put(Square, FVector(300.0, 300.0, 1.0));
	Put(Square + FVector(1100.0, 0.0, 200.0), FVector(1.0, 60.0, 6.0));
	// It plays for real, but nobody at the computer has to listen to it.
	if (FAudioDeviceHandle Device = GetWorld()->GetAudioDevice()) { Device->SetTransientPrimaryVolume(0.01f); }
}

void UBakuKeepTester::Set()
{
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	Car->SetActorTransform(FTransform(FRotator(0.0, bLast ? 180.0 : 0.0, 0.0), Square + FVector(0.0, 0.0, 75.0)), false, nullptr, ETeleportType::TeleportPhysics);
	Car->GetMesh()->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
}

int32 UBakuKeepTester::Long() const
{
	int32 Found = 0;
	for (TObjectIterator<UAudioComponent> It; It; ++It)
	{
		Found += It->GetWorld() == GetWorld() && It->Sound && It->Sound->GetDuration() >= INDEFINITELY_LOOPING_DURATION && It->IsPlaying();
	}
	return Found;
}

void UBakuKeepTester::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	Clock += Delta;
	if (Clock < 3.0f) { return; }
	if (bLast)
	{
		// Away from the wall with the gas down, held at 100 km/h: another car in the middle of it goes on in a gear.
		const float Since = Clock - Then;
		Car->DoThrottle(1.0f);
		if (Since < 1.2f) { Car->GetMesh()->SetPhysicsLinearVelocity(FVector(0.0, 0.0, Car->GetVelocity().Z) - FVector(10000.0 / 3.6, 0.0, 0.0)); }
		if (Since > 2.5f && !Gear) { Gear = FMath::Max(Car->GetChaosVehicleMovement()->GetTargetGear(), 1); Gear = FMath::Max(Gear, Car->GetChaosVehicleMovement()->GetCurrentGear()); BakuEpicDrive::Change(Car, 3); }
		if (Gear && Seen.Num() < 15 && Since > 2.5f + 0.1f * (Seen.Num() + 1)) { Seen.Add(Car->GetChaosVehicleMovement()->GetCurrentGear()); }
		if (Seen.Num() == 15)
		{
			FString All;
			int32 None = 0;
			for (const int32 One : Seen) { All += FString::Printf(TEXT(" %d"), One); None += One < 1; }
			Text += FString::Printf(TEXT("another car at 100 km/h with the gas down: gear %d before, then every tenth of a second%s; %.0f km/h\n"), Gear, *All, Car->GetVelocity().Size() * 0.036);
			bGood &= Gear > 1 && Seen.Last() > 1 && None < 9;
			Finish();
		}
		return;
	}
	if (!bHeard)
	{
		// Out to the square at once: where the ground is new, a car is held for a moment.
		if (Bangs == 0) { Had = Long(); Set(); }
		if (Bangs < Enough)
		{
			if (Clock - Then > 0.12f) { Then = Clock; BakuSounds::Play(this, Bangs % 3 == 0 ? TEXT("crash") : Bangs % 3 == 1 ? TEXT("door") : TEXT("lamp"), 1.0f); Bangs++; }
			return;
		}
		if (Clock - Then < 6.0f) { return; }
		bHeard = true;
		FAudioDeviceHandle Device = GetWorld()->GetAudioDevice();
		const int32 Now = Long(), Busy = Device ? Device->GetNumActiveSources() : -1;
		Text += FString::Printf(TEXT("%d short sounds one after the other: before them %d long ones played, 6 s after them %d; %d of %d places for sounds still taken\n"), BakuSounds::Played, Had, Now, Busy, Device ? Device->GetMaxSources() : 0);
		bGood &= BakuSounds::Played >= Enough && Had >= 2 && Now == Had && Busy >= Now && Busy <= Now + 4;
		Then = -100.0f;
	}
	const FVector Here = Car->GetActorLocation();
	// With the gas down, or a car that stood for a while sleeps on, and held at its speed until it is a car's length away.
	Car->DoThrottle(Turn >= 0 && Clock - Then < 1.5f && Here.X < 450.0 ? 1.0f : 0.0f);
	if (Turn >= 0 && Clock - Then < 1.5f && Here.X < 450.0) { Car->GetMesh()->SetPhysicsLinearVelocity(FVector(6000.0 / 3.6, 0.0, FMath::Min(Car->GetVelocity().Z, 0.0))); }
	if (Clock - Then < 4.0f) { return; }
	const int32 Count = Car->GetCrash()->Count;
	if (Turn >= 0)
	{
		Text += FString::Printf(TEXT("%s: into a wall at 60 km/h, felt %d times, it stands %.1f m before it, %.1f m high\n"), Kinds[Turn] ? *FString::Printf(TEXT("after a change to car %d"), Kinds[Turn]) : TEXT("as the game begins"), Count - Felt, (1050.0 - Here.X) / 100.0, (Here.Z - Square.Z) / 100.0);
		bGood &= Count > Felt;
	}
	if (++Turn >= int32(UE_ARRAY_COUNT(Kinds))) { Turn--; bLast = true; Then = Clock; Set(); return; }
	if (Kinds[Turn]) { BakuEpicDrive::Change(Car, Kinds[Turn]); }
	Set();
	Felt = Car->GetCrash()->Count;
	Then = Clock;
}

void UBakuKeepTester::Finish()
{
	Text += bGood ? TEXT("KEEP OK\n") : TEXT("KEEP FAILED\n");
	UE_LOG(LogBakuDrive, Display, TEXT("%s"), *Text);
	FString File;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuReport="), File)) { FFileHelper::SaveStringToFile(Text, *File); }
	FPlatformMisc::RequestExit(false);
	SetComponentTickEnabled(false);
}
