#include "BakuStory.h"
#include "BakuDrive.h"
#include "BakuDrivePawn.h"
#include "BakuMap.h"
#include "BakuPeople.h"
#include "BakuSeat.h"
#include "BakuSounds.h"
#include "BakuWalker.h"
#include "Blueprint/WidgetLayoutLibrary.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SLeafWidget.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

namespace
{
	// Metres east and north of the middle of the map, and how high the ground is there about: the lanes climb 20 m, and a roof is no ground.
	const FVector2D TowerSpot(-446.0, -428.0), RenaSpot(-478.0, -437.0), TinSpot(-645.0, -388.0);
	constexpr double RenaHigh = -17.0, TinHigh = 4.0;
	const TArray<FVector> FirstRound{ { -563, -421, -8 }, { -574, -406, -5 }, { -585, -392, -3 }, { -591, -377, -1 }, { -596, -361, 0 } };
	const TArray<FVector> SecondRound{ { -605, -359, 1 }, { -621, -367, 2 }, { -633, -374, 3 }, { -645, -387, 4 }, { -655, -402, 4 }, { -667, -413, 5 } };
	/** The seven marks on his father's map, metres. */
	const FVector2D Marks[7] = { { -446, -428 }, { 909, 511 }, { 2149, 2876 }, { 6557, 6662 }, { -3355, 5950 }, { -1427, -1166 }, { -1316, -1555 } };

	constexpr double Far = 2000.0, Hears = 700.0, Reach_ = 230.0;	// cm: how far they see, how near one must not run, how near F counts
	constexpr float Pace = 118.0f, Chase = 540.0f, Spent = 430.0f;		// cm/s. The player walks 200 and runs 630; whoever hunts him is out of breath after a while

	const FLinearColor Ink(0.045f, 0.028f, 0.018f), PaperColour(0.72f, 0.60f, 0.40f), Red(FColor(179, 36, 59)), Amber(1.0f, 0.62f, 0.12f);
	FSlateFontInfo Letters(float Points) { return FSlateFontInfo(BakuFile(TEXT("FiraSans-Bold.ttf")), Points); }
	FString Kept() { return FPaths::ProjectSavedDir() / TEXT("BakuStory.txt"); }
}

/** A sheet of paper: his father's map with the seven marks, or the letter out of the box. */
class SBakuSheet : public SLeafWidget
{
public:

	SLATE_BEGIN_ARGS(SBakuSheet) {}
	SLATE_END_ARGS()

	void Construct(const FArguments&) {}

