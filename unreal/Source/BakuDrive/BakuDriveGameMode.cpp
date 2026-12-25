// Copyright Epic Games, Inc. All Rights Reserved.

#include "BakuDriveGameMode.h"
#include "BakuDrivePlayerController.h"
#include "Engine/Engine.h"

ABakuDriveGameMode::ABakuDriveGameMode()
{
	PlayerControllerClass = ABakuDrivePlayerController::StaticClass();
}

void ABakuDriveGameMode::InitGame(const FString& MapName, const FString& Options, FString& ErrorMessage)
{
	Super::InitGame(MapName, Options, ErrorMessage);
	// Unreal writes its own warnings in red over the picture, now that the light works without rays and it wants them back. They stay in the log.
	GAreScreenMessagesEnabled = false;
}
