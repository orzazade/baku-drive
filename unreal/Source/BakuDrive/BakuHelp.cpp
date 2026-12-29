#include "BakuHelp.h"
#include "BakuSeat.h"
#include "BakuDrive.h"
#include "BakuBreak.h"
#include "BakuDrivePawn.h"
#include "BakuKeys.h"
#include "BakuDriving.h"
#include "BakuMetroRide.h"
#include "BakuTraffic.h"
#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "Misc/App.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"

UBakuHelp::UBakuHelp()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UBakuHelp::BeginPlay()
{
	Super::BeginPlay();
	if (FSlateApplication::IsInitialized())
	{
		Keys = MakeShared<FBakuKeys>();
		FSlateApplication::Get().RegisterInputPreProcessor(Keys);
	}
	FString Text;
	TSharedPtr<FJsonObject> City;
	if (FFileHelper::LoadFileToString(Text, *BakuFile(TEXT("city.json"))) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), City))
	{
		for (const TSharedPtr<FJsonValue>& Value : City->GetArrayField(TEXT("streets")))
		{
			const TSharedPtr<FJsonObject>& Street = Value->AsObject();
			// Yard ways count too: in the estates the next real street can be 400 m off. But a street wins when it is not much further.
			const float Extra = Street->GetStringField(TEXT("kind")) == TEXT("service") ? 6000.0f : 0.0f;
			double OneWay = 0.0;
			Street->TryGetNumberField(TEXT("one_way"), OneWay);
			const float Aside = OneWay != 0.0 ? 0.0f : FMath::Min(Street->GetNumberField(TEXT("width")) / 4.0, 1.9) * 100.0f;
			const TArray<TSharedPtr<FJsonValue>>& Points = Street->GetArrayField(TEXT("line"));
			auto Point = [&](int32 k) { const TArray<TSharedPtr<FJsonValue>>& P = Points[k]->AsArray(); return FVector(P[0]->AsNumber() * 100.0, -P[1]->AsNumber() * 100.0, P[2]->AsNumber() * 100.0); };
			TArray<FVector> Whole;
			for (int32 i = 0; i < Points.Num(); i++) { Whole.Add(Point(i)); }
			Streets.Add(Whole, Street->GetNumberField(TEXT("width")) * 100.0);
			for (int32 i = 0; i + 1 < Points.Num(); i++)
			{
				const FVector Way = (Point(i + 1) - Point(i)).GetSafeNormal2D();
				Lanes.Add({ Point(i), OneWay < 0.0 ? -Way : Way, Aside, OneWay != 0.0, Extra });
			}
		}
	}

	Streets.Ready();

	// Words are for people, not for robots and cameras. The robot on the motorcycle looks whether the right ones stand there.
	if ((FApp::IsUnattended() && !UBakuSeat::Taken() && !FParse::Param(FCommandLine::Get(), TEXT("BakuBikeTest"))) || !GEngine || !GEngine->GameViewport) { return; }
	GAreScreenMessagesEnabled = false;
	Box = SNew(SBox).HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(FMargin(0.0f, 0.0f, 0.0f, 40.0f))
	[
		SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("GenericWhiteBox")).BorderBackgroundColor(FLinearColor(0.0f, 0.0f, 0.0f, 0.65f)).Padding(FMargin(22.0f, 12.0f))
		[
			SAssignNew(Line, STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold", 17)).ColorAndOpacity(FLinearColor::White)
		]
	];
	GEngine->GameViewport->AddViewportWidgetContent(Box.ToSharedRef(), 10);
	Curtain = SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("GenericWhiteBox")).BorderBackgroundColor(FLinearColor(0.004f, 0.005f, 0.008f)).HAlign(HAlign_Center).VAlign(VAlign_Center)
	[
		SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)
		[
			SNew(STextBlock).Text(FText::FromString(TEXT("Baku"))).Font(FCoreStyle::GetDefaultFontStyle("Bold", 54)).ColorAndOpacity(FLinearColor(0.85f, 0.80f, 0.70f))
		]
		// The licences of the map ask for this to be seen.
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(FMargin(0.0f, 28.0f, 0.0f, 0.0f))
		[
			SNew(STextBlock).Justification(ETextJustify::Center).Font(FCoreStyle::GetDefaultFontStyle("Regular", 11)).ColorAndOpacity(FLinearColor(0.42f, 0.41f, 0.38f))
			.Text(FText::FromString(TEXT("Baku Drive by orzazade. Free and open source: github.com/orzazade/baku-drive\nMap \u00A9 OpenStreetMap contributors, Overture Maps Foundation, Mapillary (ODbL). House heights 3D-GloBFP (CC BY 4.0).\nMade with Unreal\u00AE Engine. Unreal\u00AE is a trademark or registered trademark of Epic Games, Inc. in the United States of America and elsewhere.")))
		]
	];
	GEngine->GameViewport->AddViewportWidgetContent(Curtain.ToSharedRef(), 100);
	Say(TEXT("W  gas      S  brake      A  D  steer      Space  drift      Mouse  look      R  three seconds back      F  get out      V  other driving      T  later in the day"));
}

