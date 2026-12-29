#include "BakuEcho.h"
#include "BakuDrive.h"
#include "AudioDevice.h"
#include "CollisionQueryParams.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/ReverbEffect.h"
#include "Sound/SoundClass.h"
#include "Sound/SoundWave.h"

namespace
{
	/** Sounds without a place of their own send as much to Unreal's reverb as their class says. */
	USoundClass* Voices()
	{
		static USoundClass* One = [] { USoundClass* Made = NewObject<USoundClass>(GetTransientPackage(), TEXT("BakuEcho")); Made->AddToRoot(); Made->Properties.Default2DReverbSendAmount = 0.0f; return Made; }();
		return One;
	}

	UReverbEffect* Room(bool bClosed)
	{
		static UReverbEffect* Two[2] = {};
		UReverbEffect*& One = Two[bClosed ? 1 : 0];
		if (!One)
		{
			One = NewObject<UReverbEffect>(GetTransientPackage()); One->AddToRoot();
			One->Density = 1.0f; One->Diffusion = bClosed ? 0.95f : 0.6f;
			One->Gain = 0.5f; One->GainHF = bClosed ? 0.75f : 0.5f;
			One->DecayTime = bClosed ? 2.4f : 0.8f; One->DecayHFRatio = 0.7f;	// a tunnel rings, a street answers once and is still
			One->ReflectionsGain = bClosed ? 0.5f : 0.9f; One->ReflectionsDelay = bClosed ? 0.01f : 0.045f;	// 0.045 s: a house 8 m away, there and back
			One->LateGain = bClosed ? 1.6f : 0.7f; One->LateDelay = bClosed ? 0.02f : 0.05f;
			One->AirAbsorptionGainHF = 0.99f;
		}
		return One;
	}

	bool bRoom = false, bAny = false;
}

void BakuEcho::Give(USoundWave* Wave) { if (Wave) { Wave->SoundClassObject = Voices(); } }

float BakuEcho::Much(const UWorld* World, const FVector& At, const FVector& Side, bool bClosed, bool bBridge, const FCollisionQueryParams& Rule)
{
	if (bClosed) { return 0.55f; }
	// The nearest wall on each side, at the height of the first floor, over the parked cars and the hedges.
	float Wide = 0.0f;
	for (const float Way : { -1.0f, 1.0f })
	{
		constexpr float Far = 3200.0f;
		const FVector From = At + FVector(0.0, 0.0, 350.0);
		FHitResult Hit;
		if (!World->LineTraceSingleByChannel(Hit, From, From + Side.GetSafeNormal2D() * Way * Far, ECC_WorldStatic, Rule)) { Wide = 1000.0f; break; }
		Wide += Hit.Distance / 100.0f;
	}
	const float Houses = 0.30f * (1.0f - FMath::SmoothStep(9.0f, 38.0f, Wide));	// a lane of the Old City 9 m wide and less: all of it, Neftchilar with the sea beside it: none
	return FMath::Max(Houses, bBridge ? 0.32f : 0.0f);
}

void BakuEcho::Go(const UObject* World, float Much, bool bClosed, float Delta)
{
	// A class made while the game runs is not known to the sound until it is said: without this each sound writes a warning in each picture (142,000 lines in the 15 minutes the maker played on 28 Dec).
	static uint32 Known = 0;
	if (FAudioDeviceHandle Device = World->GetWorld() ? World->GetWorld()->GetAudioDevice() : FAudioDeviceHandle(); Device && Device.GetDeviceID() != Known) { Known = Device.GetDeviceID(); Device->RegisterSoundClass(Voices()); }
	float& Sends = Voices()->Properties.Default2DReverbSendAmount;
	if (!bAny || (bClosed != bRoom && Much > 0.01f))
	{
		bAny = true; bRoom = bClosed;
		UGameplayStatics::ActivateReverbEffect(World, Room(bClosed), TEXT("Baku"), 1.0f, 1.0f, 0.3f);
	}
	Sends = FMath::FInterpConstantTo(Sends, Much, Delta, 1.1f);
}

float BakuEcho::Now() { return Voices()->Properties.Default2DReverbSendAmount; }
