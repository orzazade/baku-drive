#include "BakuNight.h"
#include "BakuCrowd.h"
#include "BakuDrive.h"
#include "BakuBody.h"
#include "BakuDrivePawn.h"
#include "BakuDriving.h"
#include "BakuTraffic.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/SkyLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "EngineUtils.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

/** How the city is lit at one time of the day. */
struct UBakuNight::FLook
{
	float Pitch, Yaw, Sun; FLinearColor SunTone; float Sky; FLinearColor SkyTone, Under, Haze; float Lamps, Glow, Moon, Eye;
};

namespace
{
	constexpr int32 Most = 8;	// lamps of one square, as in tools/unreal_night.py
	constexpr int32 MostCars = 24;	// cars whose headlights light the road
	constexpr float Side = 16.0f, Far = 28.0f;	// metres: a square, and how far a lamp reaches
	/** Where the light comes out of each shape, metres in its own frame as the models have it (y to the back). Kind 1 shines down, 2 all round. */
	struct FHead { const TCHAR* Name; int32 Kind; float Strong; FVector3f At[4]; int32 Num; };
	const FHead Heads[] = {
		{ TEXT("LampRoadOne"), 1, 1.30f, { { 0, -1.67f, 11.06f } }, 1 }, { TEXT("LampRoadTwo"), 1, 0.75f, { { 0, -0.66f, 10.96f }, { 0, 0.66f, 10.96f } }, 2 },
		{ TEXT("LampRoadTee"), 1, 1.00f, { { 0, -1.82f, 11.06f }, { 0, 1.82f, 11.06f } }, 2 }, { TEXT("LampRoadFour"), 2, 0.30f, { { 0, -1.05f, 8.45f }, { 1.05f, 0, 8.45f }, { 0, 1.05f, 8.45f }, { -1.05f, 0, 8.45f } }, 4 },
		{ TEXT("LampTwin"), 2, 0.48f, { { 0, -0.675f, 8.395f }, { 0, 0.675f, 8.395f } }, 2 }, { TEXT("LampOne"), 2, 0.52f, { { 0, -0.9f, 6.294f } }, 1 },
		{ TEXT("LampQuay"), 2, 0.34f, { { 0.99f, 0.99f, 9.69f }, { -0.99f, 0.99f, 9.69f }, { -0.99f, -0.99f, 9.69f }, { 0.99f, -0.99f, 9.69f } }, 4 },
		{ TEXT("LampBall"), 2, 0.26f, { { 0, 0, 2.815f } }, 1 }, { TEXT("LampWall"), 2, 0.30f, { { 0, -0.8f, 4.052f } }, 1 }, { TEXT("Lyre"), 2, 0.27f, { { 0, 0, 3.30f } }, 1 },
		{ TEXT("MartLaneLamp"), 1, 0.36f, { { 0.67f, 0, 3.25f } }, 1 }, { TEXT("OwnLampLantern"), 2, 0.10f, { { 0, -0.60f, 0.25f } }, 1 }, { TEXT("OwnLampShade"), 1, 0.13f, { { 0, -0.46f, 0.12f } }, 1 },
		{ TEXT("PoleWood"), 1, 0.38f, { { 0, -1.155f, 6.40f } }, 1 }, { TEXT("PoleConcrete"), 1, 0.38f, { { 0, -1.155f, 6.40f } }, 1 },
		{ TEXT("Kiosk"), 1, 0.14f, { { 0, -1.35f, 2.15f } }, 1 }, { TEXT("SignBusStop"), 1, 0.0f, { { 0, 0, 0 } }, 0 },
	};
	FLinearColor Of(uint8 R, uint8 G, uint8 B) { return FLinearColor(FColor(R, G, B)); }
	/** How strong the lamps are beside a sun of 11.5, and what the sky over a lit city gives back. `-BakuLamps=` and `-BakuGlow=` try others. */
	float Power = 95.0f, Air = 1.0f;
	/** How much of the lit town a smooth thing mirrors; `-BakuMirror=` tries others. */
	float Mirror = 1.0f;
	const FLinearColor Glow(0.056f, 0.049f, 0.047f);
	template <class T> T* First(UWorld* City) { for (TActorIterator<T> It(City); It; ++It) { return *It; } return nullptr; }
}

