#include "BakuMetroSound.h"
#include "BakuMetro.h"
#include "BakuMetroTrain.h"
#include "BakuSounds.h"
#include "Components/AudioComponent.h"
#include "Engine/World.h"
#include "Misc/App.h"
#include "Sound/SoundWaveProcedural.h"

namespace
{
	constexpr int32 Rate = 48000;
	constexpr double Comes = 26.0;	// seconds into the recording of a train that comes in until it stands
}

void UBakuMetroSound::Start(const TCHAR* Kind, float Loud, uint64 Whose, double From)
{
	if (Known.Contains(Whose)) { return; }
	Known.Add(Whose, GetWorld()->GetTimeSeconds());
	FVoice One;
	One.Raw = BakuSounds::Raw(Kind, 0);
	One.At = From * Rate;
	One.Loud = One.Wants = Loud;
	One.Whose = Whose;
	if (One.Raw.Num() / 2 <= One.At + 1.0) { return; }
	Once.Add(One);
	Played++;
}

void UBakuMetroSound::Listen(float Delta)
{
	const UBakuMetro* Metro = UBakuMetro::Of(this);
	const FBakuMetroData& All = *Metro->Data();
	const FVector Eye = Metro->Eye();
	int32 Car = 0;
	const ABakuMetroTrain* Mine = Metro->TrainAt(Eye, &Car);
	double Platform = 1.0e9;
	for (const auto& S : All.Stations) { Platform = FMath::Min(Platform, S.Far(Eye)); }
	const float Near = Metro->IsUnder() ? FMath::Clamp(1.0f - static_cast<float>(Platform) / 9000.0f, 0.15f, 1.0f) : 0.0f;
	Hall.Wants = Near * (Mine ? (Mine->Open() > 0.5 ? 0.6f : 0.15f) : 1.0f);
	const double Fast = Mine ? Mine->Now().Speed / 22.2 : 0.0;
	Run.Wants = Mine ? static_cast<float>(FMath::Pow(Fast, 0.8)) * 0.9f + 0.03f : 0.0f;
	Run.Pace = 0.72 + 0.36 * Fast;
	for (int32 s = 0; s < All.Services.Num(); s++)
	{
		const auto& Service = All.Services[s];
		for (int32 k = 0; k < Service.Trains; k++)
		{
			const auto When = Service.When(k, Metro->Clock());
			const auto& Stop = Service.Stops[Service.Next(When.Time)];
			const auto& Station = All.Stations[Stop.Station];
			const double Far = Station.Far(Eye);
			if (Far > 9000.0 || (!Metro->IsUnder() && !Station.bOpen)) { continue; }
			const uint64 Own = (static_cast<uint64>(s) << 40) | (static_cast<uint64>(k) << 32) | (static_cast<uint64>(&Stop - Service.Stops.GetData()) << 8);
			const float Loud = FMath::Clamp(1.0f - static_cast<float>(Far) / 9000.0f, 0.0f, 1.0f);
			const double Left = Stop.Arrive - When.Time;
			// In the car itself one hears the ride, not the train from outside.
			if (!Mine && Left < Comes && Left > 1.0) { Start(TEXT("metrocomes"), 0.75f * Loud, Own | 1, Comes - Left); }
			if (Far > 4500.0 || Left > 0.0) { continue; }
			if (When.Time > Stop.Open - 0.1 && When.Time < Stop.Open + 1.0) { Start(TEXT("metrodoor"), 0.55f * Loud, Own | 2); }
			if (When.Time > Stop.Shut - 2.2 && When.Time < Stop.Shut - 1.0) { Start(TEXT("metrochime"), 0.4f * Loud, Own | 3); }
			if (When.Time > Stop.Shut - 0.1 && When.Time < Stop.Shut + 1.0) { Start(TEXT("metrodoor"), 0.55f * Loud, Own | 4); }
		}
	}
	// The same stop comes again only after minutes.
	for (auto It = Known.CreateIterator(); It; ++It) { if (GetWorld()->GetTimeSeconds() - It.Value() > 90.0) { It.RemoveCurrent(); } }
}

void UBakuMetroSound::Fill(TArray<int16>& Out, int32 Count)
{
	TArray<float> Mix;
	Mix.SetNumZeroed(Count * 2);
	constexpr float Step = 1.0f / (0.6f * Rate);
	const auto Add = [&](FVoice& V)
	{
		const int64 Long = V.Raw.Num() / 2;
		if (Long < 2 || (V.Loud == 0.0f && V.Wants == 0.0f)) { return true; }
		for (int32 i = 0; i < Count; i++)
		{
			const int64 A = static_cast<int64>(V.At), B = A + 1 < Long ? A + 1 : 0;
			const float T = static_cast<float>(V.At - A);
			V.Loud += FMath::Clamp(V.Wants - V.Loud, -Step, Step);
			for (int32 c = 0; c < 2; c++) { Mix[i * 2 + c] += FMath::Lerp(static_cast<float>(V.Raw[A * 2 + c]), static_cast<float>(V.Raw[B * 2 + c]), T) * V.Loud; }
			V.At += V.Pace;
			if (V.At >= Long) { if (!V.bLoop) { return false; } V.At -= Long; }
		}
		return true;
	};
	Add(Hall);
	Add(Run);
	Once.RemoveAll([&](FVoice& V) { return !Add(V); });
	Out.SetNumUninitialized(Count * 2);
	for (int32 i = 0; i < Count * 2; i++) { Out[i] = static_cast<int16>(FMath::Tanh(Mix[i] / 32768.0f) * 32000.0f); }
}

void UBakuMetroSound::Tick(float Delta)
{
	Super::Tick(Delta);
	const UBakuMetro* Metro = UBakuMetro::Of(this);
	if (!Metro || !Metro->Data()) { return; }
	const bool bNear = Metro->IsUnder() || Metro->GetTrains().Num() > 0;
	if (!bNear && !Wave) { return; }
	if (!bTried)
	{
		bTried = true;
		Hall.Raw = BakuSounds::Raw(TEXT("metrohall"), 0);
		Run.Raw = BakuSounds::Raw(TEXT("metrorun"), 0);
		Hall.bLoop = Run.bLoop = true;
		if (!Hall.Raw.Num() || FApp::IsUnattended()) { return; }
		Wave = NewObject<USoundWaveProcedural>(this);
		Wave->SetSampleRate(Rate);
		Wave->NumChannels = 2;
		Wave->Duration = INDEFINITELY_LOOPING_DURATION;
		Wave->SoundGroup = SOUNDGROUP_Default;
	}
	Listen(Delta);
	if (!Wave) { Once.Reset(); return; }
	BakuSounds::Keep(this, Wave, Player);
	constexpr int32 Pair = 2 * sizeof(int16);
	const int32 Ahead = static_cast<int32>(FMath::Clamp(Delta * 2.5f, 0.09f, 0.25f) * Rate), Have = Wave->GetAvailableAudioByteCount() / Pair;
	if (Have >= Ahead) { return; }
	TArray<int16> Bit;
	Fill(Bit, Ahead - Have);
	Wave->QueueAudio(reinterpret_cast<const uint8*>(Bit.GetData()), Bit.Num() * sizeof(int16));
}