	/** 0 the map as he found it, 1 the letter, 2 the map with the first mark crossed out. */
	void Set(int32 InWhich) { Which = InWhich; Invalidate(EInvalidateWidgetReason::Paint); }

	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(460.0, 330.0); }

	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool) const override
	{
		const FVector2f Size(Geometry.GetLocalSize());
		const float See = Style.GetColorAndOpacityTint().A;
		const auto Tint = [See](const FLinearColor& Colour, float Strong = 1.0f) { return Colour.CopyWithNewOpacity(See * Strong); };
		const FSlateBrush* White = FCoreStyle::Get().GetBrush("GenericWhiteBox");
		FSlateDrawElement::MakeBox(Out, Layer, Geometry.ToPaintGeometry(Size, FSlateLayoutTransform(FVector2f(5.0f, 7.0f))), White, ESlateDrawEffect::None, FLinearColor(0.0f, 0.0f, 0.0f, 0.35f * See));
		FSlateDrawElement::MakeBox(Out, Layer + 1, Geometry.ToPaintGeometry(Size, FSlateLayoutTransform()), White, ESlateDrawEffect::None, Tint(PaperColour));
		const auto Draw = [&](const TArray<FVector2f>& Points, float Thick, const FLinearColor& Colour, float Strong) { FSlateDrawElement::MakeLines(Out, Layer + 2, Geometry.ToPaintGeometry(), Points, ESlateDrawEffect::None, Tint(Colour, Strong), true, Thick); };
		const auto Write = [&](const FString& What, float X, float Y, float Points, const FLinearColor& Colour, float Strong = 1.0f) { FSlateDrawElement::MakeText(Out, Layer + 3, Geometry.ToPaintGeometry(Size, FSlateLayoutTransform(FVector2f(X, Y))), What, Letters(Points), ESlateDrawEffect::None, Tint(Colour, Strong)); };
		// It was folded twice.
		Draw({ { Size.X * 0.5f, 0.0f }, { Size.X * 0.5f, Size.Y } }, 1.0f, Ink, 0.16f);
		Draw({ { 0.0f, Size.Y * 0.5f }, { Size.X, Size.Y * 0.5f } }, 1.0f, Ink, 0.16f);
		if (Which == 1)
		{
			const TCHAR* Words[] = { TEXT("Rena,"), TEXT("if he asks, you never saw me."), TEXT("He knows my car."), TEXT("He knows the boy's school."), TEXT("If my son ever comes, give him tea"), TEXT("and tell him nothing."), TEXT("R.") };
			for (int32 i = 0; i < 7; i++) { Write(Words[i], i ? 38.0f : 30.0f, 30.0f + 36.0f * i + (i == 6 ? 12.0f : 0.0f), 17.0f, Ink, 0.92f); }
			return Layer + 4;
		}
		// The seven marks, as they lie in the city, and one line through them in the order he drove.
		const auto At = [&](int32 i) { return FVector2f(float(FMath::GetMappedRangeValueClamped(FVector2D(-3900.0, 7100.0), FVector2D(40.0, Size.X - 40.0), Marks[i].X)), float(FMath::GetMappedRangeValueClamped(FVector2D(7100.0, -2100.0), FVector2D(30.0, Size.Y - 96.0), Marks[i].Y))); };
		TArray<FVector2f> Line;
		for (int32 i = 0; i < 7; i++) { Line.Add(At(i)); }
		Draw(Line, 1.5f, Ink, 0.45f);
		for (int32 i = 0; i < 7; i++)
		{
			const FVector2f P = At(i);
			const bool bFirst = i == 0;
			const float R = bFirst ? 8.0f : 5.5f;
			Draw({ P - FVector2f(R, R), P + FVector2f(R, R) }, bFirst ? 3.5f : 2.5f, Red, 0.95f);
			Draw({ P + FVector2f(-R, R), P + FVector2f(R, -R) }, bFirst ? 3.5f : 2.5f, Red, 0.95f);
			if (!bFirst) { continue; }
			TArray<FVector2f> Ring;
			for (int32 k = 0; k <= 26; k++) { const float A = 2.0f * PI * k / 24.0f; Ring.Add(P + FVector2f(FMath::Cos(A), FMath::Sin(A)) * (15.0f + 1.5f * FMath::Sin(A * 2.0f + 1.0f))); }
			Draw(Ring, 2.0f, Which == 2 ? Ink : Red, 0.9f);
			if (Which == 2) { Draw({ P - FVector2f(24.0f, 2.0f), P + FVector2f(24.0f, 3.0f) }, 3.0f, Ink, 0.9f); }
		}
		Write(Which == 2 ? TEXT("He was here. And he was afraid.") : TEXT("Find me."), 30.0f, Size.Y - 78.0f, Which == 2 ? 19.0f : 26.0f, Ink, 0.95f);
		Write(Which == 2 ? TEXT("Six marks left") : TEXT("M\u0259ni tap"), 30.0f, Size.Y - 36.0f, 13.0f, Ink, 0.6f);
		return Layer + 4;
	}

private:

	int32 Which = 0;
};

UBakuStory::UBakuStory()
{
	PrimaryComponentTick.bCanEverTick = true;
}

bool UBakuStory::Wanted()
{
	const TCHAR* Asked = FCommandLine::Get();
	if (FCString::Stristr(Asked, TEXT("-BakuStory"))) { return true; }
	if (FApp::IsUnattended() || FCString::Stristr(Asked, TEXT("-BakuFilm=")) || FCString::Stristr(Asked, TEXT("-BakuReport=")) || FCString::Stristr(Asked, TEXT("-BakuStart="))) { return false; }
	return true;
}

