#include "BakuPhotographer.h"
#include "BakuCrowd.h"
#include "BakuDrive.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkyLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformMisc.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "RHI.h"
#include "UnrealClient.h"

namespace
{
	constexpr float Settle = 3.0f;	// light and sharpness need a few seconds after a jump
	constexpr float Save = 0.5f;
	constexpr float Calm = 1.5f;	// after a jump, before the speed counts
	constexpr float Count = 2.0f;
}

UBakuPhotographer::UBakuPhotographer()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UBakuPhotographer::BeginPlay()
{
	Super::BeginPlay();
	FString File;
	TArray<FString> Lines;
	FParse::Value(FCommandLine::Get(), TEXT("BakuViews="), File);
	FParse::Value(FCommandLine::Get(), TEXT("BakuShots="), Folder);
	FFileHelper::LoadFileToStringArray(Lines, *File);
	for (const FString& Line : Lines)
	{
		TArray<FString> W;
		// Name, eye, where it looks to, and if wanted how many degrees wide: so it can stand where a real photo was taken.
		if (Line.ParseIntoArray(W, TEXT(" ")) < 7) { continue; }
		const auto At = [&W](int32 i) { return FVector(FCString::Atod(*W[i]), -FCString::Atod(*W[i + 1]), FCString::Atod(*W[i + 2])) * 100.0; };
		Views.Add({ W[0], At(1), At(4), W.Num() > 7 ? FCString::Atof(*W[7]) : 80.0f });
	}
	UE_LOG(LogTemp, Display, TEXT("BakuPhotographer: %d views from %s"), Views.Num(), *File);
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuTry="), File))
	{
		Lines.Reset();
		FFileHelper::LoadFileToStringArray(Lines, *File);
		Tries.Add({ TEXT("as it is"), {} });
		for (const FString& Line : Lines)
		{
			FString Name, All, Setting, Value;
			TArray<FString> Each;
			if (!Line.Split(TEXT(":"), &Name, &All)) { continue; }
			FTry& One = Tries.Add_GetRef({ Name, {} });
			All.ParseIntoArray(Each, TEXT(";"));
			for (const FString& W : Each) { if (W.TrimStartAndEnd().Split(TEXT(" "), &Setting, &Value)) { One.Settings.Emplace(Setting, Value); } }
		}
	}
	// Other values for the sky, the haze or the sun, to try without a new city: -BakuSet="ExponentialHeightFogComponent.FogCutoffDistance=5000000;DirectionalLightComponent.Intensity=9".
	FString Sets;
	TArray<FString> Each;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuSet="), Sets, false)) { Sets.ParseIntoArray(Each, TEXT(";")); }
	for (const FString& One : Each)
	{
		FString What, Kind, Name, Value;
		int32 Changed = 0;
		if (One.Split(TEXT("="), &What, &Value) && What.Split(TEXT("."), &Kind, &Name))
		{
			for (TActorIterator<AActor> It(GetWorld()); It; ++It)
			{
				// Colours and exposure belong to the thing itself, "PostProcessVolume.Settings=(bOverride_VignetteIntensity=True,VignetteIntensity=0.3)": what is not named stays.
				if (It->GetClass()->GetName() == Kind)
				{
					const FProperty* Own = It->GetClass()->FindPropertyByName(FName(*Name));
					Changed += Own && Own->ImportText_InContainer(*Value, *It, *It, PPF_None) ? 1 : 0;
				}
				for (UActorComponent* Part : It->GetComponents())
				{
					if (!Part || Part->GetClass()->GetName() != Kind) { continue; }
					const FProperty* Property = Part->GetClass()->FindPropertyByName(FName(*Name));
					if (!Property || !Property->ImportText_InContainer(*Value, Part, Part, PPF_None)) { continue; }
					// The sun turns only when its place is worked out again.
					if (USceneComponent* Placed = Cast<USceneComponent>(Part)) { Placed->UpdateComponentToWorld(); }
					Part->MarkRenderStateDirty();
					Changed++;
				}
			}
		}
		UE_LOG(LogTemp, Display, TEXT("BakuPhotographer: %s in %d places"), *One, Changed);
	}
	// The light that comes up from the ground, to try: "0.3,0.23,0.16".
	FString Ground;
	TArray<FString> Rgb;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuGround="), Ground, false) && Ground.ParseIntoArray(Rgb, TEXT(",")) == 3)
	{
		for (TActorIterator<ASkyLight> It(GetWorld()); It; ++It)
		{
			It->GetLightComponent()->bLowerHemisphereIsBlack = true;
			It->GetLightComponent()->SetLowerHemisphereColor(FLinearColor(FCString::Atof(*Rgb[0]), FCString::Atof(*Rgb[1]), FCString::Atof(*Rgb[2])));
			It->GetLightComponent()->MarkRenderStateDirty();
		}
	}
	Camera = GetWorld()->SpawnActor<ACameraActor>();
	Camera->GetCameraComponent()->SetFieldOfView(80.0f);
	Camera->GetCameraComponent()->bConstrainAspectRatio = false;
	// The first picture waits longer: the city is still being loaded.
	Clock = -8.0f;
	Aim();
}

