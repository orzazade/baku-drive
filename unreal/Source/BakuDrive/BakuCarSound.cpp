#include "BakuCarSound.h"
#include "BakuBike.h"
#include "BakuCrashSound.h"
#include "BakuDrivePawn.h"
#include "BakuEcho.h"
#include "BakuDriving.h"
#include "BakuSounds.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/AudioComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Sound/SoundWaveProcedural.h"

float FBakuCarVoice::FLoop::Next(float Pace)
{
	const int32 Length = Sound.Num();
	if (Length < 2) { return 0.0f; }
	At += Pace;
	while (At >= Length) { At -= Length; }
	const int32 From = FMath::Min(int32(At), Length - 1);
	return FMath::Lerp(float(Sound[From]), float(Sound[From + 1 < Length ? From + 1 : 0]), float(At - From)) / 32768.0f;
}

void FBakuCarVoice::Fill(TArray<int16>& Out, int32 Count, float Rpm, float Load, float Skid, float Speed)
{
	// Turns a minute of each recording: a car that stands, then one that drives at a steady speed (`tools/car-sounds.zsh`). Long pieces of real driving, not one of them is
	// played much faster or slower than it was, and nothing is bent to make it louder: that was what made the engine sound like a toy.
	static const float Turned[] = { 948.0f, 1570.0f, 1988.0f, 2506.0f, 2990.0f, 3433.0f, 3897.0f, 4887.0f, 6010.0f };
	static_assert(UE_ARRAY_COUNT(Turned) == Steps);
	if (!bRead)
	{
		bRead = true;
		for (int32 k = 0; k < Steps; k++) { Engines[k].Sound = BakuSounds::Raw(TEXT("motor"), k); }
		for (int32 k = 0; k < 2; k++) { Tyres[k].Sound = BakuSounds::Raw(TEXT("skid"), k); }
	}
	Out.SetNumUninitialized(Count);
	constexpr float Soft = 1.0f / (0.045f * Rate);
	for (int32 i = 0; i < Count; i++)
	{
		RpmNow += (Rpm - RpmNow) * Soft; LoadNow += (Load - LoadNow) * Soft; SkidNow += (Skid - SkidNow) * Soft * 0.8f; SpeedNow += (Speed - SpeedNow) * Soft;
		const float Noise = Dice.FRandRange(-1.0f, 1.0f), Turns = FMath::Clamp((RpmNow - 900.0f) / 6500.0f, 0.0f, 1.0f);
		// The engine of the game turns up to 7,000, the recorded one to 6,000. The two recordings on both sides of this speed, each played at just this speed.
		const float Want = 948.0f + Turns * 5400.0f;
		int32 k = 0;
		while (k < Steps - 2 && Want > Turned[k + 1]) { k++; }
		const float Way = FMath::Clamp(FMath::Loge(Want / Turned[k]) / FMath::Loge(Turned[k + 1] / Turned[k]), 0.0f, 1.0f);
		float Engine = Engines[k].Next(Want / Turned[k]) * FMath::Sqrt(1.0f - Way) + Engines[k + 1].Next(Want / Turned[k + 1]) * FMath::Sqrt(Way);
		// Foot off, it sounds as if behind a door, and softer. The faster it turns, the louder it is.
		Dark += (Engine - Dark) * (0.11f + 0.75f * LoadNow);
		Engine = Dark * (0.55f + 0.75f * LoadNow) * (0.75f + 0.75f * Turns);

		const float Pace = 0.88f + 0.006f * FMath::Min(SpeedNow, 40.0f);
		const float Squeal = Tyres[0].Next(Pace) * (1.0f - 0.6f * SkidNow) + Tyres[1].Next(Pace * 0.97f) * SkidNow;
		Air += (Noise - Air) * (0.02f + 0.0012f * SpeedNow);
		const float Wind = Air * FMath::Square(FMath::Min(SpeedNow, 60.0f) / 60.0f) * 0.9f;
		Out[i] = int16(FMath::Clamp(FMath::Tanh(Engine + Squeal * SkidNow * 0.8f + Wind), -1.0f, 1.0f) * 26000.0f);
	}
}

UBakuCarSound::UBakuCarSound()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
}

