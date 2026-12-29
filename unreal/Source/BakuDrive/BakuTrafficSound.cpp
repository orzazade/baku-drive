#include "BakuTrafficSound.h"
#include "BakuDrivePawn.h"
#include "BakuEcho.h"
#include "BakuSounds.h"
#include "BakuTraffic.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "Components/BoxComponent.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Sound/SoundWaveProcedural.h"

namespace
{
	constexpr float Air = 340.0f;	// m/s, how fast sound comes

	float Read(TConstArrayView<int16> Sound, double At)
	{
		const int32 From = int32(At);
		return FMath::Lerp(float(Sound[From]), float(Sound[From + 1 < Sound.Num() ? From + 1 : 0]), float(At - From)) / 32768.0f;
	}
	/** Loudness for the two ears; what is right in front is as loud in both. */
	void Ears(float Side, float& Left, float& Right)
	{
		const float Turn = (FMath::Clamp(Side, -1.0f, 1.0f) * 0.8f + 1.0f) * UE_PI / 4.0f;
		Left = FMath::Cos(Turn); Right = FMath::Sin(Turn);
	}
}

void FBakuTrafficVoice::Horn(float Far, float Side, uint32 Who)
{
	const int32 Kinds = BakuSounds::Number(TEXT("horn"));
	if (!Kinds || Far > 140.0f || Blows.Num() > 3) { return; }
	// Each car has its own horn, always the same.
	Blows.Add({ BakuSounds::Raw(TEXT("horn"), Who % Kinds), 0.0, 0.75f * 10.0f / (10.0f + Far), Side, 0.94f + 0.03f * (Who / 7 % 5) });
}

void FBakuTrafficVoice::Fill(TArray<int16>& Out, int32 Count, TConstArrayView<FHeard> Cars)
{
	if (Road.IsEmpty()) { Road = BakuSounds::Raw(TEXT("pass"), 0); }
	Out.SetNumZeroed(Count * 2);
	for (FRolling& R : Rolling) { R.ToLoud = 0.0f; }
	for (const FHeard& Car : Cars)
	{
		// Who was heard before keeps his voice; a new one takes a voice that is silent.
		FRolling* R = Algo::FindBy(Rolling, Car.Who, &FRolling::Who);
		if (!R) { R = Algo::FindByPredicate(Rolling, [](const FRolling& One) { return One.Loud < 0.002f && One.ToLoud == 0.0f; }); if (!R) { continue; } *R = FRolling(); R->Who = Car.Who; R->At = Road.IsEmpty() ? 0.0 : (Car.Who * 7919u) % Road.Num(); R->Side = Car.Side; }
		// The recording is a car at 50 km/h some four metres away. Tyres: twice as fast is much louder and a little higher.
		const float Fast = FMath::Clamp(Car.Speed / 13.9f, 0.0f, 2.0f);
		R->ToLoud = 0.55f * FMath::Pow(Fast, 1.4f) * FMath::Square(9.0f / (9.0f + FMath::Max(Car.Far - 3.0f, 0.0f)));
		R->ToSide = Car.Side;
		R->ToPace = (0.72f + 0.28f * Fast) * Air / (Air - FMath::Clamp(Car.Comes, -60.0f, 60.0f));
	}
	constexpr float Soft = 1.0f / (0.05f * Rate);
	TArray<float, TInlineAllocator<9600>> Mix;
	Mix.SetNumZeroed(Count * 2);
	for (FRolling& R : Rolling)
	{
		if (Road.IsEmpty() || (R.ToLoud == 0.0f && R.Loud < 0.0005f)) { R.Loud = 0.0f; continue; }
		for (int32 i = 0; i < Count; i++)
		{
			R.Loud += (R.ToLoud - R.Loud) * Soft; R.Side += (R.ToSide - R.Side) * Soft; R.Pace += (R.ToPace - R.Pace) * Soft;
			R.At += R.Pace;
			while (R.At >= Road.Num()) { R.At -= Road.Num(); }
			// Sine and cosine for every number would be dear; between -1 and 1 a straight line does.
			const float Bit = Read(Road, R.At) * R.Loud;
			Mix[2 * i] += Bit * (0.72f - 0.5f * R.Side); Mix[2 * i + 1] += Bit * (0.72f + 0.5f * R.Side);
		}
	}
	for (int32 b = Blows.Num() - 1; b >= 0; b--)
	{
		FBlow& B = Blows[b];
		float Left, Right; Ears(B.Side, Left, Right);
		for (int32 i = 0; i < Count && B.At < B.Sound.Num() - 1; i++, B.At += B.Pace) { const float Bit = Read(B.Sound, B.At) * B.Loud; Mix[2 * i] += Bit * Left; Mix[2 * i + 1] += Bit * Right; }
		if (B.At >= B.Sound.Num() - 1) { Blows.RemoveAt(b); }
	}
	for (int32 i = 0; i < Count * 2; i++) { Out[i] = int16(FMath::Clamp(FMath::Tanh(Mix[i]), -1.0f, 1.0f) * 30000.0f); }
}

