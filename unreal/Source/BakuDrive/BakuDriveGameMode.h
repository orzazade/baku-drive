// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "BakuDriveGameMode.generated.h"

UCLASS(abstract)
class ABakuDriveGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	ABakuDriveGameMode();

	virtual void InitGame(const FString& MapName, const FString& Options, FString& ErrorMessage) override;
};



