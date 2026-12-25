#include "BakuGround.h"
#include "BakuDrive.h"
#include "Engine/LevelStreamingAlwaysLoaded.h"
#include "Engine/World.h"
#include "Misc/PackageName.h"

void UBakuGround::PostInitialize()
{
	Super::PostInitialize();
	UWorld* City = GetWorld();
	const FString Home = UWorld::RemovePIEPrefix(City->GetOutermost()->GetName());
	if (Home != TEXT("/Game/City/Baku")) { return; }
	int32 Pieces = 0;
	for (FString Name = TEXT("/Game/City/Ground_0"); FPackageName::DoesPackageExist(Name); Name = FString::Printf(TEXT("/Game/City/Ground_%d"), Pieces))
	{
		Pieces++;
		// A city from before 24 December names its ground itself.
		if (City->GetStreamingLevels().ContainsByPredicate([&](const ULevelStreaming* Other) { return Other && Other->GetWorldAssetPackageName() == Name; })) { continue; }
		// The engine waits for levels of this kind before the game begins, so the car never starts over nothing.
		ULevelStreamingAlwaysLoaded* Ground = NewObject<ULevelStreamingAlwaysLoaded>(City, NAME_None, RF_Transient);
		Ground->SetWorldAssetByPackageName(FName(*Name));
		City->AddStreamingLevel(Ground);
	}
	UE_LOG(LogBakuDrive, Display, TEXT("Ground: %d pieces"), Pieces);
	if (!Pieces) { UE_LOG(LogBakuDrive, Error, TEXT("The city has no ground, make it with tools/unreal-city.zsh")); }
}
