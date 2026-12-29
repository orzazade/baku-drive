#include "BakuSounds.h"
#include "BakuDrive.h"
#include "BakuEcho.h"
#include "HAL/FileManager.h"
#include "Components/AudioComponent.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "TimerManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Sound/SoundWaveProcedural.h"

namespace BakuSounds
{
	int32 Played = 0;

	static const TMap<FString, TArray<TArray<uint8>>>& All()
	{
		static TMap<FString, TArray<TArray<uint8>>> Kinds;
		static bool bRead = false;
		if (!bRead)
		{
			bRead = true;
			const FString Folder = FPaths::ProjectContentDir() / TEXT("Sounds");
			TArray<FString> Files;
			IFileManager::Get().FindFiles(Files, *(Folder / TEXT("*.wav")), true, false);
			Files.Sort();
			for (const FString& File : Files)
			{
				TArray<uint8> Raw;
				if (!FFileHelper::LoadFileToArray(Raw, *(Folder / File)) || Raw.Num() < 1000) { continue; }
				// The sound itself comes after the word "data" and four bytes with its length.
				int32 At = 12;
				while (At + 8 < Raw.Num() && FMemory::Memcmp(&Raw[At], "data", 4) != 0) { At += 8 + *reinterpret_cast<const int32*>(&Raw[At + 4]); }
				if (At + 8 >= Raw.Num()) { continue; }
				Raw.RemoveAt(0, At + 8);
				FString Kind, Rest;
				if (File.Split(TEXT("_"), &Kind, &Rest)) { Kinds.FindOrAdd(Kind).Add(MoveTemp(Raw)); }
			}
			UE_LOG(LogBakuDrive, Log, TEXT("Sounds: %d files of %d kinds"), Files.Num(), Kinds.Num());
		}
		return Kinds;
	}

	TConstArrayView<int16> Raw(const FString& Kind, int32 Which)
	{
		const TArray<TArray<uint8>>* In = All().Find(Kind);
		if (!In || !In->IsValidIndex(Which)) { return {}; }
		return MakeArrayView(reinterpret_cast<const int16*>((*In)[Which].GetData()), (*In)[Which].Num() / 2);
	}

	void Once(const UObject* World, USoundWave* Wave, float Loud, float Deep, float Seconds)
	{
		BakuEcho::Give(Wave);
		UAudioComponent* Player = UGameplayStatics::SpawnSound2D(World, Wave, Loud, Deep);
		UWorld* Where = GEngine ? GEngine->GetWorldFromContextObject(World, EGetWorldErrorMode::ReturnNull) : nullptr;
		if (!Player || !Where) { return; }
		FTimerHandle End;
		Where->GetTimerManager().SetTimer(End, FTimerDelegate::CreateWeakLambda(Player, [Player] { Player->Stop(); }), Seconds / FMath::Max(Deep, 0.2f) + 0.3f, false);
	}

	bool Keep(const UObject* World, USoundWave* Wave, TObjectPtr<UAudioComponent>& Player)
	{
		if (Player && Player->IsPlaying()) { return false; }
		if (Player) { UE_LOG(LogBakuDrive, Warning, TEXT("Sounds: a long one had stopped, it goes on")); Player->Play(); return true; }
		// First in the line when Unreal has too many at once, and it goes on while it is not heard.
		Wave->Priority = 100.0f;
		Wave->VirtualizationMode = EVirtualizationMode::PlayWhenSilent;
		Player = UGameplayStatics::SpawnSound2D(World, Wave, 0.8f, 1.0f, 0.0f, nullptr, false, false);
		return Player != nullptr;
	}

	int32 Number(const FString& Kind) { const TArray<TArray<uint8>>* In = All().Find(Kind); return In ? In->Num() : 0; }

	void Play(const UObject* World, const FString& Kind, float Loud, float Deep)
	{
		const TArray<TArray<uint8>>* In = All().Find(Kind);
		if (!In || In->IsEmpty()) { return; }
		static TMap<FString, int32> Before;
		static TMap<FString, double> When;
		// Ten hedges in a row are not ten sounds at once.
		const double Now = FPlatformTime::Seconds();
		double& Then = When.FindOrAdd(Kind);
		if (Now - Then < 0.07) { return; }
		Then = Now;
		int32& Was = Before.FindOrAdd(Kind, -1);
		int32 Which = FMath::RandRange(0, In->Num() - 1);
		if (Which == Was) { Which = (Which + 1) % In->Num(); }
		Was = Which;
		const TArray<uint8>& Raw = (*In)[Which];
		USoundWaveProcedural* Wave = NewObject<USoundWaveProcedural>();
		Wave->SetSampleRate(48000);
		Wave->NumChannels = 1;
		Wave->Duration = Raw.Num() / 96000.0f;
		Wave->bLooping = false;
		Wave->QueueAudio(Raw.GetData(), Raw.Num());
		Once(World, Wave, FMath::Clamp(Loud, 0.0f, 1.0f), Deep * FMath::FRandRange(0.94f, 1.06f), Wave->Duration);
		Played++;
	}

	void Hit(const UObject* World, float Hard, float Loud, float Deep)
	{
		Play(World, Hard < 4.0f ? TEXT("bump") : Hard < Breaks ? TEXT("knock") : TEXT("crash"), Loud, Deep);
	}
}
