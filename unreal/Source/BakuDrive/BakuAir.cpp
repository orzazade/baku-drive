#include "BakuAir.h"
#include "BakuBreak.h"
#include "BakuCrowd.h"
#include "BakuDrive.h"
#include "BakuDrivePawn.h"
#include "BakuEcho.h"
#include "BakuNight.h"
#include "BakuPeople.h"
#include "BakuSounds.h"
#include "Components/AudioComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "Sound/SoundWaveProcedural.h"

namespace { constexpr int32 Rate = 48000; }

const TCHAR* UBakuAir::NameOf(int32 What)
{
	static const TCHAR* Names[Kinds] = { TEXT("aircity"), TEXT("aircitynight"), TEXT("airsea"), TEXT("airwind"), TEXT("airpark"), TEXT("aircrickets"), TEXT("aircrowd"), TEXT("aircafe"), TEXT("airfountain"), TEXT("airunder") };
	return Names[What];
}

UBakuAir::UBakuAir()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UBakuAir::BeginPlay()
{
	Super::BeginPlay();
	for (TActorIterator<ABakuCrowd> It(GetWorld()); It; ++It)
	{
		// The middle of each: some are one shape, some are laid from rings, with the water as a shape of its own.
		const UStaticMesh* Shape = It->Copies->GetStaticMesh();
		if (!Shape || !Shape->GetPathName().Contains(TEXT("/Kits/Fountains/")) || !(Shape->GetName().Contains(TEXT("Fountain")) || Shape->GetName().Contains(TEXT("Jet")) || Shape->GetName().Contains(TEXT("Mid")))) { continue; }
		for (const FInstancedStaticMeshInstanceData& Each : It->Copies->PerInstanceSMData) { Jets.Add(It->Copies->GetComponentTransform().TransformPosition(FVector(Each.Transform.GetOrigin()))); }
	}
	int32 Found = 0;
	for (int32 k = 0; k < Kinds; k++)
	{
		Loops[k].Raw = BakuSounds::Raw(NameOf(k), 0);
		Found += Loops[k].Raw.Num() > Rate;
		// Not all from their first second.
		Loops[k].At = Loops[k].Raw.Num() ? (FMath::Rand() % (Loops[k].Raw.Num() / 2)) : 0;
	}
	UE_LOG(LogBakuDrive, Log, TEXT("Air: %d of %d sounds of the city, %d fountains"), Found, int32(Kinds), Jets.Num());
	if (FApp::IsUnattended() || !Found) { SetComponentTickEnabled(false); return; }
	Wave = NewObject<USoundWaveProcedural>(this);
	Wave->SetSampleRate(Rate);
	Wave->NumChannels = 2; Wave->Duration = INDEFINITELY_LOOPING_DURATION; Wave->SoundGroup = SOUNDGROUP_Default; Wave->bLooping = false;
	BakuSounds::Keep(this, Wave, Player);
}

void UBakuAir::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Player) { Player->Stop(); }
	Super::EndPlay(Reason);
}

bool UBakuAir::IsBridge(const FVector& At, const FCollisionQueryParams& Rule) const
{
	// Under a bridge there is open sky a few steps to the side, in a hall or a tunnel there is not.
	int32 Open = 0;
	for (int32 k = 0; k < 4; k++)
	{
		const FVector Side = At + FVector(FMath::Cos(k * UE_DOUBLE_HALF_PI), FMath::Sin(k * UE_DOUBLE_HALF_PI), 0.0) * 1500.0;
		if (!GetWorld()->LineTraceTestByChannel(FVector(Side.X, Side.Y, At.Z + 20000.0), FVector(Side.X, Side.Y, At.Z + 100.0), ECC_WorldStatic, Rule)) { Open++; }
	}
	return Open >= 2;
}

void UBakuAir::Listen(const FVector& At, bool bInCar, float (&Loud)[Kinds]) const
{
	const ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	const float Dark = UBakuNight::In(GetWorld());
	const float SeaAt = Car->SeaAt();
	FCollisionQueryParams Rule(NAME_None, false, Car);
	for (float& One : Loud) { One = 0.0f; }
	// Under the street or in a hall one hears only that.
	if (Car->IsIndoors(At) && !IsBridge(At, Rule)) { Loud[Under] = 0.8f; Loud[City] = 0.06f; if (bInCar) { Loud[Under] *= 0.5f; } return; }

	// Water is where no ground is above the height of the sea.
	float Shore = 400.0f;
	for (const float Far : { 12.0f, 30.0f, 60.0f, 110.0f, 180.0f })
	{
		for (int32 k = 0; k < 12 && Shore > Far; k++)
		{
			const double Turn = k * UE_DOUBLE_TWO_PI / 12;
			const FVector There(At.X + FMath::Cos(Turn) * Far * 100.0, At.Y + FMath::Sin(Turn) * Far * 100.0, 0.0);
			FHitResult Hit;
			const bool bLand = GetWorld()->LineTraceSingleByChannel(Hit, FVector(There.X, There.Y, At.Z + 20000.0), FVector(There.X, There.Y, SeaAt - 300.0), ECC_WorldStatic, Rule);
			if (!bLand || Hit.ImpactPoint.Z < SeaAt + 5.0) { Shore = Far; }
		}
	}
	Loud[Sea] = Shore < 400.0f ? 0.95f / (1.0f + FMath::Square(Shore / 45.0f)) : 0.0f;

	int32 Trees = 0, Tables = 0;
	Car->GetBreaks()->Around(At, 3500.0, Trees, Tables);
	const float Green = FMath::Clamp((Trees - 5) / 25.0f, 0.0f, 1.0f);
	const float High = FMath::Clamp(float(At.Z - SeaAt) / 100.0f / 130.0f, 0.0f, 1.0f);
	Loud[Park] = Green * (1.0f - Dark) * 0.7f;
	Loud[Crickets] = Green * Dark * 0.55f;
	Loud[Cafe] = FMath::Clamp(Tables / 8.0f, 0.0f, 1.0f) * 0.55f;
	// Baku is the city of winds: never quite still, and strong on the hills and at the water.
	Loud[Wind] = 0.16f + 0.45f * High + 0.25f * Loud[Sea];
	int32 Folk = 0;
	if (const UBakuPeople* People = Car->GetPeople()) { Folk = People->Within(At, 2200.0); }
	Loud[Crowd] = FMath::Clamp((Folk - 3) / 22.0f, 0.0f, 1.0f) * 0.7f;
	double Near = 1e9;
	for (const FVector& Jet : Jets) { Near = FMath::Min(Near, FVector::Dist(Jet, At) / 100.0); }
	Loud[Fountain] = Near < 90.0 ? 0.9f / (1.0f + FMath::Square(float(Near) / 11.0f)) : 0.0f;
	const float Town = 0.55f * (1.0f - 0.45f * Green) * (1.0f - 0.4f * Loud[Sea]);
	Loud[City] = Town * (1.0f - Dark);
	Loud[CityNight] = Town * Dark;
	// Doors and windows are shut.
	if (bInCar) { for (float& One : Loud) { One *= 0.38f; } }
}