UBakuNight::FLook UBakuNight::LookAt(float Hour)
{
	// The exposure stays as by day, so signals, brake lights and screens look right at any hour. The light of a sun under the land is made stronger instead.
	static const FLook Looks[] = {
		{ -33.0f, -47.0f, 11.5f, Of(255, 250, 245), 1.7f, Of(255, 223, 190), FLinearColor(0.098f, 0.117f, 0.146f), FLinearColor(0.17f, 0.183f, 0.196f), 0.0f, 0.0f, 0.0f, 0.0f },
		{ -7.0f, -22.0f, 13.0f, Of(255, 236, 214), 2.7f, Of(255, 222, 196), FLinearColor(0.085f, 0.075f, 0.070f), FLinearColor(0.20f, 0.150f, 0.110f), 0.0f, 0.0f, 0.0f, 0.0f },
		{ 4.0f, -14.0f, 380.0f, Of(122, 206, 232), 1.8f, Of(225, 228, 255), FLinearColor(0.034f, 0.031f, 0.032f), FLinearColor(0.030f, 0.036f, 0.056f), 1.0f, 1.5f, 0.0f, 0.0f },
		// Never quite 0: the engine drops a sun without strength, and the paints ask it whether it is night.
		{ 14.0f, -4.0f, 20.0f, Of(255, 240, 225), 1.4f, Of(215, 225, 255), FLinearColor(0.020f, 0.017f, 0.015f), FLinearColor(0.021f, 0.018f, 0.018f), 1.0f, 2.2f, 0.22f, 0.0f },
	};
	const int32 k = FMath::Clamp(int32(Hour), 0, 2);
	const float t = FMath::Clamp(Hour - k, 0.0f, 1.0f);
	const FLook &A = Looks[k], &B = Looks[k + 1];
	const auto Mix = [t](float X, float Y) { return FMath::Lerp(X, Y, t); };
	const float On = FMath::Clamp((Hour - 1.3f) / 0.4f, 0.0f, 1.0f);
	const float Pitch = Mix(A.Pitch, B.Pitch);
	// The sun that sinks keeps its strength until it is under the land; only then it is made stronger for the sky. Else the evening flares up before it gets dark.
	const float Sinks = A.Pitch < 0.0f && B.Pitch > 0.0f ? FMath::Max(Pitch, 0.0f) / B.Pitch : t;
	const float Sun = FMath::Exp(FMath::Lerp(FMath::Loge(A.Sun + 0.01f), FMath::Loge(B.Sun + 0.01f), Sinks)) - 0.01f;
	return { Pitch, Mix(A.Yaw, B.Yaw), Sun, FMath::Lerp(A.SunTone, B.SunTone, t), Mix(A.Sky, B.Sky), FMath::Lerp(A.SkyTone, B.SkyTone, t),
		FMath::Lerp(A.Under, B.Under, t), FMath::Lerp(A.Haze, B.Haze, t), On, On * Mix(A.Glow, B.Glow), Mix(A.Moon, B.Moon), Mix(A.Eye, B.Eye) };
}

