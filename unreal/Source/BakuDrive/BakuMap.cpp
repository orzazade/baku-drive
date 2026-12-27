#include "BakuMap.h"
#include "BakuDrive.h"
#include "BakuDrivePawn.h"
#include "BakuTraffic.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/Texture2D.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/Actor.h"
#include "ImageUtils.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Rendering/DrawElements.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SLeafWidget.h"
#include "Widgets/Text/STextBlock.h"
#include "BakuNight.h"

namespace
{
	const FLinearColor Asphalt(FColor(43, 42, 41)), Pomegranate(FColor(179, 36, 59)), Enamel(FColor(31, 78, 140));
	constexpr float Size = 230.0f;		// of the map, on a screen of 1080
	constexpr float Margin = 28.0f;
	constexpr double Patch = 50.0;		// metres

	FSlateFontInfo Letters(float Points) { return FSlateFontInfo(BakuFile(TEXT("FiraSans-Bold.ttf")), Points); }
	FIntPoint SquareOf(const FVector2D& At) { return FIntPoint(FMath::FloorToInt(At.X / Patch), FMath::FloorToInt(At.Y / Patch)); }
}

/** The disc itself: a turned piece of the picture, the rim, the N and the car. */
class SBakuMap : public SLeafWidget
{
public:

	SLATE_BEGIN_ARGS(SBakuMap) {}
	SLATE_END_ARGS()

	void Construct(const FArguments&, UTexture2D* Picture)
	{
		Paint.SetResourceObject(Picture);
		Paint.ImageSize = FVector2D(Size, Size);
	}

	/** Metres east and north of the middle of the city; the way the car looks; how many metres show from the middle to the edge; where his own car waits, if he is not in it. */
	void Show(const FVector2D& InAt, const FVector2D& InWay, float InAround, const FVector2D& InCorner, const FVector2D& InWhole, const TOptional<FVector2D>& InOwn)
	{
		Own = InOwn; At = InAt; Way = InWay; Around = InAround; Corner = InCorner; Whole = InWhole;
		Invalidate(EInvalidateWidgetReason::Paint);
	}

	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(Size, Size); }

	virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& Geometry, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override
	{
		const FVector2f Middle = FVector2f(Geometry.GetLocalSize()) / 2.0f;
		const float R = Middle.X - 2.0f;
		// The car stands below the middle: what comes is more use than what was.
		const FVector2f Car = Middle + FVector2f(0.0f, R * 0.3f);
		const float Metres = Around / R;
		const FVector2D Side(Way.Y, -Way.X);
		const FSlateRenderTransform& Turn = Geometry.GetAccumulatedRenderTransform();
		constexpr int32 Steps = 72;

		TArray<FSlateVertex> Points;
		TArray<SlateIndex> Order;
		auto Add = [&](const FVector2f& Spot, uint8 Alpha)
		{
			const FVector2f D = (Spot - Car) * Metres;
			const FVector2D World = At + Side * D.X - Way * D.Y;
			const FVector2f UV((World.X - Corner.X) / Whole.X, (Corner.Y - World.Y) / Whole.Y);
			Points.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(Turn, Spot, UV, FColor(255, 255, 255, Alpha)));
		};
		Add(Middle, 255);
		for (int32 i = 0; i < Steps; i++)
		{
			const float A = 2.0f * PI * i / Steps;
			Add(Middle + FVector2f(FMath::Cos(A), FMath::Sin(A)) * R, 255);
			const SlateIndex This = 1 + i, Then = 1 + (i + 1) % Steps;
			Order.Append({ 0, This, Then });
		}
		FSlateDrawElement::MakeCustomVerts(Out, Layer, FSlateApplication::Get().GetRenderer()->GetResourceHandle(Paint), Points, Order, nullptr, 0, 0);

		// The rim hides the corners of the disc.
		TArray<FVector2f> Rim;
		for (int32 i = 0; i <= Steps; i++) { const float A = 2.0f * PI * i / Steps; Rim.Add(Middle + FVector2f(FMath::Cos(A), FMath::Sin(A)) * R); }
		FSlateDrawElement::MakeLines(Out, Layer + 1, Geometry.ToPaintGeometry(), Rim, ESlateDrawEffect::None, Asphalt, true, 4.0f);

		// North on the rim.
		const FVector2f North = Middle + FVector2f(Side.Y, -Way.Y) * (R - 13.0f);
		const FSlateFontInfo Font = Letters(15.0f);
		const FVector2f Wide(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(TEXT("N"), Font));
		static const FSlateRoundedBoxBrush Dot(Asphalt, 11.0f);
		FSlateDrawElement::MakeBox(Out, Layer + 2, Geometry.ToPaintGeometry(FVector2f(22.0f, 22.0f), FSlateLayoutTransform(North - FVector2f(11.0f, 11.0f))), &Dot, ESlateDrawEffect::None, Asphalt);
		FSlateDrawElement::MakeText(Out, Layer + 3, Geometry.ToPaintGeometry(Wide, FSlateLayoutTransform(North - Wide / 2.0f)), FString(TEXT("N")), Font, ESlateDrawEffect::None, FLinearColor::White);

		// His own car, while he walks or drives another: a dot at its place, or on the rim on the side where it stands.
		if (Own)
		{
			const FVector2D To = Own.GetValue() - At;
			FVector2f Off = Car + FVector2f(FVector2D::DotProduct(To, Side), -FVector2D::DotProduct(To, Way)) / Metres - Middle;
			if (Off.Size() > R - 11.0f) { Off *= (R - 11.0f) / Off.Size(); }
			static const FSlateRoundedBoxBrush Mark(Pomegranate, 8.0f, FLinearColor::White, 2.5f);
			FSlateDrawElement::MakeBox(Out, Layer + 3, Geometry.ToPaintGeometry(FVector2f(16.0f, 16.0f), FSlateLayoutTransform(Middle + Off - FVector2f(8.0f, 8.0f))), &Mark, ESlateDrawEffect::None, FLinearColor::White);
		}

		// The car.
		const FVector2f Shape[4] = { Car + FVector2f(0.0f, -13.0f), Car + FVector2f(9.0f, 10.0f), Car + FVector2f(0.0f, 5.0f), Car + FVector2f(-9.0f, 10.0f) };
		Points.Reset();
		for (const FVector2f& P : Shape) { Points.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(Turn, P, FVector2f(0.5f, 0.5f), Pomegranate.ToFColor(true))); }
		const FSlateBrush* White = FCoreStyle::Get().GetBrush("GenericWhiteBox");
		FSlateDrawElement::MakeCustomVerts(Out, Layer + 4, FSlateApplication::Get().GetRenderer()->GetResourceHandle(*White), Points, { 0, 1, 2, 0, 2, 3 }, nullptr, 0, 0);
		FSlateDrawElement::MakeLines(Out, Layer + 5, Geometry.ToPaintGeometry(), TArray<FVector2f>{ Shape[0], Shape[1], Shape[2], Shape[3], Shape[0], Shape[1] }, ESlateDrawEffect::None, FLinearColor::White, true, 2.5f);
		return Layer + 5;
	}

