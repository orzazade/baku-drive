#include "BakuSeat.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerInput.h"
#include "HAL/FileManager.h"
#include "InputKeyEventArgs.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"

namespace
{
	constexpr float Longest = 10.0f;	// s of one move
	/** The words for keys that have another name in Unreal. */
	const TMap<FString, FKey>& Names()
	{
		static const TMap<FString, FKey> All = {
			{ TEXT("shift"), EKeys::LeftShift }, { TEXT("ctrl"), EKeys::LeftControl }, { TEXT("space"), EKeys::SpaceBar }, { TEXT("enter"), EKeys::Enter }, { TEXT("escape"), EKeys::Escape }, { TEXT("tab"), EKeys::Tab },
			{ TEXT("up"), EKeys::Up }, { TEXT("down"), EKeys::Down }, { TEXT("left"), EKeys::Left }, { TEXT("right"), EKeys::Right }, { TEXT("click"), EKeys::LeftMouseButton }, { TEXT("rightclick"), EKeys::RightMouseButton },
			{ TEXT("wheel:up"), EKeys::MouseScrollUp }, { TEXT("wheel:down"), EKeys::MouseScrollDown },
			{ TEXT("pad:a"), EKeys::Gamepad_FaceButton_Bottom }, { TEXT("pad:b"), EKeys::Gamepad_FaceButton_Right }, { TEXT("pad:x"), EKeys::Gamepad_FaceButton_Left }, { TEXT("pad:y"), EKeys::Gamepad_FaceButton_Top },
			{ TEXT("pad:lb"), EKeys::Gamepad_LeftShoulder }, { TEXT("pad:rb"), EKeys::Gamepad_RightShoulder }, { TEXT("pad:up"), EKeys::Gamepad_DPad_Up }, { TEXT("pad:down"), EKeys::Gamepad_DPad_Down },
			{ TEXT("pad:left"), EKeys::Gamepad_DPad_Left }, { TEXT("pad:right"), EKeys::Gamepad_DPad_Right }, { TEXT("pad:start"), EKeys::Gamepad_Special_Right }, { TEXT("pad:back"), EKeys::Gamepad_Special_Left } };
		return All;
	}
}

bool UBakuSeat::Taken()
{
	static const bool bTaken = FCString::Stristr(FCommandLine::Get(), TEXT("-BakuSeat=")) != nullptr;
	return bTaken;
}

UBakuSeat::UBakuSeat()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.bTickEvenWhenPaused = true;
}

void UBakuSeat::BeginPlay()
{
	Super::BeginPlay();
	// Whoever works at this computer moves the mouse: that is not the player here. What the seat sends goes past this door.
	if (GEngine && GEngine->GameViewport) { GEngine->GameViewport->SetIgnoreInput(true); }
	FParse::Value(FCommandLine::Get(), TEXT("BakuSeat="), Folder);
	IFileManager::Get().MakeDirectory(*(Folder / TEXT("pictures")), true);
}

/** Turns the words of a move into steps. Gives back what it did not understand. */
FString UBakuSeat::Read(const FString& Words)
{
	Steps.Reset(); Whole = 0.0f;
	TArray<FString> Parts;
	Words.ParseIntoArray(Parts, TEXT(","));
	for (FString& Part : Parts)
	{
		Part.TrimStartAndEndInline();
		TArray<FString> Bits;
		Part.ParseIntoArrayWS(Bits);
		if (Bits.IsEmpty()) { continue; }
		FStep One;
		if (Bits.Num() > 2 || (Bits.Num() == 2 && !Bits[1].IsNumeric())) { return Part; }
		if (Bits.Num() == 2) { One.Long = FMath::Max(FCString::Atof(*Bits[1]), 0.05f); }
		TArray<FString> Things;
		Bits[0].ParseIntoArray(Things, TEXT("+"));
		for (const FString& Thing : Things)
		{
			TArray<FString> Of;
			Thing.ToLower().ParseIntoArray(Of, TEXT(":"));
			if (Of.IsEmpty()) { return Part; }
			if (Of[0] == TEXT("wait")) { if (Bits.Num() < 2) { One.Long = 1.0f; } continue; }
			if (Of.Num() == 3 && Of[1].IsNumeric() && Of[2].IsNumeric())
			{
				const float A = FCString::Atof(*Of[1]), B = FCString::Atof(*Of[2]);
				// Up is less, as on a screen.
				if (Of[0] == TEXT("mouse")) { One.Mouse = FVector2D(A, -B); if (Bits.Num() < 2) { One.Long = 0.3f; } continue; }
				if (Of[0] == TEXT("stick")) { One.Sticks.Append({ { EKeys::Gamepad_LeftX, A }, { EKeys::Gamepad_LeftY, -B } }); continue; }
				if (Of[0] == TEXT("look")) { One.Sticks.Append({ { EKeys::Gamepad_RightX, A }, { EKeys::Gamepad_RightY, -B } }); continue; }
			}
			if (Thing.ToLower() == TEXT("pad:rt")) { One.Sticks.Add({ EKeys::Gamepad_RightTriggerAxis, 1.0f }); continue; }
			if (Thing.ToLower() == TEXT("pad:lt")) { One.Sticks.Add({ EKeys::Gamepad_LeftTriggerAxis, 1.0f }); continue; }
			const FKey* Known = Names().Find(Thing.ToLower());
			const FKey Key = Known ? *Known : FKey(*(Thing.Len() == 1 ? Thing.ToUpper() : Thing));
			if (!Key.IsValid()) { return Part; }
			One.Keys.Add(Key);
		}
		Whole += One.Long;
		Steps.Add(MoveTemp(One));
	}
	return Steps.IsEmpty() ? TEXT("nothing") : Whole > Longest + 0.01f ? TEXT("too long: ten seconds at most") : FString();
}