void UBakuNight::OnWorldBeginPlay(UWorld& City)
{
	Super::OnWorldBeginPlay(City);
	if (!City.IsGameWorld()) { return; }
	float Start = 0.0f;
	FParse::Value(FCommandLine::Get(), TEXT("BakuHour="), Start);
	FParse::Value(FCommandLine::Get(), TEXT("BakuLamps="), Power);
	FParse::Value(FCommandLine::Get(), TEXT("BakuGlow="), Air);
	FParse::Value(FCommandLine::Get(), TEXT("BakuMirror="), Mirror);
	Hour = Goal = FMath::Clamp(Start, 0.0f, 3.0f);
	bClock = (FParse::Value(FCommandLine::Get(), TEXT("BakuClock="), Time) || !FApp::IsUnattended()) && !FCString::Strifind(FCommandLine::Get(), TEXT("BakuHour="));
	if (bClock)
	{
		double Day = 48.0;
		FParse::Value(FCommandLine::Get(), TEXT("BakuDay="), Day);
		FParse::Value(FCommandLine::Get(), TEXT("BakuSunStep="), Nudge);
		Runs = Day > 0.0 ? 24.0 / (Day * 60.0) : 0.0;
		Time = FMath::Fmod(FMath::Max(Time, 0.0), 24.0);
		return;	// `Shown` is nowhere yet, so the first picture moves the sun
	}
	// The other parts of the light are set by BakuLight.cpp in this same moment: the first step comes after it.
	if (Hour > 0.0f) { Hour = FMath::Max(Hour - 0.001f, 0.0f); }
}

FVector UBakuNight::SunAt(double Time, double Lean)
{
	// Noon in Baku is at 12:42 by the clock.
	const double North = FMath::DegreesToRadians(40.4), L = FMath::DegreesToRadians(Lean), Turn = (Time - 12.7) * UE_DOUBLE_PI / 12.0;
	return FVector(-FMath::Cos(L) * FMath::Sin(Turn), -(FMath::Sin(L) * FMath::Cos(North) - FMath::Cos(L) * FMath::Cos(Turn) * FMath::Sin(North)), FMath::Sin(L) * FMath::Sin(North) + FMath::Cos(L) * FMath::Cos(North) * FMath::Cos(Turn));
}

float UBakuNight::Awake(const UWorld* City)
{
	const UBakuNight* Night = City ? City->GetSubsystem<UBakuNight>() : nullptr;
	if (!Night || !Night->bClock) { return 1.0f; }
	static const FVector2D Hours[] = { { 0.0, 0.6 }, { 2.0, 0.25 }, { 5.0, 0.25 }, { 7.0, 0.6 }, { 9.0, 1.0 }, { 22.0, 1.0 }, { 24.0, 0.6 } };
	for (int32 i = 1; i < UE_ARRAY_COUNT(Hours); i++) { if (Night->Time <= Hours[i].X) { return FMath::GetMappedRangeValueClamped(FVector2D(Hours[i - 1].X, Hours[i].X), FVector2D(Hours[i - 1].Y, Hours[i].Y), Night->Time); } }
	return 1.0f;
}

void UBakuNight::Pass(float Delta)
{
	if (Wants >= 0.0)
	{
		const double Left = FMath::Fmod(Wants - Time + 24.0, 24.0), Go = Rush * Delta;
		if (Left <= Go || Left > 23.9) { Time = Wants; Wants = -1.0; } else { Time += Go; }
	}
	// Deep in the night there is less to see: twice as fast.
	else { Time += Runs * FMath::Min(Delta, 0.1f) * (Time > 22.0 || Time < 5.0 ? 2.0 : 1.0); }
	Time = FMath::Fmod(Time, 24.0);
	const FVector Sun = SunAt(Time, 12.0);
	// Under the land it throws no shadow, and the colours of the sky go on softly. Dot products are too rough for so small a turn.
	if (Wants < 0.0 && FVector::Dist(Sun, Shown) < FMath::DegreesToRadians(Shown.Z < -0.02 ? 0.04 : double(Nudge))) { return; }
	Shown = Sun;
	// The looks were made for these heights of the sun, in degrees.
	const double Up = FMath::RadiansToDegrees(FMath::Asin(FMath::Clamp(Sun.Z, -1.0, 1.0)));
	Hour = Up > 33.0 ? 0.0 : Up > 7.0 ? (33.0 - Up) / 26.0 : Up > -4.0 ? 1.0 + (7.0 - Up) / 11.0 : Up > -14.0 ? 2.0 + (-4.0 - Up) / 10.0 : 3.0;
	Shine();
}

void UBakuNight::Set(double Hours)
{
	bClock = true;
	Runs = 0.0;
	Nudge = 0.0f;
	Wants = -1.0;
	Time = FMath::Fmod(Hours + 24.0, 24.0);
}