void UBakuCarSound::BeginPlay()
{
	Super::BeginPlay();
	// To hear or look at it without driving: -BakuCarWav=<file> writes 14 s, standing, up through the gears, foot off, a drift.
	FString File;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuCarWav="), File))
	{
		FBakuCarVoice Test;
		TArray<int16> All, Bit;
		for (float Time = 0.0f; Time < 14.0f; Time += 0.02f)
		{
			const bool bGas = Time > 2.0f && Time < 9.0f, bSlide = Time > 11.0f && Time < 13.0f;
			const float Gear = FMath::Fmod(Time - 2.0f, 2.3f) / 2.3f;
			Test.Fill(Bit, FBakuCarVoice::Rate / 50, bGas ? 2600.0f + 3600.0f * Gear : bSlide ? 4800.0f : Time < 2.0f ? 950.0f : FMath::Max(950.0f, 5200.0f - 1900.0f * (Time - 9.0f)), bGas ? 1.0f : bSlide ? 0.6f : 0.0f, bSlide ? 1.0f : 0.0f, bGas ? 5.0f * (Time - 2.0f) : Time > 9.0f ? 25.0f : 0.0f);
			All.Append(Bit);
		}
		BakuCrashSound::Save(All, File);
	}
	if (FApp::IsUnattended()) { SetComponentTickEnabled(false); return; }
	Wave = NewObject<USoundWaveProcedural>(this);
	Wave->SetSampleRate(FBakuCarVoice::Rate);
	Wave->NumChannels = 1; Wave->Duration = INDEFINITELY_LOOPING_DURATION; Wave->SoundGroup = SOUNDGROUP_Default; Wave->bLooping = false; BakuEcho::Give(Wave);
	BakuSounds::Keep(this, Wave, Player);
}

void UBakuCarSound::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Player) { Player->Stop(); }
	Super::EndPlay(Reason);
}

void UBakuCarSound::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	if (!Wave) { return; }
	if (BakuSounds::Keep(this, Wave, Player)) { bOn = true; }
	const ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	const UChaosWheeledVehicleMovementComponent* Drive = Car->GetChaosVehicleMovement();
	const UBakuDriving* Hands = Car->GetDriving();
	// The motorcycle has no recording of its own yet, a real parallel twin is missing: it borrows this engine, turned as its own turns.
	const ABakuBike* Bike = Car->Rides() ? Car->GetBike() : nullptr;
	const float Speed = Car->PlayerMoves().Size() / 100.0f;
	const float Across = Bike ? FMath::Clamp(float(FMath::Abs(Bike->Physics().slide) * 4.0 + Bike->Physics().frontSlide * 3.0), 0.0f, 1.0f) : Speed > 4.0f ? FMath::Clamp((FMath::Abs(Hands->Slide) - 7.0f) / 22.0f, 0.0f, 1.0f) : 0.0f;
	// Tyres that work hard are heard before they let go: softly, from a bend that pulls more than 1.2 g on.
	const float Pulls = Bike ? 0.0f : FMath::Abs(FMath::DegreesToRadians(float(Car->GetMesh()->GetPhysicsAngularVelocityInDegrees().Z))) * Speed / 9.81f, Scrub = FMath::Clamp((Pulls - 1.2f) / 2.3f, 0.0f, 1.0f) * 0.22f;
	const float Skid = FMath::Max3(Across, Scrub, Bike ? 0.0f : Hands->Drifting * 0.5f) * FMath::Clamp(Speed / 9.0f, 0.0f, 1.0f);
	// Always a tenth of a second ahead, or two pictures when they come slowly.
	const int32 Ahead = int32(FMath::Clamp(Delta * 2.5f, 0.09f, 0.25f) * FBakuCarVoice::Rate), Have = Wave->GetAvailableAudioByteCount() / sizeof(int16);
	// The engine is off while nobody sits in it. Not down to nothing: Unreal takes that for the end of the sound and stops it for good.
	if (const bool bRuns = Car->IsDriven() || (Bike && Bike->IsRidden()); Player && bRuns != bOn) { bOn = bRuns; Player->AdjustVolume(bRuns ? 0.35f : 0.5f, bRuns ? 1.0f : 0.001f); }
	if (Have >= Ahead) { return; }
	TArray<int16> Bit;
	Voice.Fill(Bit, Ahead - Have, FMath::Clamp(Bike ? float(Bike->Physics().rpm) * 0.76f : Drive->GetEngineRotationSpeed(), 900.0f, 7400.0f), Bike ? (Bike->Physics().shiftTimer > 0.0 ? 0.0f : Bike->GasNow()) : Hands->GasPressed(), Skid, Speed);
	Wave->QueueAudio(reinterpret_cast<const uint8*>(Bit.GetData()), Bit.Num() * sizeof(int16));
}
