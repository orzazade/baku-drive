// Copyright Epic Games, Inc. All Rights Reserved.

#include "BakuDriveWheelFront.h"
#include "UObject/ConstructorHelpers.h"

UBakuDriveWheelFront::UBakuDriveWheelFront()
{
	AxleType = EAxleType::Front;
	bAffectedBySteering = true;
	MaxSteerAngle = 40.f;
}