void UBakuNight::Next()
{
	if (bClock)
	{
		// Morning, noon, a low sun, the blue hour, night.
		static const double Stops[] = { 9.0, 13.0, 18.6, 19.75, 22.0 };
		const double From = Wants >= 0.0 ? Wants : Time;
		Wants = Stops[0];
		for (const double One : Stops) { if (One > From + 0.05) { Wants = One; break; } }
		Rush = FMath::Fmod(Wants - Time + 24.0, 24.0) / 4.0;	// four seconds
		return;
	}
	Goal = Goal >= 3.0f ? 0.0f : FMath::FloorToFloat(Goal) + 1.0f;
}

void UBakuNight::Tick(float Delta)
{
	Super::Tick(Delta);
	// It takes an eighth of a second, so it is done while the curtain is still down and not at the first evening.
	if (!bGathered && GetWorld()->GetTimeSeconds() > 0.3f) { Gather(); Shine(); }
	if (bClock) { Pass(Delta); }
	else if (Hour != Goal)
	{
		// One step takes four seconds; back to the day it goes faster.
		const float Step = Delta * (Goal < Hour ? 1.2f : 0.25f);
		Hour = FMath::Abs(Goal - Hour) < FMath::Max(Step, 0.002f) ? Goal : Hour + FMath::Clamp(Goal - Hour, -Step, Step);
		Shine();
	}
	Headlights();
	if (Dark() > 0.0f && Paint && List) { Traffic(); }
}

void UBakuNight::Shine()
{
	UWorld* City = GetWorld();
	FLook Now = LookAt(Hour);
	if (bClock && !Shown.IsZero())
	{
		const FRotator Rays = (-Shown).Rotation();
		Now.Yaw = Rays.Yaw;
		// Far under the land it stays where the look of the night was made. High up it is a little weaker: the picture is as bright at noon as in the afternoon, only the shade is short.
		Now.Pitch = FMath::Min(Rays.Pitch, 14.0);
		if (Shown.Z > 0.545) { Now.Sun *= FMath::Pow(0.545 / Shown.Z, 0.6); }
		// Round sunrise and sunset the eye opens up, before the lamps go on: the street in the shade was as dark as at night.
		const double Up = FMath::RadiansToDegrees(FMath::Asin(FMath::Clamp(Shown.Z, -1.0, 1.0))), Low = FMath::Clamp((9.0 - Up) / 6.0, 0.0, 1.0) * FMath::Clamp((Up + 3.5) / 4.0, 0.0, 1.0);
		Now.Sky *= 1.0 + 1.3 * Low;
		Now.Sun *= 1.0 + 0.35 * Low;
	}
	const float Sun = Now.Pitch;
	for (TActorIterator<ADirectionalLight> It(City); It; ++It)
	{
		if (*It == Moon) { continue; }
		ULightComponent* Light = It->GetLightComponent();
		Light->SetWorldRotation(FRotator(Now.Pitch, Now.Yaw, 0.0));
		Light->SetIntensity(Now.Sun);
		Light->SetLightColor(Now.SunTone);
		// Under the land it lights only the sky. Its shadows are a third of the work of a picture.
		Light->SetCastShadows(Sun < 0.5f);
	}
	if (Now.Moon > 0.0f && !Moon)
	{
		Moon = City->SpawnActor<ADirectionalLight>();
		UDirectionalLightComponent* Light = Cast<UDirectionalLightComponent>(Moon->GetLightComponent());
		Light->SetMobility(EComponentMobility::Movable);
		Light->SetWorldRotation(FRotator(-42.0, 118.0, 0.0));
		Light->SetLightColor(Of(168, 196, 255));
		Light->SetAtmosphereSunLight(true);
		Light->SetAtmosphereSunLightIndex(1);
	}
	if (Moon)
	{
		if (bClock)
		{
			// A full moon stands where the sun is not.
			const FVector At = SunAt(Time + 12.0, -12.0);
			Moon->GetLightComponent()->SetWorldRotation((-At).Rotation());
			Now.Moon *= FMath::Clamp(At.Z * 8.0, 0.0, 1.0);
		}
		Moon->GetLightComponent()->SetIntensity(Now.Moon);
		Moon->GetLightComponent()->SetVisibility(Now.Moon > 0.001f);
		Moon->GetLightComponent()->SetCastShadows(false);	// nobody sees them beside the lamps, and they cost 3 ms of a picture
	}
	if (ASkyLight* Sky = First<ASkyLight>(City))
	{
		Sky->GetLightComponent()->SetIntensity(Now.Sky);
		Sky->GetLightComponent()->SetLightColor(Now.SkyTone);
		if (USkyLightComponent* Part = Cast<USkyLightComponent>(Sky->GetLightComponent())) { Part->SetLowerHemisphereColor(Now.Under); }
	}
	if (AExponentialHeightFog* Fog = First<AExponentialHeightFog>(City)) { Fog->GetComponent()->SetFogInscatteringColor(Now.Haze); }

	if (Now.Lamps > 0.0f && !bGathered) { Gather(); }
	if (!Paint) { return; }
	Paint->SetVectorParameterValue(TEXT("Power"), FLinearColor(Power * Now.Lamps, 0.6f, Mirror, 0.0f));
	Paint->SetVectorParameterValue(TEXT("Glow"), Glow * (Now.Glow * Air));
	for (TActorIterator<APostProcessVolume> It(City); It; ++It) { It->Settings.AddBlendable(Paint, Now.Lamps > 0.0f ? 1.0f : 0.0f); }
}