void UBakuAir::Fill(TArray<int16>& Out, int32 Count)
{
	TArray<float> Mix;
	Mix.SetNumZeroed(Count * 2);
	// Two seconds from silent to full, so nobody hears a border.
	constexpr float Step = 1.0f / (2.0f * Rate);
	for (FLoop& L : Loops)
	{
		const int64 Long = L.Raw.Num() / 2;
		if (Long < Rate || (L.Loud == 0.0f && L.Wants == 0.0f)) { continue; }
		for (int32 i = 0; i < Count; i++)
		{
			L.Loud += FMath::Clamp(L.Wants - L.Loud, -Step, Step);
			Mix[i * 2] += L.Raw[L.At * 2] * L.Loud;
			Mix[i * 2 + 1] += L.Raw[L.At * 2 + 1] * L.Loud;
			if (++L.At >= Long) { L.At = 0; }
		}
	}
	Out.SetNumUninitialized(Count * 2);
	for (int32 i = 0; i < Count * 2; i++) { Out[i] = int16(FMath::Tanh(Mix[i] / 32768.0f) * 32000.0f); }
}

void UBakuAir::Single()
{
	const float Dark = UBakuNight::In(GetWorld());
	const float S = Loops[Sea].Wants, G = FMath::Max(Loops[Park].Wants, Loops[Crickets].Wants), Shut = bCar ? 0.45f : 1.0f;
	if (Loops[Under].Wants > 0.1f) { return; }
	const float Pick = FMath::FRand();
	if (S > 0.08f && Pick < 0.7f && Dark < 0.5f) { BakuSounds::Play(this, TEXT("gull"), FMath::FRandRange(0.10f, 0.30f) * Shut, FMath::FRandRange(0.94f, 1.06f)); }
	else if (Dark > 0.5f && Pick < 0.5f) { BakuSounds::Play(this, TEXT("dog"), FMath::FRandRange(0.05f, 0.16f) * Shut, FMath::FRandRange(0.9f, 1.05f)); }
	else if (Dark < 0.5f && Pick < 0.25f + G) { BakuSounds::Play(this, TEXT("crow"), FMath::FRandRange(0.06f, 0.20f) * Shut, FMath::FRandRange(0.95f, 1.05f)); }
	else if (Pick > 0.97f) { BakuSounds::Play(this, TEXT("cat"), 0.12f * Shut); }
}

void UBakuAir::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	if (Wave) { BakuSounds::Keep(this, Wave, Player); }
	if (!Wave) { return; }
	if ((Next -= Delta) < 0.0f)
	{
		Next = 0.5f;
		const ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
		bCar = Car->Here() == Car;
		float Loud[Kinds];
		Listen(Car->Here()->GetActorLocation(), bCar, Loud);
		for (int32 k = 0; k < Kinds; k++) { Loops[k].Wants = Loud[k]; }
		// And what the walls give back of the engine.
		const FVector At = Car->Here()->GetActorLocation();
		FCollisionQueryParams Rule(NAME_None, false, Car);
		if (Car->Here() != Car) { Rule.AddIgnoredActor(Car->Here()); }
		const bool bRoof = Car->IsIndoors(At), bBridge = bRoof && IsBridge(At, Rule);
		const float Was = Echo;
		bClosed = bRoof && !bBridge;
		Echo = BakuEcho::Much(GetWorld(), At, Car->Here()->GetActorRightVector(), bClosed, bBridge, Rule);
		if (FMath::Abs(Echo - Was) > 0.15f) { UE_LOG(LogBakuDrive, Log, TEXT("Echo: %.2f%s"), Echo, bClosed ? TEXT(" in a tunnel") : bBridge ? TEXT(" under a bridge") : TEXT("")); }
	}
	BakuEcho::Go(this, Echo, bClosed, Delta);
	if ((Alone -= Delta) < 0.0f) { Alone = FMath::FRandRange(7.0f, 22.0f); Single(); }
	const int32 Pair = 2 * sizeof(int16), Ahead = int32(FMath::Clamp(Delta * 2.5f, 0.09f, 0.25f) * Rate), Have = Wave->GetAvailableAudioByteCount() / Pair;
	if (Have >= Ahead) { return; }
	TArray<int16> Bit;
	Fill(Bit, Ahead - Have);
	Wave->QueueAudio(reinterpret_cast<const uint8*>(Bit.GetData()), Bit.Num() * sizeof(int16));
}