void UBakuStory::BeginPlay()
{
	Super::BeginPlay();
	if (!FParse::Value(FCommandLine::Get(), TEXT("BakuStory="), Now))
	{
		FString Was;
		if (FFileHelper::LoadFileToString(Was, *Kept())) { Now = FMath::Clamp(FCString::Atoi(*Was), int32(Paper), int32(Over)); }
	}
	// He begins again before Rena when he stopped in the middle of the lanes.
	if (Now == Lanes || Now == Out) { Now = Tower; }
	if (!GEngine || !GEngine->GameViewport || IsRunningDedicatedServer()) { return; }
	Screen = SNew(SOverlay).Visibility(EVisibility::HitTestInvisible)
		+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
		[ SAssignNew(Sheet, SBakuSheet).Visibility(EVisibility::Collapsed).RenderTransformPivot(FVector2D(0.5, 0.5)).RenderTransform(TOptional<FSlateRenderTransform>(FSlateRenderTransform(FQuat2D(FMath::DegreesToRadians(-2.2f))))) ]
		+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(FMargin(0.0f, 0.0f, 0.0f, 150.0f))
		[
			SAssignNew(Words, SBorder).BorderImage(FCoreStyle::Get().GetBrush("GenericWhiteBox")).BorderBackgroundColor(FLinearColor(0.0f, 0.0f, 0.0f, 0.62f)).Padding(FMargin(22.0f, 11.0f)).Visibility(EVisibility::Collapsed)
			[
				SNew(SHorizontalBox)
				+ SHorizontalBox::Slot().AutoWidth() [ SAssignNew(Name, STextBlock).Font(Letters(19.0f)).ColorAndOpacity(Amber) ]
				+ SHorizontalBox::Slot().AutoWidth() [ SAssignNew(Line, STextBlock).Font(Letters(19.0f)).ColorAndOpacity(FLinearColor::White) ]
			]
		]
		+ SOverlay::Slot() [ SAssignNew(Night, SBorder).BorderImage(FCoreStyle::Get().GetBrush("GenericWhiteBox")).BorderBackgroundColor(FLinearColor(0.0f, 0.0f, 0.0f, 0.0f)) ];
	GEngine->GameViewport->AddViewportWidgetContent(Screen.ToSharedRef(), 12);
}

void UBakuStory::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Screen && GEngine && GEngine->GameViewport) { GEngine->GameViewport->RemoveViewportWidgetContent(Screen.ToSharedRef()); }
	Super::EndPlay(Reason);
}

FVector UBakuStory::Down(const FVector& At) const
{
	FCollisionQueryParams Rule(NAME_None, false, GetOwner());
	if (const ABakuWalker* Man = CastChecked<ABakuDrivePawn>(GetOwner())->OnFoot()) { Rule.AddIgnoredActor(Man); }
	FHitResult Ground;
	return GetWorld()->LineTraceSingleByChannel(Ground, At + FVector(0.0, 0.0, 170.0), At - FVector(0.0, 0.0, 500.0), ECC_Visibility, Rule) ? Ground.ImpactPoint : At;
}

FVector UBakuStory::Down(const FVector2D& Metres, double From) const { return Down(FVector(Metres.X, -Metres.Y, From + 1.0) * 100.0); }

void UBakuStory::Go(int32 Step)
{
	Now = Step;
	Clock = 0.0f; bSaid = false;
	if (!FApp::IsUnattended()) { FFileHelper::SaveStringToFile(FString::FromInt(Now), *Kept()); }
	UE_LOG(LogBakuDrive, Display, TEXT("Story: step %d"), Now);
}

void UBakuStory::Say(const TCHAR* Who, const TCHAR* What) { Lines.Add({ Who, What, 1.6f + 0.055f * FCString::Strlen(What) }); }

void UBakuStory::Show(int32 Which, float Long)
{
	Sheet_ = Which; SheetLeft = Long;
	if (Sheet) { Sheet->Set(Which); Sheet->SetVisibility(EVisibility::HitTestInvisible); }
}

