// Copyright Epic Games, Inc. All Rights Reserved.

#include "BakuDriveWheelRear.h"
#include "UObject/ConstructorHelpers.h"

UBakuDriveWheelRear::UBakuDriveWheelRear()
{
	AxleType = EAxleType::Rear;
	bAffectedByHandbrake = true;
	bAffectedByEngine = true;
}