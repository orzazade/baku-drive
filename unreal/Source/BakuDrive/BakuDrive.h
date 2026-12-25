// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"

/** Main log category used across the project */
DECLARE_LOG_CATEGORY_EXTERN(LogBakuDrive, Log, All);

/** A plain file that came with the city: streets, map picture, letters. */
FString BakuFile(const TCHAR* Name);