bool UBakuStory::Call()
{
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	UBakuPeople* People = Car->GetPeople();
	// The ground there must have come from the disk.
	if (!People || !People->Player() || FVector2D::Distance(FVector2D(Car->Here()->GetActorLocation()), FVector2D(RenaSpot.X, -RenaSpot.Y) * 100.0) > 45000.0) { return false; }
	Rena = Down(RenaSpot, RenaHigh);
	const FVector2D Looks(TowerSpot.X - RenaSpot.X, -(TowerSpot.Y - RenaSpot.Y));
	RenaBody = People->Cast(TEXT("Rena"), Rena, FMath::RadiansToDegrees(FMath::Atan2(Looks.Y, Looks.X)));
	People->Direct(RenaBody, Rena, FMath::RadiansToDegrees(FMath::Atan2(Looks.Y, Looks.X)), UBakuPeople::Sips, 0.0f);
	Back = Down(RenaSpot + FVector2D(4.0, 3.0), RenaHigh);
	for (int32 i = 0; i < 2; i++)
	{
		FMan& Man = Zaurs.AddDefaulted_GetRef();
		for (const FVector& P : i ? SecondRound : FirstRound) { Man.Round.Add(Down(FVector2D(P.X, P.Y), P.Z)); }
		Man.At = Man.Round[0];
		Man.Body = People->Cast(i ? TEXT("Samir") : TEXT("Rashad"), Man.At, 0.0f);
		if (Screen) { Screen->AddSlot().HAlign(HAlign_Left).VAlign(VAlign_Top) [ SAssignNew(Man.Sign, STextBlock).Font(Letters(34.0f)).Visibility(EVisibility::Collapsed).ShadowOffset(FVector2D(1.5, 1.5)) ]; }
	}
	// The box lies at the foot of the nearest wall.
	Tin = Down(TinSpot, TinHigh);
	double Near = 600.0;
	const FVector From = Tin + FVector(0.0, 0.0, 45.0);
	for (int32 i = 0; i < 24; i++)
	{
		FHitResult Wall;
		const FVector To = From + FRotator(0.0, 15.0 * i, 0.0).Vector() * 600.0;
		if (GetWorld()->LineTraceSingleByChannel(Wall, From, To, ECC_Visibility, FCollisionQueryParams(NAME_None, false, GetOwner())) && Wall.Distance < Near && FMath::Abs(Wall.ImpactNormal.Z) < 0.4) { Near = Wall.Distance; Tin = Down(Wall.ImpactPoint + Wall.ImpactNormal * 16.0 + FVector(0.0, 0.0, 20.0)); }
	}
	if (UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")))
	{
		AStaticMeshActor* One = GetWorld()->SpawnActor<AStaticMeshActor>(Tin + FVector(0.0, 0.0, 6.0), FRotator(0.0, 24.0, 0.0));
		One->SetMobility(EComponentMobility::Movable);
		One->GetStaticMeshComponent()->SetStaticMesh(Cube);
		One->GetStaticMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		One->SetActorScale3D(FVector(0.25, 0.17, 0.12));
		Box = One;
	}
	UE_LOG(LogBakuDrive, Display, TEXT("Story: Rena at %s, the box at %s"), *Rena.ToCompactString(), *Tin.ToCompactString());
	return true;
}

FString UBakuStory::Offers(const FVector& Here) const
{
	if (!bReady) { return FString(); }
	if (Now == Tower && Lines.IsEmpty() && FVector::Dist(Here, Rena) < Reach_ + 100.0) { return TEXT("F  talk to Rena"); }
	if (Now == Lanes && FVector::Dist(Here, Tin) < Reach_) { return TEXT("F  take the tin box"); }
	return FString();
}

bool UBakuStory::Use(const FVector& Here)
{
	if (Offers(Here).IsEmpty()) { return false; }
	if (Now == Tower)
	{
		Say(TEXT("Rena"), TEXT("That engine. I heard it from the tower, and my hands went cold."));
		Say(TEXT("Rena"), TEXT("Your father hid a tin box that night. In the upper lane, at the foot of a wall."));
		Say(TEXT("Rena"), TEXT("Two of Zaur's men walk up there. Wait until they turn their backs."));
		Go(Lanes);
		return true;
	}
	if (Box) { Box->SetActorHiddenInGame(true); }
	BakuSounds::Play(this, TEXT("box"), 0.5f, 1.4f);
	Show(1, 9.0f);
	Go(Out);
	// Time to read. Both men are further up the lane by then, with their backs to him: they come from behind, never out of the only way home.
	Alarm = 7.0f;
	const TArray<FVector> Up{ { -655, -402, 4 }, { -661, -407.5, 4.5 } };
	for (int32 i = 0; i < Zaurs.Num(); i++)
	{
		FMan& Man = Zaurs[i];
		if (Man.Does == Hunts) { continue; }
		Man.Round.Reset();
		for (int32 k = SecondRound.Num() - 1; k > 1; k--) { const FVector& P = SecondRound[k]; Man.Round.Add(Down(FVector2D(P.X, P.Y), P.Z)); }
		Man.At = Down(FVector2D(Up[i % 2].X, Up[i % 2].Y), Up[i % 2].Z); Man.Yaw = float((Man.Round[0] - Man.At).Rotation().Yaw);
		Man.Does = Walks; Man.Sees = 0.0f; Man.Rests = 60.0f; Man.Next = 1; Man.Way = 1; Man.Trail.Reset();
	}
	return true;
}

bool UBakuStory::Sees(const FMan& Man, const FVector& Here) const
{
	const FVector To = Here - Man.At;
	if (To.Size2D() > Far || FMath::Abs(To.Z) > 700.0) { return false; }
	if (To.Size2D() > 150.0 && FVector::DotProduct(To.GetSafeNormal2D(), FRotator(0.0, Man.Yaw, 0.0).Vector()) < (Man.Does == Hunts ? -0.2 : 0.42)) { return false; }
	FCollisionQueryParams Rule(NAME_None, false, GetOwner());
	if (const ABakuWalker* Player = CastChecked<ABakuDrivePawn>(GetOwner())->OnFoot()) { Rule.AddIgnoredActor(Player); }
	const FVector Eye = Man.At + FVector(0.0, 0.0, 165.0);
	return !GetWorld()->LineTraceTestByChannel(Eye, Here + FVector(0.0, 0.0, 60.0), ECC_Visibility, Rule) || !GetWorld()->LineTraceTestByChannel(Eye, Here, ECC_Visibility, Rule);
}

bool UBakuStory::Toward(FMan& Man, const FVector& To, float Speed, float Delta)
{
	const FVector2D Way(To - Man.At);
	const double Left = Way.Size();
	if (Left > 1.0)
	{
		const FVector2D Goes = Way / Left * FMath::Min(Left, double(Speed) * Delta);
		Man.At = Down(FVector(Man.At.X + Goes.X, Man.At.Y + Goes.Y, FMath::Lerp(Man.At.Z, To.Z, FMath::Min(1.0, Goes.Size() / Left))));
		const float Wants = FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X));
		Man.Yaw += FMath::Clamp(FMath::FindDeltaAngleDegrees(Man.Yaw, Wants), -(Speed > 300.0f ? 520.0f : 210.0f) * Delta, (Speed > 300.0f ? 520.0f : 210.0f) * Delta);
	}
	Man.Speed = Speed;
	return Left < 45.0;
}