private:

	FSlateBrush Paint;
	FVector2D At = FVector2D::ZeroVector, Way = FVector2D(0.0, 1.0), Corner = FVector2D::ZeroVector, Whole = FVector2D(1.0, 1.0);
	TOptional<FVector2D> Own;
	float Around = 130.0f;
};

UBakuMap::UBakuMap()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
}

bool UBakuMap::ReadStreets()
{
	FString Text;
	TSharedPtr<FJsonObject> Map;
	if (!FFileHelper::LoadFileToString(Text, *BakuFile(TEXT("map.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Map)) { return false; }
	const double Metres = Map->GetNumberField(TEXT("metres"));
	Corner = FVector2D(Map->GetNumberField(TEXT("west")), Map->GetNumberField(TEXT("north")));
	Whole = FVector2D(Map->GetNumberField(TEXT("width")), Map->GetNumberField(TEXT("height"))) * Metres;
	for (const TSharedPtr<FJsonValue>& Value : Map->GetArrayField(TEXT("streets")))
	{
		const int32 Name = Names.AddUnique(Value->AsObject()->GetStringField(TEXT("name")));
		FVector2D Last = FVector2D::ZeroVector;
		bool bFirst = true;
		for (const TSharedPtr<FJsonValue>& Point : Value->AsObject()->GetArrayField(TEXT("line")))
		{
			const FVector2D Here(Point->AsArray()[0]->AsNumber(), Point->AsArray()[1]->AsNumber());
			if (!bFirst)
			{
				const int32 Part = Parts.Add({ Last, Here, Name });
				Squares.AddUnique(SquareOf(Last), Part);
				Squares.AddUnique(SquareOf(Here), Part);
			}
			Last = Here; bFirst = false;
		}
	}
	return Parts.Num() > 0;
}

FString UBakuMap::StreetAt(const FVector2D& At, const FVector2D& Way) const
{
	double Best = 16.0;
	int32 Name = INDEX_NONE;
	const FIntPoint Here = SquareOf(At);
	TArray<int32> Near;
	for (int32 X = -1; X <= 1; X++) { for (int32 Y = -1; Y <= 1; Y++) { Squares.MultiFind(Here + FIntPoint(X, Y), Near); } }
	for (const int32 i : Near)
	{
		const FPart& P = Parts[i];
		// On a crossing it is the street one drives along, and the name stays until another one is clearly nearer.
		const double Across = 1.0 - FMath::Abs(FVector2D::DotProduct((P.B - P.A).GetSafeNormal(), Way));
		const double Far = FVector2D::Distance(FMath::ClosestPointOnSegment2D(At, P.A, P.B), At) + 9.0 * Across - (Names[P.Name] == Street ? 2.5 : 0.0);
		if (Far < Best) { Best = Far; Name = P.Name; }
	}
	return Name == INDEX_NONE ? FString() : Names[Name];
}

void UBakuMap::BeginPlay()
{
	Super::BeginPlay();
	if (!ReadStreets()) { UE_LOG(LogBakuDrive, Warning, TEXT("No map: City/map.json is missing")); return; }
	// The map is for people. A robot shows it only when it takes pictures.
	FString Shots;
	if ((FApp::IsUnattended() && !FParse::Value(FCommandLine::Get(), TEXT("BakuShots="), Shots)) || !FApp::CanEverRender() || !GEngine || !GEngine->GameViewport) { return; }
	Picture = FImageUtils::ImportFileAsTexture2D(BakuFile(TEXT("map.png")));
	if (!Picture) { UE_LOG(LogBakuDrive, Warning, TEXT("No map: City/map.png is missing")); return; }
	Picture->AddressX = Picture->AddressY = TA_Clamp;
	Picture->UpdateResource();

	static const FSlateRoundedBoxBrush Blue(Enamel, 4.0f, FLinearColor::White, 1.5f);
	Shown = SNew(SBox).HAlign(HAlign_Left).VAlign(VAlign_Bottom).Padding(FMargin(Margin, 0.0f, 0.0f, Margin)).Visibility(EVisibility::HitTestInvisible)
	[
		SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Left).Padding(FMargin(0.0f, 0.0f, 0.0f, 12.0f))
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().AutoWidth().Padding(FMargin(0.0f, 0.0f, 12.0f, 0.0f))
			[
				SAssignNew(Plate, SBorder).BorderImage(&Blue).Padding(FMargin(13.0f, 6.0f, 13.0f, 7.0f)).Visibility(EVisibility::Collapsed)
				[
					SAssignNew(Words, STextBlock).Font(Letters(17.0f)).ColorAndOpacity(FLinearColor::White)
				]
			]
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
			[
				SAssignNew(Clock, STextBlock).Font(Letters(17.0f)).ColorAndOpacity(FLinearColor::White).ShadowOffset(FVector2D(0.0, 1.5)).ShadowColorAndOpacity(FLinearColor(0.0f, 0.0f, 0.0f, 0.75f))
			]
		]
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Left)
		[
			SAssignNew(Disc, SBakuMap, Picture.Get())
		]
	];
	GEngine->GameViewport->AddViewportWidgetContent(Shown.ToSharedRef(), 5);
}

void UBakuMap::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Shown && GEngine && GEngine->GameViewport) { GEngine->GameViewport->RemoveViewportWidgetContent(Shown.ToSharedRef()); }
	Super::EndPlay(Reason);
}