void UBakuHelp::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Keys && FSlateApplication::IsInitialized()) { FSlateApplication::Get().UnregisterInputPreProcessor(Keys); }
	if (Curtain && GEngine && GEngine->GameViewport) { GEngine->GameViewport->RemoveViewportWidgetContent(Curtain.ToSharedRef()); }
	if (Box && GEngine && GEngine->GameViewport) { GEngine->GameViewport->RemoveViewportWidgetContent(Box.ToSharedRef()); }
	Super::EndPlay(Reason);
}

void UBakuHelp::Say(const FString& Words)
{
	if (!Box) { return; }
	Line->SetText(FText::FromString(Words));
	Box->SetVisibility(Words.IsEmpty() ? EVisibility::Collapsed : EVisibility::HitTestInvisible);
}

void UBakuHelp::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	if (Curtain)
	{
		// The first pictures take a second each. Three seconds of quick ones after them bring everything near the car.
		Since = ++Pictures > 5 ? Since + FMath::Min(Delta, 0.1f) : 0.0f;
		const float Gone = FMath::Clamp((Since - 3.0f) / 0.9f, 0.0f, 1.0f);
		Curtain->SetRenderOpacity(1.0f - Gone);
		if (Gone >= 1.0f) { GEngine->GameViewport->RemoveViewportWidgetContent(Curtain.ToSharedRef()); Curtain.Reset(); }
	}
	if (!Box) { return; }
	const ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	Clock += Delta;
	// Behind the wheel there is one offer: the metro beside the road, unless he races past it.
	if (Car->IsDriven() || Car->Rides()) { Offered = Car->Here()->GetVelocity().Size() < 1700.0 ? UBakuMetroRide::Hint(Car->Here(), true) : FString(); }
	const bool bPushing = Car->IsDriven() && Car->GetDriving()->IsPushing();
	if (!bPushing || FVector::Dist(Was, Car->GetActorLocation()) > 120.0) { Trying = 0.0f; Was = Car->GetActorLocation(); }
	else { Trying += Delta; }
	if (Trying > 2.5f) { Say(TEXT("Stuck?   R  three seconds back")); Clock = 9.0f; bStuck = true; }
	else if (bStuck && Trying == 0.0f) { bStuck = false; Say(Offered); Clock = 13.0f; }
	else if (Clock > 12.0f) { Say(Offered); }	// what was told before stands its five seconds: his own car is always near when he has just got out
}

bool UBakuHelp::RoadNear(const FVector& At, float Yaw, FTransform& Spot, float Skip) const
{
	TArray<TPair<double, int32>> Near;
	for (int32 i = 0; i < Lanes.Num(); i++)
	{
		const double Far = FVector::Dist(Lanes[i].At, At);
		if (Far >= Skip && Far < 40000.0) { Near.Emplace(Far + Lanes[i].Extra, i); }
	}
	Near.Sort([](const TPair<double, int32>& A, const TPair<double, int32>& B) { return A.Key < B.Key; });
	FCollisionQueryParams Exact(NAME_None, true, GetOwner());
	const FVector Looks = FRotator(0.0, Yaw, 0.0).Vector();
	const UBakuBreak* Breaks = CastChecked<ABakuDrivePawn>(GetOwner())->GetBreaks();
	const UBakuTraffic* Street = CastChecked<ABakuDrivePawn>(GetOwner())->GetTraffic();
	// First a place with 9 m free in front of the car, so one can really drive on. Only if there is none, one where it just fits.
	for (const double Ahead : { 900.0, 250.0 })
	{
		for (int32 k = 0; k < FMath::Min(Near.Num(), 200); k++)
		{
			const FLane& Lane = Lanes[Near[k].Value];
			const FVector Way = !Lane.bOneWay && FVector::DotProduct(Lane.Way, Looks) < 0.0 ? -Lane.Way : Lane.Way;
			// Its own lane, else the middle of the street, else the other lane: cars may be parked on either side.
			for (const double Side : { 1.0, 0.0, -1.0 })
			{
				if (Side != 1.0 && Lane.Aside < 1.0f) { continue; }
				const FVector Mid = Lane.At + FVector(-Way.Y, Way.X, 0.0) * Lane.Aside * Side;
				FHitResult Floor, Thing;
				if (!GetWorld()->LineTraceSingleByChannel(Floor, Mid + FVector(0.0, 0.0, 250.0), Mid - FVector(0.0, 0.0, 250.0), ECC_Visibility, Exact) || Floor.ImpactNormal.Z < 0.9) { continue; }
				// The roof of a parked car is flat too, and no road.
				if (Street && (Street->Parks(Floor.GetComponent()) || Street->Owns(Floor.GetComponent()))) { continue; }
				const FVector High = Floor.ImpactPoint + FVector(0.0, 0.0, 110.0);
				const FQuat Turn = Way.ToOrientationQuat();
				if (GetWorld()->SweepSingleByChannel(Thing, High - Way * 50.0, High + Way * Ahead, Turn, ECC_Vehicle, FCollisionShape::MakeBox(FVector(240.0, 105.0, 55.0)), Exact)) { continue; }
				if (!Breaks->Clear(High - Way * 290.0, High + Way * (Ahead + 240.0), 115.0)) { continue; }
				Spot = FTransform(Turn, Floor.ImpactPoint + FVector(0.0, 0.0, 45.0));
				return true;
			}
		}
	}
	return false;
}