void UBakuStory::Hunt(FMan& Man)
{
	if (Man.Does == Hunts) { return; }
	Man.Does = Hunts; Man.Sees = 1.0f; Man.Blind = Man.Ran = 0.0f;
	Man.Trail = { Man.At };
	// He takes the player's way from the nearest place on it that he can see.
	double Best = 1.0e12;
	for (int32 i = 0; i < Steps.Num(); i++)
	{
		const double Off = FVector::DistSquared(Steps[i], Man.At) * (GetWorld()->LineTraceTestByChannel(Man.At + FVector(0.0, 0.0, 120.0), Steps[i] + FVector(0.0, 0.0, 60.0), ECC_Visibility, FCollisionQueryParams(NAME_None, false, GetOwner())) ? 25.0 : 1.0);
		if (Off < Best) { Best = Off; Man.Crumb = i; }
	}
}

void UBakuStory::Think(FMan& Man, const FVector& Here, double Runs, float Delta)
{
	const bool bPlays = Now == Lanes || Now == Out, bSees = bPlays && Sees(Man, Here);
	const double Off = FVector::Dist2D(Man.At, Here);
	Man.Said -= Delta; Man.Speed = 0.0f;
	int32 Looks = UBakuPeople::Stands;
	if (Man.Does == Hunts)
	{
		Man.Blind = bSees ? 0.0f : Man.Blind + Delta;
		Man.Ran += Delta;
		// For the box they run harder and longer, and do not give up at the first corner.
		const bool bBox = Now == Out;
		const float Fast = bBox ? FMath::GetMappedRangeValueClamped(FVector2f(9.0f, 22.0f), FVector2f(670.0f, 480.0f), Man.Ran) : FMath::GetMappedRangeValueClamped(FVector2f(5.0f, 13.0f), FVector2f(Chase, Spent), Man.Ran);
		if (Off > 1.0e6) { Man.Does = Returns; Man.Rests = 1.5f; Man.Sees = 0.0f; return; }	// he sits in a car and is gone
		if (Off < 120.0 && FMath::Abs(Man.At.Z - Here.Z) < 250.0) { Catch(); return; }
		if (bBox ? Man.Blind > 4.0f && Off > 4500.0 : (Man.Blind > 4.0f && Off > 1200.0) || (Man.Blind > 1.5f && Off > 2600.0)) { Man.Does = Returns; Man.Rests = 2.5f; Man.Sees = 0.0f; Lost++; if (Man.Said < 0.0f) { Say(TEXT("Zaur's man"), TEXT("Gone. He knows these lanes.")); Man.Said = 6.0f; } }
		else if (bSees && Off < 1500.0) { Toward(Man, Here, Fast, Delta); Man.Crumb = Steps.Num() - 1; }
		else if (Steps.IsValidIndex(Man.Crumb)) { if (Toward(Man, Steps[Man.Crumb], Fast, Delta)) { Man.Crumb++; } }
		else { Toward(Man, Here, Fast, Delta); }
		if (Man.Trail.IsEmpty() || FVector::Dist2D(Man.Trail.Last(), Man.At) > 150.0) { Man.Trail.Add(Man.At); }
	}
	else
	{
		// Near counts more than far, and running is heard round a corner.
		const float Grows = bSees ? FMath::GetMappedRangeValueClamped(FVector2f(300.0f, float(Far)), FVector2f(2.4f, 0.42f), float(Off)) : bPlays && Runs > 330.0 && Off < Hears ? 0.55f : 0.0f;
		Man.Sees = FMath::Clamp(Man.Sees + (Grows > 0.0f ? Grows : -0.3f) * Delta, 0.0f, 1.0f);
		if (Man.Sees >= 1.0f)
		{
			Seen++;
			Say(TEXT("Zaur's man"), TEXT("There he is!"));
			for (FMan& Other : Zaurs) { if (FVector::Dist2D(Other.At, Man.At) < 5000.0) { Hunt(Other); } }
			return;
		}
		if (Man.Sees > 0.3f)
		{
			if (Man.Does != Wonders && Man.Said < 0.0f) { Say(TEXT("Zaur's man"), TEXT("Hey. You there.")); Man.Said = 8.0f; }
			Man.Does = Man.Does == Returns ? int32(Returns) : int32(Wonders);
			const FVector To = Here - Man.At;
			if (Grows > 0.0f) { Man.Yaw += FMath::Clamp(FMath::FindDeltaAngleDegrees(Man.Yaw, float(FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X)))), -150.0f * Delta, 150.0f * Delta); }
		}
		else if (Man.Does == Wonders) { if (Man.Sees <= 0.0f) { Man.Does = Walks; } }
		else if (Man.Rests > 0.0f) { Man.Rests -= Delta; Looks = Man.Does == Walks ? UBakuPeople::Calls : UBakuPeople::Stands; }
		else if (Man.Does == Returns)
		{
			if (Man.Trail.IsEmpty()) { Man.Does = Walks; }
			else if (Toward(Man, Man.Trail.Last(), Pace * 1.3f, Delta)) { Man.Trail.Pop(); }
		}
		else if (Toward(Man, Man.Round[Man.Next], Pace, Delta))
		{
			if (!Man.Round.IsValidIndex(Man.Next + Man.Way)) { Man.Way = -Man.Way; Man.Rests = 5.0f; }
			Man.Next += Man.Way;
		}
	}
	if (UBakuPeople* People = CastChecked<ABakuDrivePawn>(GetOwner())->GetPeople())
	{
		People->Direct(Man.Body, Man.At, Man.Yaw, Man.Speed > 240.0f ? UBakuPeople::Runs : Man.Speed > 0.0f ? UBakuPeople::WalksOn : Looks, Man.Speed);
	}
	if (Man.Sign)
	{
		FVector2D On;
		const APlayerController* Hand = GetWorld()->GetFirstPlayerController();
		const bool bShows = Man.Sees > 0.05f && Hand && UWidgetLayoutLibrary::ProjectWorldLocationToWidgetPosition(const_cast<APlayerController*>(Hand), Man.At + FVector(0.0, 0.0, 215.0), On, false);
		Man.Sign->SetVisibility(bShows ? EVisibility::HitTestInvisible : EVisibility::Collapsed);
		if (bShows)
		{
			const bool bAll = Man.Does == Hunts;
			Man.Sign->SetText(FText::FromString(bAll ? TEXT("!") : TEXT("?")));
			Man.Sign->SetColorAndOpacity(FSlateColor(bAll ? Red * 2.2f : Amber.CopyWithNewOpacity(0.35f + 0.65f * Man.Sees)));
			Man.Sign->SetRenderTransform(TOptional<FSlateRenderTransform>(FSlateRenderTransform(FVector2D(On.X - 8.0, On.Y - 44.0))));
		}
	}
}

