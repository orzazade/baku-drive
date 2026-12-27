#include "BakuCrashSound.h"
#include "BakuSounds.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Sound/SoundWaveProcedural.h"

namespace
{
	/** One short ringing piece with noise in it: a bit of metal that folds, or a splinter. */
	void Grain(TArray<float>& Out, FRandomStream& Dice, float At, float Pitch, float Fade, float Loud, float Rough)
	{
		const int32 First = int32(At * BakuCrashSound::Rate), Long = int32(Fade * 6.0f * BakuCrashSound::Rate);
		const float Step = 2.0f * PI * Pitch / BakuCrashSound::Rate;
		float Phase = Dice.FRandRange(0.0f, 2.0f * PI), Soft = 0.0f;
		for (int32 i = 0; i < Long && First + i < Out.Num(); i++)
		{
			const float Time = float(i) / BakuCrashSound::Rate;
			// Noise that wobbles the pitch: metal does not sing, it groans.
			Soft += (Dice.FRandRange(-1.0f, 1.0f) - Soft) * 0.35f;
			Phase += Step * (1.0f + Rough * Soft);
			Out[First + i] += Loud * FMath::Min(1.0f, i / 24.0f) * FMath::Exp(-Time / Fade) * (FMath::Sin(Phase) * (1.0f - Rough * 0.5f) + Soft * Rough);
		}
	}
}

TArray<int16> BakuCrashSound::Make(float Hit, int32 Seed)
{
	FRandomStream Dice(Seed);
	const float Hard = FMath::Clamp(Hit / 16.0f, 0.05f, 1.0f);
	TArray<float> Out;
	Out.SetNumZeroed(int32(Rate * (0.5f + 1.1f * Hard)));

	// The thump of a ton and a half that stops: a falling low tone.
	float Phase = 0.0f;
	for (int32 i = 0; i < Out.Num(); i++)
	{
		const float Time = float(i) / Rate;
		Phase += 2.0f * PI * (44.0f + 70.0f * FMath::Exp(-Time / 0.035f)) / Rate;
		Out[i] += (0.6f + 0.5f * Hard) * FMath::Min(1.0f, i / 40.0f) * FMath::Exp(-Time / (0.08f + 0.07f * Hard)) * FMath::Sin(Phase);
	}
	// Metal folds in many small steps, dense at first.
	const int32 Folds = int32(10 + 70 * Hard);
	for (int32 k = 0; k < Folds; k++)
	{
		const float At = 0.30f * Hard * FMath::Square(Dice.FRand()) + 0.002f;
		Grain(Out, Dice, At, 240.0f * FMath::Pow(2.0f, Dice.FRandRange(0.0f, 3.6f)), Dice.FRandRange(0.006f, 0.035f), Dice.FRandRange(0.10f, 0.34f) * (0.5f + 0.5f * Hard), 0.8f);
	}
	// The bonnet and the doors ring on for a moment.
	for (const float Pitch : { 173.0f, 262.0f, 418.0f, 611.0f, 987.0f }) { Grain(Out, Dice, 0.004f, Pitch * Dice.FRandRange(0.96f, 1.05f), Dice.FRandRange(0.05f, 0.13f), 0.13f * (0.4f + Hard), 0.25f); }
	// Glass, only when it was hard.
	const int32 Splinters = int32(45 * FMath::Max(0.0f, Hard - 0.5f) * 2.0f);
	for (int32 k = 0; k < Splinters; k++) { Grain(Out, Dice, 0.05f + 0.85f * FMath::Square(Dice.FRand()), Dice.FRandRange(3200.0f, 8800.0f), Dice.FRandRange(0.008f, 0.03f), Dice.FRandRange(0.02f, 0.09f), 0.12f); }

	TArray<int16> Sound;
	Sound.Reserve(Out.Num());
	const float Loud = 0.30f + 0.62f * Hard;
	for (int32 i = 0; i < Out.Num(); i++)
	{
		const float End = FMath::Min(1.0f, (Out.Num() - i) / (0.05f * Rate));
		Sound.Add(int16(32000.0f * Loud * End * FMath::Tanh(1.3f * Out[i])));
	}
	return Sound;
}

void BakuCrashSound::Play(const UObject* World, float Hit)
{
	const TArray<int16> Sound = Make(Hit, FMath::Rand());
	USoundWaveProcedural* Wave = NewObject<USoundWaveProcedural>();
	Wave->SetSampleRate(Rate);
	Wave->NumChannels = 1;
	Wave->Duration = float(Sound.Num()) / Rate;
	Wave->SoundGroup = SOUNDGROUP_Effects;
	Wave->bLooping = false;
	Wave->QueueAudio(reinterpret_cast<const uint8*>(Sound.GetData()), Sound.Num() * sizeof(int16));
	BakuSounds::Once(World, Wave, 1.0f, 1.0f, Wave->Duration);
}

bool BakuCrashSound::Save(const TArray<int16>& Sound, const FString& File)
{
	TArray<uint8> Out;
	auto Word = [&Out](uint32 Value, int32 Bytes) { for (int32 i = 0; i < Bytes; i++) { Out.Add(uint8(Value >> (8 * i))); } };
	auto Name = [&Out](const char* Four) { Out.Append(reinterpret_cast<const uint8*>(Four), 4); };
	const uint32 Size = Sound.Num() * 2;
	Name("RIFF"); Word(36 + Size, 4); Name("WAVE"); Name("fmt "); Word(16, 4); Word(1, 2); Word(1, 2); Word(Rate, 4); Word(Rate * 2, 4); Word(2, 2); Word(16, 2); Name("data"); Word(Size, 4);
	Out.Append(reinterpret_cast<const uint8*>(Sound.GetData()), Size);
	return FFileHelper::SaveArrayToFile(Out, *File);
}