void UBakuMap::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	if (Parts.IsEmpty()) { return; }
	const AActor* Car = CastChecked<ABakuDrivePawn>(GetOwner())->Here();
	const FVector Place = Car->GetActorLocation() / 100.0, Ahead = Car->GetActorForwardVector().GetSafeNormal2D();
	// Unreal counts south, the map counts north.
	const FVector2D At(Place.X, -Place.Y), Way(Ahead.X, -Ahead.Y);

	const FString Now = StreetAt(At, Way);
	if (Now != Next) { Next = Now; Since = 0.0f; }
	Since += Delta;
	if (Next != Street && Since > (Next.IsEmpty() ? 2.0f : 0.5f))
	{
		Street = Next;
		if (Words && !Street.IsEmpty()) { Words->SetText(FText::FromString(Street)); }
		if (Plate) { Plate->SetVisibility(Street.IsEmpty() ? EVisibility::Collapsed : EVisibility::HitTestInvisible); }
	}
	// In steps of five minutes, ten seconds each: a clock that ticks draws the eye off the road.
	if (const UBakuNight* Night = GetWorld()->GetSubsystem<UBakuNight>(); Night && Clock)
	{
		const int32 Five = Night->Clock() < 0.0 ? -1 : int32(Night->Clock() * 12.0) % 288;
		if (Five != Told) { Told = Five; Clock->SetText(Five < 0 ? FText::GetEmpty() : FText::FromString(FString::Printf(TEXT("%02d:%02d"), Five / 12, Five % 12 * 5))); }
	}
	if (!Disc) { return; }
	const float Speed = Car->GetVelocity().Size() / 100.0f;
	Around = FMath::FInterpTo(Around, FMath::GetMappedRangeValueClamped(FVector2f(5.0f, 28.0f), FVector2f(130.0f, 260.0f), Speed), Delta, 0.8f);
	TOptional<FVector2D> Own;
	const UBakuTraffic* Traffic = CastChecked<ABakuDrivePawn>(GetOwner())->GetTraffic();
	if (const FTransform* Waits = Traffic ? Traffic->OwnCar() : nullptr) { Own = FVector2D(Waits->GetLocation().X, -Waits->GetLocation().Y) / 100.0; }
	// On foot it is the car he got out of last that he looks for.
	if (const ABakuDrivePawn* His = CastChecked<ABakuDrivePawn>(GetOwner()); Car != His) { Own = FVector2D(His->GetActorLocation().X, -His->GetActorLocation().Y) / 100.0; }
	Disc->Show(At, Way, Around, Corner, Whole, Own);
}
