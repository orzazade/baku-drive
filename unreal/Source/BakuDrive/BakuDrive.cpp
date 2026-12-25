// Copyright Epic Games, Inc. All Rights Reserved.

#include "BakuDrive.h"
#include "Misc/Paths.h"
#include "Modules/ModuleManager.h"

IMPLEMENT_PRIMARY_GAME_MODULE( FDefaultGameModuleImpl, BakuDrive, "BakuDrive" );

DEFINE_LOG_CATEGORY(LogBakuDrive)

FString BakuFile(const TCHAR* Name) { return FPaths::ProjectContentDir() / TEXT("City/Data") / Name; }