void UBakuNight::Gather()
{
	bGathered = true;
	const double Began = FPlatformTime::Seconds();
	FBox2f Whole(ForceInit);
	for (TActorIterator<ABakuCrowd> It(GetWorld()); It; ++It)
	{
		const UStaticMesh* Shape = It->Copies->GetStaticMesh();
		if (!Shape) { continue; }
		const FString Name = Shape->GetName();
		const FHead* Head = nullptr;
		for (const FHead& One : Heads) { if (Name == One.Name) { Head = &One; break; } }
		if (!Head) { continue; }
		const FTransform Where = It->Copies->GetComponentTransform();
		for (const FInstancedStaticMeshInstanceData& Each : It->Copies->PerInstanceSMData)
		{
			const FTransform Stands = FTransform(Each.Transform) * Where;
			// A lamp that was knocked over is a copy without a size.
			if (Stands.GetScale3D().GetAbsMax() < 0.01) { continue; }
			if (!Head->Num) { continue; }
			// The heads of one post are one lamp in their middle: a square has room for eight, and two posts with four heads each would fill it.
			FVector At = FVector::ZeroVector;
			for (int32 i = 0; i < Head->Num; i++) { At += Stands.TransformPosition(FVector(Head->At[i].X, -Head->At[i].Y, Head->At[i].Z) * 100.0) / (100.0 * Head->Num); }
			All.Add({ FVector3f(At), Head->Strong * Head->Num, Head->Kind, FVector2f(FVector2D(Stands.GetLocation()) / 100.0) });
			Whole += FVector2f(At.X, At.Y);
		}
	}
	Lamps = All.Num();
	UMaterialInterface* Base = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Night/M_Lamps.M_Lamps"));
	if (!Lamps || !Base) { UE_LOG(LogBakuDrive, Error, TEXT("Night: %d lamps, the step that lights them is %s"), Lamps, Base ? TEXT("there") : TEXT("missing")); return; }

	Corner = FVector2f(FMath::FloorToFloat(Whole.Min.X - Far), FMath::FloorToFloat(Whole.Min.Y - Far));
	Wide = FMath::Min(FMath::CeilToInt32((Whole.Max.X + Far - Corner.X) / Side), 16384 / Most);
	High = FMath::Min(FMath::CeilToInt32((Whole.Max.Y + Far - Corner.Y) / Side), 16383);
	for (int32 k = 0; k < Lamps; k++)
	{
		const FVector2f At(All[k].At.X - Corner.X, All[k].At.Y - Corner.Y);
		for (int32 y = FMath::Max(int32((At.Y - Far) / Side), 0); y <= FMath::Min(int32((At.Y + Far) / Side), High - 1); y++)
		{
			for (int32 x = FMath::Max(int32((At.X - Far) / Side), 0); x <= FMath::Min(int32((At.X + Far) / Side), Wide - 1); x++)
			{
				const FVector2f Next(FMath::Clamp(At.X, x * Side, (x + 1) * Side), FMath::Clamp(At.Y, y * Side, (y + 1) * Side));
				if (FVector2f::Distance(At, Next) < Far) { Reach.FindOrAdd(y * Wide + x).Add(k); }
			}
		}
	}
	Dots.Init(FFloat16Color(FLinearColor(0, 0, 0, 0)), Wide * Most * (High + 1));	// the last row is for the cars, see Traffic
	for (const TPair<int32, TArray<int32>>& One : Reach) { Fullest = FMath::Max(Fullest, One.Value.Num()); Write(One.Key % Wide, One.Key / Wide); }

	List = UTexture2D::CreateTransient(Wide * Most, High + 1, PF_FloatRGBA, TEXT("Lamps"));
	List->SRGB = false;
	List->Filter = TF_Nearest;
	List->NeverStream = true;
	List->CompressionSettings = TC_HDR;
	FTexture2DMipMap& Top = List->GetPlatformData()->Mips[0];
	FMemory::Memcpy(Top.BulkData.Lock(LOCK_READ_WRITE), Dots.GetData(), Dots.Num() * sizeof(FFloat16Color));
	Top.BulkData.Unlock();
	List->UpdateResource();

	Paint = UMaterialInstanceDynamic::Create(Base, this);
	Paint->SetTextureParameterValue(TEXT("Lamps"), List);
	Paint->SetVectorParameterValue(TEXT("Grid"), FLinearColor(Corner.X, Corner.Y, Wide, High));
	UE_LOG(LogBakuDrive, Log, TEXT("Night: %d lamps on %d x %d squares, %d reach the fullest one, %.0f ms"), Lamps, Wide, High, Fullest, (FPlatformTime::Seconds() - Began) * 1000.0);
}