void UBakuSeat::Send(const FKey& Key, EInputEvent Event, float Much, float Delta)
{
	APlayerController* Who = GetWorld()->GetFirstPlayerController();
	if (!Who || !GEngine->GameViewport) { return; }
	const FInputDeviceId Device = FInputDeviceId::CreateFromInternalId(0);
	FViewport* On = GEngine->GameViewport->Viewport;
	Who->InputKey(Event == IE_Axis ? FInputKeyEventArgs(On, Device, Key, Much, Delta, 1, FPlatformTime::Cycles64()) : FInputKeyEventArgs(On, Device, Key, Event, FPlatformTime::Cycles64()));
}

void UBakuSeat::Picture()
{
	Pictures.Add(Folder / TEXT("pictures") / FString::Printf(TEXT("%03d_%d.png"), Turn, Pictures.Num() + 1));
	FScreenshotRequest::RequestScreenshot(Pictures.Last(), true, false);
}

void UBakuSeat::Answer(const FString& Words)
{
	FFileHelper::SaveStringToFile(Words, *(Folder / TEXT("answer.new")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
	IFileManager::Get().Move(*(Folder / TEXT("answer.txt")), *(Folder / TEXT("answer.new")), true);
}

/** Between two moves the city stands still, and the computer rests. */
void UBakuSeat::Stop(bool bStop)
{
	UGameplayStatics::SetGamePaused(this, bStop);
	if (GEngine) { GEngine->SetMaxFPS(bStop ? 8.0f : 60.0f); }
}

void UBakuSeat::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	Clock += Delta;
	if (What == EWhat::Wakes)
	{
		// The curtain goes up some four seconds after the first quick pictures.
		if (GetWorld()->GetTimeSeconds() < 9.0f) { return; }
		Pictures.Reset(); Picture(); What = EWhat::Shows; Rests = 0.0f;
		return;
	}
	if (What == EWhat::Shows)
	{
		// The picture first, then the game stands still, then the answer.
		if (Rests == 0.0f) { Rests = 0.001f; return; }
		if (!GetWorld()->IsPaused()) { Stop(true); }
		if (!IFileManager::Get().FileExists(*Pictures.Last()) && (Rests += Delta) < 8.0f) { return; }
		FString Words = FString::Printf(TEXT("minutes played: %.1f\n"), Total / 60.0f);
		for (const FString& One : Pictures) { Words += One + TEXT("\n"); }
		Answer(Words);
		What = EWhat::Waits; Clock = 0.0f;
		return;
	}
	if (What == EWhat::Waits)
	{
		if (Clock < 0.1f) { return; }
		Clock = 0.0f;
		const FString File = Folder / TEXT("move.txt");
		FString Words;
		if (!IFileManager::Get().FileExists(*File) || !FFileHelper::LoadFileToString(Words, *File)) { return; }
		IFileManager::Get().Delete(*File);
		Words.TrimStartAndEndInline();
		if (Words == TEXT("quit")) { Answer(TEXT("closed\n")); FPlatformMisc::RequestExit(false); return; }
		if (const FString Not = Read(Words); !Not.IsEmpty()) { Answer(TEXT("not understood: ") + Not + TEXT("\n")); return; }
		Turn++; Now = 0; Played = 0.0f; Shot = Whole > 3.0f ? Whole / 3.0f : Whole > 1.2f ? Whole / 2.0f : 100.0f; Pictures.Reset();
		What = EWhat::Plays;
		Stop(false);
		Clock = -1.0f;	// the first picture of a move only wakes the game
		return;
	}
	// A slow picture must not swallow a tap.
	const float Goes = FMath::Min(Delta, 0.05f);
	if (Clock < 0.0f) { Clock = 0.0f; for (const FKey& Key : Steps[0].Keys) { Send(Key, IE_Pressed); } return; }
	Played += Goes; Total += Goes;
	const FStep& One = Steps[Now];
	for (const FKey& Key : One.Keys) { if (Key != EKeys::MouseScrollUp && Key != EKeys::MouseScrollDown) { Send(Key, IE_Repeat); } }
	// Not in the picture in which it is let go: the game adds both up, and the gas stayed pressed for good.
	if (Clock < One.Long) { for (const TPair<FKey, float>& Stick : One.Sticks) { Send(Stick.Key, IE_Axis, Stick.Value, Goes); } }
	if (!One.Mouse.IsZero())
	{
		const float Part = FMath::Min(Goes, One.Long - Clock + Goes) / One.Long;
		Send(EKeys::MouseX, IE_Axis, One.Mouse.X * Part, Goes); Send(EKeys::MouseY, IE_Axis, One.Mouse.Y * Part, Goes);
	}
	if (Clock < One.Long)
	{
		if (Played > Shot && Played < Whole - 0.4f) { Shot += Whole / 3.0f; Picture(); }
		return;
	}
	Clock = 0.0f;
	for (const FKey& Key : One.Keys) { Send(Key, IE_Released); }
	for (const TPair<FKey, float>& Stick : One.Sticks) { Send(Stick.Key, IE_Axis, 0.0f, Goes); }
	if (++Now < Steps.Num()) { for (const FKey& Key : Steps[Now].Keys) { Send(Key, IE_Pressed); } return; }
	Picture(); What = EWhat::Shows; Rests = 0.0f;
}