void UBakuStory::Catch()
{
	if (Dark > 0.0f) { return; }
	Caught++;
	Dark = 2.0f;	// s until it is light again
	Lines.Reset(); LineLeft = 0.0f;
	if (Now == Out) { Say(TEXT(""), TEXT("They turned out my pockets. The letter was in my shoe.")); }
	else { Say(TEXT("Zaur's man"), TEXT("Zaur says: go home, boy.")); Say(TEXT("Rena"), TEXT("Slower. Wait until they turn round.")); }
}

void UBakuStory::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	ABakuWalker* Man = Car->OnFoot();
	const FVector Here = Car->Here()->GetActorLocation();
	Clock += FMath::Min(Delta, 0.1f);	// the first pictures take a second each
	if (!bReady) { Tries -= Delta; if (Tries < 0.0f) { Tries = 0.5f; bReady = Now < Over && Call(); } }

	// The words, one line after the other, and the sheet of paper.
	if (LineLeft > 0.0f) { LineLeft -= Delta; }
	else if (Lines.Num())
	{
		LineLeft = Lines[0].Long;
		if (Name) { Name->SetText(FText::FromString(Lines[0].Who.IsEmpty() ? FString() : Lines[0].Who + TEXT("   "))); Line->SetText(FText::FromString(Lines[0].Words)); Words->SetVisibility(EVisibility::HitTestInvisible); }
		Lines.RemoveAt(0);
	}
	else if (Words) { Words->SetVisibility(EVisibility::Collapsed); }
	if (SheetLeft > 0.0f && Sheet)
	{
		SheetLeft -= Delta;
		Sheet->SetRenderOpacity(FMath::Clamp(SheetLeft / 0.6f, 0.0f, 1.0f));
		if (SheetLeft <= 0.0f) { Sheet->SetVisibility(EVisibility::Collapsed); }
	}
	if (Dark > 0.0f)
	{
		const float Was = Dark;
		Dark = FMath::Max(0.0f, Dark - Delta);
		if (Was > 1.0f && Dark <= 1.0f)
		{
			if (Man) { Man->SetActorLocation(Back + FVector(0.0, 0.0, 98.0), false, nullptr, ETeleportType::TeleportPhysics); }
			for (FMan& One : Zaurs) { One.Does = Walks; One.Sees = 0.0f; One.Next = 1; One.Way = 1; One.At = One.Round[0]; One.Trail.Reset(); }
			Steps.Reset();
		}
		if (Night) { Night->SetBorderBackgroundColor(FLinearColor(0.0f, 0.0f, 0.0f, FMath::Clamp(Dark > 1.0f ? (2.0f - Dark) * 3.0f : Dark * 1.6f, 0.0f, 1.0f))); }
	}

	// The box is missed when he has read the letter, or walks off with it.
	if (Alarm > 0.0f && Man && Dark <= 0.0f)
	{
		Alarm -= Delta;
		if (Alarm <= 0.0f || FVector::Dist2D(Here, Tin) > 700.0)
		{
			Alarm = 0.0f;
			Say(TEXT("Zaur's man"), TEXT("The box is gone! It's the boy!"));
			for (FMan& One : Zaurs) { Hunt(One); }
		}
	}

	// What is to be done now, and where.
	if (UBakuMap* Map = Car->GetMap())
	{
		if (Now == Over || Now == Paper) { Map->Goal.Reset(); }
		else if (Now == Tower) { Map->Goal = RenaSpot; }
		else if (Now == Lanes) { Map->Goal = bReady ? FVector2D(Tin.X, -Tin.Y) / 100.0 : TinSpot; }
		else { Map->Goal.Reset(); }		// out: his own car is on the map already
	}
	if (Now == Paper)
	{
		if (Clock > 6.0f && !bSaid) { bSaid = true; Show(0, 9.0f); Say(TEXT(""), TEXT("Ten years ago my father drove into the night. Tonight his car came home without him.")); }
		if (Clock > 13.0f) { Go(Tower); Say(TEXT(""), TEXT("The first mark is the Maiden Tower. Somebody there must know him.")); }
	}
	else if (Now == Tower && Car->IsDriven() && !bSaid && FVector2D::Distance(FVector2D(Here), FVector2D(TowerSpot.X, -TowerSpot.Y) * 100.0) < 11000.0)
	{
		bSaid = true; Say(TEXT(""), TEXT("The lanes are too narrow for the car. I'll walk from here."));
	}
	else if (Now == Out && !Man && Clock > 1.0f && FVector2D::Distance(FVector2D(Here), FVector2D(Tin)) > 15000.0)
	{
		Go(Over); Show(2, 9.0f);
	}
	if (!bReady) { return; }

	if (Man && (Steps.IsEmpty() || FVector::Dist2D(Steps.Last(), Here) > 60.0))
	{
		if (Steps.Num() && FVector::Dist2D(Steps.Last(), Here) > 1500.0) { Steps.Reset(); }
		Steps.Add(Here - FVector(0.0, 0.0, 90.0));
		if (Steps.Num() > 1200) { Steps.RemoveAt(0, 200); for (FMan& One : Zaurs) { One.Crumb = FMath::Max(0, One.Crumb - 200); } }
	}
	const double Runs = Man ? Man->GetVelocity().Size2D() : 0.0;
	if (Now < Over && Dark <= 1.0f) { for (FMan& One : Zaurs) { Think(One, Man ? Here : FVector(1.0e9), Runs, Delta); if (Dark > 0.0f) { break; } } }
	// The story is told: nobody walks on the spot.
	else if (Now == Over && Car->GetPeople()) { for (FMan& One : Zaurs) { if (One.Speed != 0.0f) { One.Speed = 0.0f; Car->GetPeople()->Direct(One.Body, One.At, One.Yaw, UBakuPeople::Stands, 0.0f); } } }
	// Rena looks at him while he is near.
	if (UBakuPeople* People = Car->GetPeople(); People && RenaBody != INDEX_NONE)
	{
		const FVector To = Here - Rena;
		const bool bNear = To.Size2D() < 900.0;
		const float Looks = FMath::RadiansToDegrees(bNear ? FMath::Atan2(To.Y, To.X) : FMath::Atan2(-(TowerSpot.Y - RenaSpot.Y), TowerSpot.X - RenaSpot.X));
		People->Direct(RenaBody, Rena, Looks, bNear && Now == Lanes && (Lines.Num() || LineLeft > 0.0f) ? UBakuPeople::Tells : bNear ? UBakuPeople::Stands : UBakuPeople::Sips, 0.0f);
	}
}