void UBakuNight::Write(int32 X, int32 Y)
{
	TArray<int32>* Here = Reach.Find(Y * Wide + X);
	if (!Here) { return; }
	// Only so many fit: those that give this square the most light.
	const FVector2f Low = Corner + FVector2f(X, Y) * Side, Mid = Low + FVector2f(Side, Side) / 2.0f;
	Here->Sort([this, Mid](int32 A, int32 B)
	{
		const auto Gives = [this, Mid](const FLamp& L) { return L.Strong / (FVector2f::DistSquared(FVector2f(L.At.X, L.At.Y), Mid) + 60.0f); };
		return Gives(All[A]) > Gives(All[B]);
	});
	for (int32 i = 0; i < Most; i++)
	{
		FLinearColor Dot(0, 0, 0, 0);
		if (Here->IsValidIndex(i)) { const FLamp& L = All[(*Here)[i]]; Dot = FLinearColor(L.At.X - Low.X, L.At.Y - Low.Y, L.At.Z, L.Kind + FMath::Clamp(L.Strong / 2.0f, 0.004f, 0.99f)); }
		Dots[Y * Wide * Most + X * Most + i] = FFloat16Color(Dot);
	}
}

void UBakuNight::Out(const FVector& Foot)
{
	if (!bGathered || !List) { return; }
	const FVector2f At(FVector2D(Foot) / 100.0);
	TSet<int32> Gone;
	for (int32 k = 0; k < All.Num(); k++) { if (FVector2f::DistSquared(All[k].Foot, At) < 0.25f) { Gone.Add(k); } }
	if (!Gone.Num()) { return; }
	int32 X0 = Wide, Y0 = High, X1 = -1, Y1 = -1;
	for (const int32 k : Gone)
	{
		const FVector2f Near(All[k].At.X - Corner.X, All[k].At.Y - Corner.Y);
		for (int32 y = FMath::Max(int32((Near.Y - Far) / Side), 0); y <= FMath::Min(int32((Near.Y + Far) / Side), High - 1); y++)
		{
			for (int32 x = FMath::Max(int32((Near.X - Far) / Side), 0); x <= FMath::Min(int32((Near.X + Far) / Side), Wide - 1); x++)
			{
				TArray<int32>* Here = Reach.Find(y * Wide + x);
				if (!Here || !Here->RemoveAll([&Gone](int32 One) { return Gone.Contains(One); })) { continue; }
				Write(x, y);
				X0 = FMath::Min(X0, x); X1 = FMath::Max(X1, x); Y0 = FMath::Min(Y0, y); Y1 = FMath::Max(Y1, y);
			}
		}
	}
	if (X1 < X0) { return; }
	// Only the squares that changed go to the graphics chip.
	Send(X0 * Most, Y0, (X1 - X0 + 1) * Most, Y1 - Y0 + 1);
	Lamps -= Gone.Num();
}