void UBakuPhotographer::Aim()
{
	if (!Views.IsValidIndex(Now)) { FPlatformMisc::RequestExit(false); return; }
	Camera->SetActorLocationAndRotation(Views[Now].Eye, (Views[Now].To - Views[Now].Eye).Rotation());
	Camera->GetCameraComponent()->SetFieldOfView(Views[Now].Wide);
}

void UBakuPhotographer::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	if (!Views.IsValidIndex(Now)) { return; }
	APlayerController* Player = GetWorld()->GetFirstPlayerController();
	if (Player && Player->GetViewTarget() != Camera) { Player->SetViewTarget(Camera); }
	Clock += Delta;
	if (!Tries.IsEmpty()) { Measure(Delta); return; }
	if (!bShot && Clock > Settle)
	{
		UE_LOG(LogTemp, Display, TEXT("BakuPhotographer: picture of %s at %.3f s"), *Views[Now].Name, GetWorld()->GetTimeSeconds());
		FScreenshotRequest::RequestScreenshot(Folder / Views[Now].Name + TEXT(".png"), false, false);
		bShot = true;
	}
	else if (bShot && Clock > Settle + Save)
	{
		Clock = 0.0f; bShot = false; Now++;
		Aim();
	}
}

int32 UBakuPhotographer::Hide(const FString& Names, bool bHide)
{
	TArray<FString> Starts;
	Names.ParseIntoArray(Starts, TEXT(","));
	int32 Found = 0;
	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
	{
		for (UActorComponent* Part : It->GetComponents())
		{
			UStaticMeshComponent* Shape = Cast<UStaticMeshComponent>(Part);
			if (!Shape || !Shape->GetStaticMesh()) { continue; }
			const FString Path = Shape->GetStaticMesh()->GetPathName();
			if (!Starts.ContainsByPredicate([&Path](const FString& S) { return Path.Contains(TEXT("/") + S.TrimStartAndEnd()); })) { continue; }
			Shape->SetVisibility(!bHide);
			Found++;
		}
	}
	return Found;
}

void UBakuPhotographer::Measure(float Delta)
{
	if (Clock < Calm) { return; }
	Pictures++;
	Chip += FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles(0));
	if (Clock < Calm + Count) { return; }
	Table += FString::Printf(TEXT("%s|%s|%.1f|%.1f\n"), *Tries[Trying].Name, *Views[Now].Name, Pictures / (Clock - Calm), Chip / Pictures);
	Clock = 0.0f; Pictures = 0; Chip = 0.0;
	if (++Now < Views.Num()) { Aim(); return; }
	// The next settings; the ones before go back to what they were.
	for (const TPair<FString, FString>& Old : Undo)
	{
		if (Old.Key == TEXT("hide")) { Hide(Old.Value, false); }
		else { IConsoleManager::Get().FindConsoleVariable(*Old.Key)->Set(*Old.Value, ECVF_SetByConsole); }
	}
	Undo.Reset();
	if (++Trying < Tries.Num())
	{
		for (const TPair<FString, FString>& New : Tries[Trying].Settings)
		{
			// "hide Balconies,Lamp" is not a setting: shapes whose name or kit starts like this are gone for this round, to find the one that costs so much.
			if (New.Key == TEXT("hide"))
			{
				Table += FString::Printf(TEXT("%s: %d hidden\n"), *Tries[Trying].Name, Hide(New.Value, true));
				Undo.Emplace(New.Key, New.Value);
				continue;
			}
			// "far 900": how far away small shapes are still drawn, see ABakuCrowd::SetFar. It stays for the rounds after.
			if (New.Key == TEXT("far")) { for (TActorIterator<ABakuCrowd> It(GetWorld()); It; ++It) { It->SetFar(FCString::Atof(*New.Value)); } continue; }
			// "run ProfileGPU" writes into the log what each step of the next picture costs.
			if (New.Key == TEXT("run")) { GetWorld()->GetFirstPlayerController()->ConsoleCommand(New.Value); continue; }
			IConsoleVariable* Setting = IConsoleManager::Get().FindConsoleVariable(*New.Key);
			if (!Setting) { Table += FString::Printf(TEXT("no setting called %s\n"), *New.Key); continue; }
			Undo.Emplace(New.Key, Setting->GetString());
			Setting->Set(*New.Value, ECVF_SetByConsole);
		}
		Now = 0; Aim();
		return;
	}
	FFileHelper::SaveStringToFile(Table, *(Folder / TEXT("speed.txt")));
	Aim();
}
