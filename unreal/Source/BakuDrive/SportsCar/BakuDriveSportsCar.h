// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "BakuDrivePawn.h"
#include "BakuDriveSportsCar.generated.h"

/**
 *  Sports car wheeled vehicle implementation
 */
UCLASS(abstract)
class ABakuDriveSportsCar : public ABakuDrivePawn
{
	GENERATED_BODY()
	
public:

	ABakuDriveSportsCar();
};
