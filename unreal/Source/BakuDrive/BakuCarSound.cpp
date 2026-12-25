#include "BakuCarSound.h"
#include "BakuCrashSound.h"
#include "BakuDrivePawn.h"
#include "BakuDriving.h"
#include "BakuSounds.h"
#include "ChaosWheeledVehicleMovementComponent.h"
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
	// The note each recording has by itself, in Hz (measured). The first is a V8 that stands, the others are for driving.
	static const float Note[6] = { 63.0f, 60.0f, 64.5f, 69.8f, 72.9f, 76.2f };
	if (!bRead)
	{
		bRead = true;
		for (int32 k = 0; k < 6; k++) { Engines[k].Sound = BakuSounds::Raw(TEXT("engine"), k); }
		for (int32 k = 0; k < 2; k++) { Tyres[k].Sound = BakuSounds::Raw(TEXT("skid"), k); }
	}
	Out.SetNumUninitialized(Count);
	constexpr float Soft = 1.0f / (0.045f * Rate);
	for (int32 i = 0; i < Count; i++)
	{
		RpmNow += (Rpm - RpmNow) * Soft; LoadNow += (Load - LoadNow) * Soft; SkidNow += (Skid - SkidNow) * Soft * 0.8f; SpeedNow += (Speed - SpeedNow) * Soft;
		const float Noise = Dice.FRandRange(-1.0f, 1.0f), Turns = FMath::Clamp((RpmNow - 900.0f) / 6100.0f, 0.0f, 1.0f);
		// The two recordings nearest to this speed of the engine, both on the same note. All six go on turning, so that none jumps when its turn comes.
		const float Want = 63.0f * FMath::Pow(FMath::Max(RpmNow, 500.0f) / 950.0f, 0.72f), Place = Turns < 0.067f ? Turns / 0.067f : 1.0f + (Turns - 0.067f) / 0.933f * 4.0f;
		float Engine = 0.0f;
		for (int32 k = 0; k < 6; k++)
		{
			const float Bit = Engines[k].Next(Want / Note[k]), Near = 1.0f - FMath::Abs(Place - k);
			if (Near > 0.0f) { Engine += Bit * FMath::Sqrt(Near); }
		}
		// The lowest rumble goes, no laptop can play it and it eats the loudness of the rest. What lies above 380 Hz comes forward: that is the bark.
		Deep += (Engine - Deep) * 0.013f; Engine -= Deep;
		Low += (Engine - Low) * 0.05f; Engine = 0.25f * Low + 9.0f * (Engine - Low);
		Engine = FMath::Tanh(Engine * (1.2f + 0.8f * LoadNow) + 0.25f) - 0.245f;
		// Foot off, it sounds as if behind a door.
		Dark += (Engine - Dark) * (0.2f + 0.4f * LoadNow);
		Engine = Dark * (0.20f + 0.26f * LoadNow + 0.08f * Turns);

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
	Wave->NumChannels = 1; Wave->Duration = INDEFINITELY_LOOPING_DURATION; Wave->SoundGroup = SOUNDGROUP_Default; Wave->bLooping = false;
	Player = UGameplayStatics::SpawnSound2D(this, Wave, 0.8f);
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
	const ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	const UChaosWheeledVehicleMovementComponent* Drive = Car->GetChaosVehicleMovement();
	const UBakuDriving* Hands = Car->GetDriving();
	const float Speed = Car->GetVelocity().Size() / 100.0f;
	const float Across = Speed > 4.0f ? FMath::Clamp((FMath::Abs(Hands->Slide) - 7.0f) / 22.0f, 0.0f, 1.0f) : 0.0f;
	const float Skid = FMath::Max(Across, Hands->Drifting * 0.5f) * FMath::Clamp(Speed / 9.0f, 0.0f, 1.0f);
	// Always a tenth of a second ahead, or two pictures when they come slowly.
	const int32 Ahead = int32(FMath::Clamp(Delta * 2.5f, 0.09f, 0.25f) * FBakuCarVoice::Rate), Have = Wave->GetAvailableAudioByteCount() / sizeof(int16);
	if (Have >= Ahead) { return; }
	TArray<int16> Bit;
	Voice.Fill(Bit, Ahead - Have, FMath::Clamp(Drive->GetEngineRotationSpeed(), 900.0f, 7400.0f), Hands->GasPressed(), Skid, Speed);
	Wave->QueueAudio(reinterpret_cast<const uint8*>(Bit.GetData()), Bit.Num() * sizeof(int16));
}
