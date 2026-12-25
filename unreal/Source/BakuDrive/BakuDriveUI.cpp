// Copyright Epic Games, Inc. All Rights Reserved.


#include "BakuDriveUI.h"
#include "Blueprint/WidgetTree.h"
#include "Components/TextBlock.h"

void UBakuDriveUI::NativeConstruct()
{
	Super::NativeConstruct();
	WidgetTree->ForEachWidget([this](UWidget* Widget)
	{
		UTextBlock* Label = Cast<UTextBlock>(Widget);
		if (Label && !bIsMPH && Label->GetText().ToString().TrimStartAndEnd() == TEXT("MPH")) { Label->SetText(FText::FromString(TEXT("km/h"))); }
	});
}

void UBakuDriveUI::UpdateSpeed(float NewSpeed)
{
	// format the speed to KPH or MPH
	float FormattedSpeed = FMath::Abs(NewSpeed) * (bIsMPH ? 0.022f : 0.036f);

	// call the Blueprint handler
	OnSpeedUpdate(FormattedSpeed);
}

void UBakuDriveUI::UpdateGear(int32 NewGear)
{
	// call the Blueprint handler
	OnGearUpdate(NewGear);
}