void UBakuNight::Send(int32 X, int32 Y, int32 W, int32 H)
{
	FFloat16Color* Part = new FFloat16Color[W * H];
	for (int32 y = 0; y < H; y++) { FMemory::Memcpy(Part + y * W, &Dots[(Y + y) * Wide * Most + X], W * sizeof(FFloat16Color)); }
	FUpdateTextureRegion2D* Region = new FUpdateTextureRegion2D(X, Y, 0, 0, W, H);
	List->UpdateTextureRegions(0, 1, Region, W * sizeof(FFloat16Color), sizeof(FFloat16Color), reinterpret_cast<uint8*>(Part),
		[](uint8* Data, const FUpdateTextureRegion2D* Regions) { delete[] reinterpret_cast<FFloat16Color*>(Data); delete Regions; });
}

void UBakuNight::Traffic()
{
	const APlayerController* Player = GetWorld()->GetFirstPlayerController();
	const ABakuDrivePawn* Own = Player ? First<ABakuDrivePawn>(GetWorld()) : nullptr;
	const UBakuTraffic* Cars = Own ? Own->GetTraffic() : nullptr;
	if (!Cars || Wide * Most < MostCars * 2) { return; }
	FVector Eye;
	FRotator Look;
	Player->GetPlayerViewPoint(Eye, Look);
	TArray<TPair<FVector, FVector>> Noses;
	Cars->Noses(Eye, 16000.0, Noses);
	Noses.Sort([&Eye](const TPair<FVector, FVector>& A, const TPair<FVector, FVector>& B) { return FVector::DistSquared(A.Key, Eye) < FVector::DistSquared(B.Key, Eye); });
	const int32 Num = FMath::Min(Noses.Num(), MostCars);
	// Half numbers are exact only near zero, so the places are counted from the eye.
	for (int32 i = 0; i < Num; i++)
	{
		const FVector At = (Noses[i].Key - Eye) / 100.0, Way = Noses[i].Value;
		Dots[High * Wide * Most + i * 2] = FFloat16Color(FLinearColor(At.X, At.Y, At.Z, 1.0f));
		Dots[High * Wide * Most + i * 2 + 1] = FFloat16Color(FLinearColor(Way.X, Way.Y, Way.Z, 1.0f));
	}
	if (Num) { Send(0, High, Num * 2, 1); }
	Paint->SetVectorParameterValue(TEXT("Cars"), FLinearColor(Eye.X / 100.0, Eye.Y / 100.0, Eye.Z / 100.0, Num));
}