UBakuTrafficSound::UBakuTrafficSound()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
}

void UBakuTrafficSound::BeginPlay()
{
	Super::BeginPlay();
	// To look at it without driving: -BakuTrafficWav=<file>, raw numbers, left and right, 48 kHz: one car comes from the left with 50 km/h, passes 5 m away after 5 s and goes; at 8 s a horn on the right.
	FString File;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuTrafficWav="), File))
	{
		FBakuTrafficVoice Test;
		TArray<int16> All, Bit;
		for (int32 k = 0; k < 500; k++)
		{
			const float X = (k * 0.02f - 5.0f) * 13.9f, Far = FMath::Sqrt(X * X + 25.0f);
			if (k == 400) { Test.Horn(12.0f, 0.9f, 1); }
			const FBakuTrafficVoice::FHeard One = { 5, Far, X / Far, 13.9f, -13.9f * X / Far };
			Test.Fill(Bit, FBakuTrafficVoice::Rate / 50, MakeArrayView(&One, 1));
			All.Append(Bit);
		}
		FFileHelper::SaveArrayToFile(TArrayView64<const uint8>(reinterpret_cast<const uint8*>(All.GetData()), All.Num() * sizeof(int16)), *File);
	}
	const UBakuTraffic* Traffic = CastChecked<ABakuDrivePawn>(GetOwner())->GetTraffic();
	if (FApp::IsUnattended() || !Traffic || !Traffic->IsOn()) { SetComponentTickEnabled(false); return; }
	Wave = NewObject<USoundWaveProcedural>(this);
	Wave->SetSampleRate(FBakuTrafficVoice::Rate);
	Wave->NumChannels = 2; Wave->Duration = INDEFINITELY_LOOPING_DURATION; Wave->SoundGroup = SOUNDGROUP_Default; Wave->bLooping = false; BakuEcho::Give(Wave);
	BakuSounds::Keep(this, Wave, Player);
}

void UBakuTrafficSound::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Player) { Player->Stop(); }
	Super::EndPlay(Reason);
}

void UBakuTrafficSound::Hear(const FVector& At, float& Far, float& Side) const
{
	const APlayerController* Who = GetWorld()->GetFirstPlayerController();
	const APlayerCameraManager* Eye = Who ? Who->PlayerCameraManager.Get() : nullptr;
	// The ears are half way between the camera and the car.
	const AActor* Me = CastChecked<ABakuDrivePawn>(GetOwner())->Here();
	const FVector Ear = Eye ? (Eye->GetCameraLocation() + Me->GetActorLocation()) * 0.5 : Me->GetActorLocation(), To = At - Ear;
	const FVector Right = FRotationMatrix(FRotator(0.0, Eye ? Eye->GetCameraRotation().Yaw : 0.0, 0.0)).GetUnitAxis(EAxis::Y);
	Far = To.Size() / 100.0;
	Side = To.GetSafeNormal() | Right;
}

void UBakuTrafficSound::Horn(const FVector& At, uint32 Who)
{
	if (!Wave) { return; }
	float Far, Side; Hear(At, Far, Side);
	Voice.Horn(Far, Side, Who);
}

void UBakuTrafficSound::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	if (Wave) { BakuSounds::Keep(this, Wave, Player); }
	if (!Wave) { return; }
	const int32 Pair = 2 * sizeof(int16), Ahead = int32(FMath::Clamp(Delta * 2.5f, 0.09f, 0.25f) * FBakuTrafficVoice::Rate), Have = Wave->GetAvailableAudioByteCount() / Pair;
	if (Have >= Ahead) { return; }
	const AActor* Me = CastChecked<ABakuDrivePawn>(GetOwner())->Here();	// in the car or on foot
	const FVector Mine = Me->GetVelocity();
	TArray<FBakuTrafficVoice::FHeard, TInlineAllocator<64>> Near;
	for (const UBakuTraffic::FCar& Car : CastChecked<ABakuDrivePawn>(GetOwner())->GetTraffic()->All())
	{
		const FVector At = Car.Body->GetComponentLocation();
		FBakuTrafficVoice::FHeard One;
		Hear(At, One.Far, One.Side);
		// Who stands makes no sound, and must not take the place of one that passes.
		if (One.Far > 90.0f || Car.bHit || Car.V < 0.8f) { continue; }
		One.Who = Car.Who; One.Speed = Car.V;
		One.Comes = ((Mine - Car.Moves) | (At - Me->GetActorLocation()).GetSafeNormal()) / 100.0;
		Near.Add(One);
	}
	Near.Sort([](const FBakuTrafficVoice::FHeard& A, const FBakuTrafficVoice::FHeard& B) { return A.Far < B.Far; });
	TArray<int16> Bit;
	Voice.Fill(Bit, Ahead - Have, MakeArrayView(Near.GetData(), FMath::Min(Near.Num(), FBakuTrafficVoice::Most - 1)));
	Wave->QueueAudio(reinterpret_cast<const uint8*>(Bit.GetData()), Bit.Num() * sizeof(int16));
}
