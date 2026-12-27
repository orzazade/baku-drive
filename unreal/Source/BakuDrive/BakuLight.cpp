#include "BakuLight.h"
#include "BakuDrive.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/SkyLight.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

void UBakuLight::OnWorldBeginPlay(UWorld& City)
{
	Super::OnWorldBeginPlay(City);
	if (!City.IsGameWorld()) { return; }
	int32 Found = 0;
	// Chosen on ten spots out of eight looks, 24 Dec 2026. Before, the sky was as strong as the sun and everything was flat and blue-grey.
	for (TActorIterator<ADirectionalLight> It(&City); It; ++It)
	{
		// An afternoon sun over the hills in the south-west: it lights the long fronts and leaves one side of each street in the shade.
		It->GetLightComponent()->SetWorldRotation(FRotator(-33.0, -47.0, 0.0));
		It->GetLightComponent()->SetIntensity(11.5f);
		// Nearly white: the air warms it on its way down. Any warmer and grey roads look like sand.
		It->GetLightComponent()->SetLightColor(FLinearColor(FColor(255, 250, 245)));
		Found++;
	}
	for (TActorIterator<ASkyLight> It(&City); It; ++It)
	{
		// Shade in a real street is filled by light from the pale walls too. Nothing bounces here, so the sky itself is warmer. On photos of Baku shaded asphalt is grey, in the game it was navy blue (45, 54, 68).
		It->GetLightComponent()->SetIntensity(1.7f);
		It->GetLightComponent()->SetLightColor(FLinearColor(FColor(255, 223, 190)));
		// What comes up from streets and pavements, on ceilings and under bridges. With the brown of before every bridge looked like wood from below.
		if (USkyLightComponent* Sky = Cast<USkyLightComponent>(It->GetLightComponent())) { Sky->SetLowerHemisphereColor(FLinearColor(0.098f, 0.117f, 0.146f)); }
		Found++;
	}
	for (TActorIterator<APostProcessVolume> It(&City); It; ++It)
	{
		FPostProcessSettings& Eye = It->Settings;
#define BAKU_SEES(Name, ...) Eye.bOverride_##Name = true; Eye.Name = __VA_ARGS__
		BAKU_SEES(LocalExposureShadowContrastScale, 0.80f);
		BAKU_SEES(LocalExposureHighlightContrastScale, 0.85f);
		BAKU_SEES(IndirectLightingIntensity, 1.3f);
		BAKU_SEES(ColorContrast, FVector4(1.08, 1.08, 1.08, 1.0));
		BAKU_SEES(ColorSaturation, FVector4(1.10, 1.10, 1.10, 1.0));
		// Greys came out 4 % greener than on photos of the same places (target/look/green.py, 100 pictures of each): stone in the shade looked mossy. `-BakuGreen=0.9` tries another one.
		float Green = 0.965f;
		FParse::Value(FCommandLine::Get(), TEXT("BakuGreen="), Green);
		BAKU_SEES(ColorGain, FVector4(1.0, Green, 1.0, 1.0));
		BAKU_SEES(VignetteIntensity, 0.22f);
		// No light is thrown from wall to wall here (that cost a third of the speed), so corners and the ground under things are darkened a bit more.
		BAKU_SEES(AmbientOcclusionIntensity, 1.0f);
		BAKU_SEES(AmbientOcclusionRadius, 260.0f);
		BAKU_SEES(AmbientOcclusionPower, 2.0f);
#undef BAKU_SEES
		Found++;
	}
	if (Found < 3) { UE_LOG(LogBakuDrive, Error, TEXT("The city has no sun, no sky or no eye: %d of 3"), Found); }

	// The pictures of the famous places alone fill 750 MB of the 1,000 that Unreal keeps for pictures: the walls got the small ones and were soft.
	const auto Set = [](const TCHAR* Name, int32 Value) { if (IConsoleVariable* One = IConsoleManager::Get().FindConsoleVariable(Name)) { One->Set(Value, ECVF_SetByCode); } };
	Set(TEXT("r.Streaming.PoolSize"), 3000);
	Set(TEXT("r.MaxAnisotropy"), 16);
}