void UBakuNight::Headlights()
{
	const APlayerController* Player = GetWorld()->GetFirstPlayerController();
	ABakuDrivePawn* Car = Player ? Cast<ABakuDrivePawn>(Player->GetPawn()) : nullptr;
	if (!Beams.Num())
	{
		if (!Car) { return; }
		for (int32 i = 0; i < 2; i++)
		{
			USpotLightComponent* Beam = NewObject<USpotLightComponent>(Car);
			Beam->SetMobility(EComponentMobility::Movable);
			Beam->SetIntensityUnits(ELightUnits::Candelas);
			Beam->SetAttenuationRadius(9000.0f);
			Beam->SetInnerConeAngle(3.0f);
			Beam->SetOuterConeAngle(31.0f);
			Beam->SetSourceRadius(6.0f);
			Beam->SetLightColor(Of(255, 246, 232));
			// One of the two throws the shadows: they lie on top of each other from ten metres on.
			Beam->SetCastShadows(i == 0);
			Beam->SetupAttachment(Car->GetMesh());
			Beam->SetRelativeLocationAndRotation(FVector(222.0, i ? 66.0 : -66.0, 66.0), FRotator(-2.5, i ? 1.5 : -1.5, 0.0));
			Beam->RegisterComponent();
			Beams.Add(Beam);
		}
		UStaticMesh* Shape = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Vehicles/SportsCar/SM_SportsCar_Glass.SM_SportsCar_Glass"));
		UMaterialInterface* Light = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Night/M_CarLamps.M_CarLamps"));
		if (Shape && Light)
		{
			Glasses = NewObject<UStaticMeshComponent>(Car);
			Glasses->SetStaticMesh(Shape);
			Glasses->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Glasses->SetCastShadow(false);
			Glasses->ComponentTags.Add(TEXT("Lamp"));
			Glasses->SetupAttachment(Car->GetMesh());
			Glasses->SetRelativeScale3D(FVector(1.002));
			Glasses->RegisterComponent();
			Shining = Glasses->CreateDynamicMaterialInstance(0, Light);
			if (UStaticMesh* Ball = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Night/TailLamp.TailLamp")))
			{
				for (const double Flank : { -1.0, 1.0 })
				{
					UStaticMeshComponent* Tail = NewObject<UStaticMeshComponent>(Car);
					Tail->SetStaticMesh(Ball);
					Tail->SetCollisionEnabled(ECollisionEnabled::NoCollision);
					Tail->SetCastShadow(false);
					Tail->ComponentTags.Add(TEXT("Lamp"));
					Tail->SetupAttachment(Car->GetMesh());
					Tail->SetRelativeLocationAndRotation(FVector(-204.0, 72.0 * Flank, 40.5), FRotator(0.0, -14.0 * Flank, 0.0));
					Tail->SetRelativeScale3D(FVector(0.03, 0.135, 0.16));
					Tail->RegisterComponent();
					Tail->CreateDynamicMaterialInstance(0, Light);
					Tails.Add(Tail);
				}
			}
		}
	}
	for (USpotLightComponent* Beam : Beams) { if (Beam) { Beam->SetIntensity(340.0f * Dark() * Lamp); Beam->SetVisibility(Dark() * Lamp > 0.01f); } }
	const ABakuDrivePawn* Own = Glasses && Shining ? Cast<ABakuDrivePawn>(Glasses->GetOwner()) : nullptr;
	if (!Own) { return; }
	// Another car has other lamps.
	const float Brake = Own->GetVelocity().Size() > 100.0 || Dark() > 0.0f ? Own->GetDriving()->BrakePressed() : 0.0f;
	const bool bOwn = Own->GetBody()->Worn().Kind == INDEX_NONE && (Dark() > 0.01f || Brake > 0.05f) && !Own->IsHidden();
	Glasses->SetVisibility(bOwn);
	if (bOwn) { Shining->SetVectorParameterValue(TEXT("Power"), FLinearColor(Dark() * Lamp, Brake, 0.0f, 0.0f)); }
	for (UStaticMeshComponent* Tail : Tails)
	{
		Tail->SetVisibility(bOwn);
		if (UMaterialInstanceDynamic* Red = bOwn ? Cast<UMaterialInstanceDynamic>(Tail->GetMaterial(0)) : nullptr) { Red->SetVectorParameterValue(TEXT("Power"), FLinearColor(Dark() * Lamp, Brake, 1.0f, 0.0f)); }
	}
}
