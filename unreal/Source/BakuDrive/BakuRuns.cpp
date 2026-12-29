#include "BakuRuns.h"
#include "BakuDrive.h"
#include "BakuDrivePawn.h"
#include "BakuHelp.h"
#include "BakuMap.h"
#include "BakuTraffic.h"
#include "Algo/BinarySearch.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInterface.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"

namespace
{
	/** What a quick driver of an ordinary car does, m/s2: across in a bend, on the brake, on the gas. And no faster than this, m/s. */
	constexpr double Across = 8.0, Brakes = 7.0, Gas = 3.6, Top = 42.0;
	/** What the player's car does when it is driven well, m/s2: across, and on the brake with a moment to see the red (measured on the maker's drive of 28 Dec: 21 to 24 and 15). */
	constexpr double MyAcross = 16.0, MyBrakes = 10.0;
	/** The marks on the road: this far apart, cm, and this many at once. */
	constexpr double Apart = 900.0;
	constexpr int32 Marks_ = 20;
	/** Both go over the start rolling, m/s. */
	constexpr double Rolls = 12.0;
	/** A piece of the way, cm. */
	constexpr double Piece = 400.0;
	const FLinearColor White(0.96f, 0.94f, 0.88f), Good(0.36f, 0.86f, 0.42f), Late(1.0f, 0.45f, 0.30f);
}

UBakuRuns::UBakuRuns()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
}

FString UBakuRuns::Kept(const FString& Id) { return FPaths::ProjectSavedDir() / (FApp::IsUnattended() ? TEXT("RunsTried") : TEXT("Runs")) / Id + TEXT(".csv"); }

bool UBakuRuns::Wanted()
{
	const TCHAR* Given = FCommandLine::Get();
	FString File;
	return FParse::Param(Given, TEXT("BakuRuns")) || FParse::Value(Given, TEXT("BakuRuns="), File) || (!FApp::IsUnattended() && !FString(Given).Contains(TEXT("-BakuViews")) && !FString(Given).Contains(TEXT("-BakuFilm")));
}

void UBakuRuns::BeginPlay()
{
	Super::BeginPlay();
	if (!Read()) { SetComponentTickEnabled(false); return; }
	Ghost = NewObject<UStaticMeshComponent>(GetOwner(), TEXT("Father"));
	Ghost->SetUsingAbsoluteLocation(true); Ghost->SetUsingAbsoluteRotation(true); Ghost->SetUsingAbsoluteScale(true);
	Ghost->SetCollisionEnabled(ECollisionEnabled::NoCollision); Ghost->SetGenerateOverlapEvents(false); Ghost->SetCastShadow(false);
	Ghost->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Game/City/Kits/Cars/SovietSaloonOld.SovietSaloonOld")));
	// The paint one can see through. Without it (a city that was brought in before) the car is as solid as the others.
	if (FPackageName::DoesPackageExist(TEXT("/Game/Pieces/M_Remembered")))
	{
		UMaterialInterface* Paint = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Pieces/M_Remembered.M_Remembered"));
		for (int32 i = 0; Paint && i < Ghost->GetNumMaterials(); i++) { Ghost->SetMaterial(i, Paint); }
	}
	Ghost->SetVisibility(false);
	Ghost->RegisterComponent();
	// The marks on the road, two strokes each.
	if (UMaterialInterface* Chalk = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Pieces/M_BitChip.M_BitChip")))
	{
		Strokes = NewObject<UInstancedStaticMeshComponent>(GetOwner(), TEXT("WayMarks"));
		Strokes->SetUsingAbsoluteLocation(true); Strokes->SetUsingAbsoluteRotation(true); Strokes->SetUsingAbsoluteScale(true);
		Strokes->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"))); Strokes->SetMaterial(0, Chalk);
		Strokes->SetNumCustomDataFloats(4);
		Strokes->SetCollisionEnabled(ECollisionEnabled::NoCollision); Strokes->SetCanEverAffectNavigation(false); Strokes->SetCastShadow(false); Strokes->bAffectDistanceFieldLighting = false;
		Strokes->SetVisibility(false);
		Strokes->RegisterComponent();
		TArray<FTransform> None; None.Init(FTransform(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector), Marks_ * 2);
		Strokes->AddInstances(None, false, true);
		Marked.SetNum(Marks_);
	}
	// The end: a flag on a pole on each side of the street.
	UStaticMesh* const Shapes[2] = { LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")), LoadObject<UStaticMesh>(nullptr, TEXT("/Game/City/Kits/FlagSmall/FlagSmall1.FlagSmall1")) };
	for (int32 i = 0; i < 4; i++)
	{
		UStaticMeshComponent* One = NewObject<UStaticMeshComponent>(GetOwner(), *FString::Printf(TEXT("Finish%d"), i));
		One->SetUsingAbsoluteLocation(true); One->SetUsingAbsoluteRotation(true); One->SetUsingAbsoluteScale(true);
		One->SetCollisionEnabled(ECollisionEnabled::NoCollision); One->SetGenerateOverlapEvents(false);
		One->SetStaticMesh(Shapes[i % 2]); One->SetVisibility(false); One->RegisterComponent();
		Finish.Add(One);
	}
	if (!FSlateApplication::IsInitialized() || !GEngine || !GEngine->GameViewport) { return; }
	Box = SNew(SBox).HAlign(HAlign_Center).VAlign(VAlign_Top).Padding(FMargin(0.0f, 46.0f, 0.0f, 0.0f))
	[
		SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)
		[
			SAssignNew(Large, STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold", 38)).ShadowOffset(FVector2D(2.0, 2.0)).ShadowColorAndOpacity(FLinearColor(0.0f, 0.0f, 0.0f, 0.7f))
		]
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)
		[
			SAssignNew(Small_, STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold", 17)).ColorAndOpacity(White).ShadowOffset(FVector2D(1.5, 1.5)).ShadowColorAndOpacity(FLinearColor(0.0f, 0.0f, 0.0f, 0.7f))
		]
	];
	Box->SetVisibility(EVisibility::Collapsed);
	GEngine->GameViewport->AddViewportWidgetContent(Box.ToSharedRef(), 9);
}

void UBakuRuns::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Box && GEngine && GEngine->GameViewport) { GEngine->GameViewport->RemoveViewportWidgetContent(Box.ToSharedRef()); }
	Super::EndPlay(Reason);
}

bool UBakuRuns::Read()
{
	FString From = BakuFile(TEXT("runs.json")), Text;
	FParse::Value(FCommandLine::Get(), TEXT("BakuRuns="), From);
	TSharedPtr<FJsonObject> File;
	if (!FFileHelper::LoadFileToString(Text, *From) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), File)) { return false; }
	for (const TSharedPtr<FJsonValue>& Value : File->GetArrayField(TEXT("runs")))
	{
		const TSharedPtr<FJsonObject>& One = Value->AsObject();
		FRun Run;
		Run.Id = One->GetStringField(TEXT("id")); Run.Name = One->GetStringField(TEXT("name")); Run.Dad = One->GetNumberField(TEXT("time"));
		if (!One->TryGetStringField(TEXT("by"), Run.By)) { Run.By = TEXT("car"); }
		One->TryGetBoolField(TEXT("free"), Run.bFree);
		// Metres east, north and up, about as far apart as the pieces should be; made even here.
		TArray<FVector> Raw;
		for (const TSharedPtr<FJsonValue>& P : One->GetArrayField(TEXT("line")))
		{
			const TArray<TSharedPtr<FJsonValue>>& A = P->AsArray();
			Raw.Add(FVector(A[0]->AsNumber() * 100.0, -A[1]->AsNumber() * 100.0, A[2]->AsNumber() * 100.0));
		}
		if (Raw.Num() < 2) { continue; }
		double Left = 0.0;
		for (int32 i = 0; i + 1 < Raw.Num(); i++)
		{
			const double Long = FVector::Dist2D(Raw[i], Raw[i + 1]);
			while (Left < Long) { Run.Line.Add(FMath::Lerp(Raw[i], Raw[i + 1], Left / Long)); Left += Piece; }
			Left -= Long;
		}
		if (Run.Line.Num() < 10) { continue; }
		for (int32 i = 0; i < Run.Line.Num(); i++) { Run.Along.Add(i ? Run.Along.Last() + FVector::Dist2D(Run.Line[i - 1], Run.Line[i]) : 0.0); }
		Pace(Run);
		Load(Run);
		Runs.Add(MoveTemp(Run));
	}
	UE_LOG(LogTemp, Display, TEXT("Runs: %d ways of his father"), Runs.Num());
	return Runs.Num() > 0;
}

void UBakuRuns::Pace(FRun& Run)
{
	const int32 N = Run.Line.Num();
	TArray<double> V; V.Init(Top, N);
	for (int32 i = 3; i + 3 < N; i++)
	{
		// The bend over 24 m: the turn between the piece before and the piece after.
		const FVector A = (Run.Line[i] - Run.Line[i - 3]).GetSafeNormal2D(), B = (Run.Line[i + 3] - Run.Line[i]).GetSafeNormal2D();
		const double Turn = FMath::Acos(FMath::Clamp(FVector::DotProduct(A, B), -1.0, 1.0));
		if (Turn > 0.02) { V[i] = FMath::Clamp(FMath::Sqrt(Across * 3.0 * Piece / 100.0 / Turn), 5.0, Top); }
	}
	V[0] = Rolls;
	for (int32 i = 1; i < N; i++) { V[i] = FMath::Min(V[i], FMath::Sqrt(V[i - 1] * V[i - 1] + 2.0 * Gas * (Run.Along[i] - Run.Along[i - 1]) / 100.0)); }
	for (int32 i = N - 2; i > 0; i--) { V[i] = FMath::Min(V[i], FMath::Sqrt(V[i + 1] * V[i + 1] + 2.0 * Brakes * (Run.Along[i + 1] - Run.Along[i]) / 100.0)); }
	Run.Most.SetNum(N);
	for (int32 i = 0; i < N; i++)
	{
		const FVector A = (Run.Line[FMath::Clamp(i, 3, N - 4)] - Run.Line[FMath::Clamp(i, 3, N - 4) - 3]).GetSafeNormal2D(), B = (Run.Line[FMath::Clamp(i, 3, N - 4) + 3] - Run.Line[FMath::Clamp(i, 3, N - 4)]).GetSafeNormal2D();
		const double Turn = FMath::Acos(FMath::Clamp(FVector::DotProduct(A, B), -1.0, 1.0));
		Run.Most[i] = Turn > 0.02 ? FMath::Max(FMath::Sqrt(MyAcross * 3.0 * Piece / 100.0 / Turn), 9.0) : 100.0;
	}
	for (int32 i = N - 2; i >= 0; i--) { Run.Most[i] = FMath::Min<double>(Run.Most[i], FMath::Sqrt(FMath::Square<double>(Run.Most[i + 1]) + 2.0 * MyBrakes * (Run.Along[i + 1] - Run.Along[i]) / 100.0)); }
	Run.When.Init(0.0f, N);
	double T = 0.0;
	for (int32 i = 1; i < N; i++) { T += (Run.Along[i] - Run.Along[i - 1]) / 100.0 / FMath::Max(0.5 * (V[i] + V[i - 1]), 1.0); Run.When[i] = T; }
	if (Run.Dad <= 0.0f) { Run.Dad = T; }
	for (float& W : Run.When) { W *= Run.Dad / T; }
}

float UBakuRuns::TimeAt(const FRun& Run, const TArray<float>& When, double Where)
{
	const int32 i = FMath::Clamp(Algo::UpperBound(Run.Along, Where) - 1, 0, Run.Line.Num() - 2);
	const double Long = FMath::Max(Run.Along[i + 1] - Run.Along[i], 1.0);
	return FMath::Lerp(When[i], When[i + 1], float(FMath::Clamp((Where - Run.Along[i]) / Long, 0.0, 1.0)));
}

FTransform UBakuRuns::DadAt(const FRun& Run, float When) const
{
	const int32 Last = Run.Line.Num() - 1, i = FMath::Clamp(Algo::UpperBound(Run.When, When) - 1, 0, Last - 1);
	const double Part = FMath::Clamp((When - Run.When[i]) / FMath::Max(Run.When[i + 1] - Run.When[i], 1.0e-3f), 0.0f, 1.0f);
	const FVector At = FMath::Lerp(Run.Line[i], Run.Line[i + 1], Part);
	// It looks along the piece from a car's length behind to one before it, so it turns into a bend and does not jump from line to line.
	const auto Place = [&Run, Last](double k) { const int32 j = FMath::Clamp(int32(k), 0, Last - 1); return FMath::Lerp(Run.Line[j], Run.Line[j + 1], FMath::Clamp(k - j, 0.0, 1.0)); };
	return FTransform((Place(i + Part + 0.8) - Place(i + Part - 0.8)).Rotation(), At);
}

double UBakuRuns::Find(const FRun& Run, const FVector& At, double Near, double& Off, bool bAll) const
{
	double Best = Near, Least = 1.0e18;
	const int32 First = bAll ? 0 : FMath::Clamp(int32((Near - 15000.0) / Piece), 0, Run.Line.Num() - 2), Last = bAll ? Run.Line.Num() - 2 : FMath::Clamp(int32((Near + 9000.0) / Piece), 0, Run.Line.Num() - 2);
	for (int32 i = First; i <= Last; i++)
	{
		const FVector A = Run.Line[i], D = Run.Line[i + 1] - A;
		const double Part = FMath::Clamp(((At.X - A.X) * D.X + (At.Y - A.Y) * D.Y) / FMath::Max(D.SizeSquared2D(), 1.0), 0.0, 1.0);
		const double Far = FVector::DistSquared2D(At, A + D * Part);
		if (Far < Least) { Least = Far; Best = Run.Along[i] + Part * (Run.Along[i + 1] - Run.Along[i]); }
	}
	Off = FMath::Sqrt(Least);
	return Best;
}

double UBakuRuns::Follow(const FRun& Run, const FVector& At, double Near, double& Off) const
{
	// A wrong turn, or a way of his own: he is on it again wherever he comes back to it.
	double Where = Find(Run, At, Near, Off, false);
	if (Off > Wide(Run)) { Where = Find(Run, At, Near, Off, true); }
	return Off > Wide(Run) ? Near : Where;
}

double UBakuRuns::Wide(const FRun& Run) { return Run.By == TEXT("foot") ? 1800.0 : 3500.0; }

void UBakuRuns::Load(FRun& Run) const
{
	TArray<FString> Lines;
	if (!FFileHelper::LoadFileToStringArray(Lines, *Kept(Run.Id)) || Lines.Num() < 12) { return; }
	// The first line: the time and how long the way was then. Another way under the same name begins anew.
	TArray<FString> Head; Lines[0].ParseIntoArray(Head, TEXT(","));
	if (Head.Num() < 2 || FMath::Abs(FCString::Atod(*Head[1]) - Run.Along.Last() / 100.0) > 5.0) { return; }
	Run.Best = FCString::Atof(*Head[0]); Run.Mine.Reset();
	for (int32 i = 1; i < Lines.Num(); i++)
	{
		TArray<FString> P; Lines[i].ParseIntoArray(P, TEXT(","));
		if (P.Num() == 6) { Run.Mine.Add(FTransform(FRotator(FCString::Atod(*P[3]), FCString::Atod(*P[4]), FCString::Atod(*P[5])), FVector(FCString::Atod(*P[0]), FCString::Atod(*P[1]), FCString::Atod(*P[2])))); }
	}
	// When it was at each point of the line.
	Run.MyWhen.Init(Run.Best, Run.Line.Num());
	double Near = 0.0, Off = 0.0; int32 Next = 0;
	for (int32 i = 0; i < Run.Mine.Num(); i++)
	{
		Near = FMath::Max(Near, Follow(Run, Run.Mine[i].GetLocation(), Near, Off));
		while (Next < Run.Line.Num() && Run.Along[Next] <= Near) { Run.MyWhen[Next++] = i * 0.1f; }
	}
}

void UBakuRuns::Save(const FRun& Run) const
{
	FString Text = FString::Printf(TEXT("%.2f,%.1f\n"), Run.Best, Run.Along.Last() / 100.0);
	for (const FTransform& P : Run.Mine)
	{
		const FRotator R = P.Rotator(); const FVector A = P.GetLocation();
		Text += FString::Printf(TEXT("%.0f,%.0f,%.0f,%.1f,%.1f,%.1f\n"), A.X, A.Y, A.Z, R.Pitch, R.Yaw, R.Roll);
	}
	FFileHelper::SaveStringToFile(Text, *Kept(Run.Id));
}

FString UBakuRuns::Said(float Seconds) { return FString::Printf(TEXT("%d:%04.1f"), int32(Seconds) / 60, FMath::Fmod(Seconds, 60.0f)); }

void UBakuRuns::Say(const FString& Big, const FString& Small, const FLinearColor& Paint, float Long)
{
	Shown = Long;
	if (!Box) { return; }
	Large->SetText(FText::FromString(Big)); Large->SetColorAndOpacity(Paint); Small_->SetText(FText::FromString(Small));
	Box->SetVisibility(EVisibility::HitTestInvisible);
}

FTransform UBakuRuns::Leads(const FRun& Run, float When) const
{
	const FVector Way = (Run.Line[2] - Run.Line[0]).GetSafeNormal2D(), Right(-Way.Y, Way.X, 0.0);
	FTransform At = DadAt(Run, When);
	At.AddToTranslation(Way * 1400.0 * FMath::Exp(-When / 2.0) + Right * 250.0 * FMath::Exp(-When / 1.2));
	return At;
}

void UBakuRuns::Put(const FTransform& Place, const FVector& Eye, const FVector& Player)
{
	// On the street as it is there, not on the line of the map. Its shape stands on its own zero.
	FTransform At = Place;
	FHitResult Road;
	FCollisionQueryParams Rule(NAME_None, false, GetOwner());
	const FVector A = At.GetLocation();
	if (GetWorld()->LineTraceSingleByChannel(Road, A + FVector(0.0, 0.0, 150.0), A - FVector(0.0, 0.0, 250.0), ECC_WorldStatic, Rule) && Road.ImpactNormal.Z > 0.7) { At.SetLocation(Road.ImpactPoint); }
	// Never in the player's face, and not inside his car.
	const bool bShows = FVector::DistSquared(At.GetLocation(), Eye) > FMath::Square(450.0) && FVector::DistSquared2D(At.GetLocation(), Player) > FMath::Square(330.0);
	// The shapes of the street look along their longer side.
	const FVector Size = Ghost->GetStaticMesh() ? Ghost->GetStaticMesh()->GetBoundingBox().GetSize() : FVector::ZeroVector;
	if (Size.Y >= Size.X) { At.SetRotation(At.GetRotation() * FRotator(0.0, -90.0, 0.0).Quaternion()); }
	Ghost->SetWorldTransform(At);
	if (Ghost->GetVisibleFlag() != bShows) { Ghost->SetVisibility(bShows); }
}

void UBakuRuns::Marks(int32 Which, double From, float Speed)
{
	if (!Strokes) { return; }
	if (Which == INDEX_NONE)
	{
		if (Strokes->GetVisibleFlag()) { Strokes->SetVisibility(false); }
		return;
	}
	const FRun& Run = Runs[Which];
	const bool bFoot = Run.By == TEXT("foot");
	const double Step = bFoot ? Apart / 2.0 : Apart;
	bool bNew = false;
	const int32 First = FMath::CeilToInt32((From + (bFoot ? 200.0 : 700.0)) / Step);
	for (int32 n = First; n < First + Marks_; n++)
	{
		const int32 Slot = n % Marks_;
		FMark& M = Marked[Slot];
		const double Where = n * Step;
		if (M.Way != Which || M.Number != n)
		{
			M.Way = Which; M.Number = n; M.Shows = -1;
			if (Where < Run.Along.Last())
			{
				const int32 i = FMath::Clamp(Algo::UpperBound(Run.Along, Where) - 1, 0, Run.Line.Num() - 2);
				const FVector Flat = (Run.Line[FMath::Min(i + 2, Run.Line.Num() - 1)] - Run.Line[FMath::Max(i - 1, 0)]).GetSafeNormal2D();
				M.At = FMath::Lerp(Run.Line[i], Run.Line[i + 1], (Where - Run.Along[i]) / FMath::Max(Run.Along[i + 1] - Run.Along[i], 1.0));
				FVector Up = FVector::UpVector;
				FHitResult Road;
				FCollisionQueryParams Rule(NAME_None, false, GetOwner());
				if (GetWorld()->LineTraceSingleByChannel(Road, M.At + FVector(0.0, 0.0, 200.0), M.At - FVector(0.0, 0.0, 300.0), ECC_WorldStatic, Rule) && Road.ImpactNormal.Z > 0.7) { M.At = Road.ImpactPoint; Up = Road.ImpactNormal; }
				M.Looks = FRotationMatrix::MakeFromZX(Up, Flat).ToQuat();
			}
		}
		// 0: nothing there, 1: go on, 2: slower, 3: brake.
		int32 Shows = 0;
		if (Where < Run.Along.Last())
		{
			const float Most = Run.Most[FMath::Clamp(Algo::UpperBound(Run.Along, Where) - 1, 0, Run.Line.Num() - 1)];
			Shows = bFoot || Speed < Most ? 1 : Speed < Most * 1.15f ? 2 : 3;
		}
		if (Shows == M.Shows) { continue; }
		M.Shows = Shows; bNew = true;
		// Arrow heads that point along the way; the red ones lie flat across it, so that they can be told apart without the colour.
		// Drawn out along the road, as painted arrows are: from the driver's eye they are pressed flat.
		const double Long = bFoot ? 0.6 : Shows == 3 ? 1.6 : 2.4, Thick = bFoot ? 0.10 : Shows == 3 ? 0.60 : 0.26, Lean = Shows == 3 ? 90.0 : 152.0;
		const FLinearColor Colour = Shows == 3 ? FLinearColor(0.85f, 0.02f, 0.01f) : Shows == 2 ? FLinearColor(0.95f, 0.30f, 0.01f) : FLinearColor(0.90f, 0.62f, 0.10f);
		for (int32 Side = 0; Side < 2; Side++)
		{
			const FQuat Turn = M.Looks * FRotator(0.0, Side ? Lean : -Lean, 0.0).Quaternion();
			const FVector At = M.At + Turn.GetForwardVector() * Long * 46.0 + M.Looks.GetUpVector() * 1.2;
			Strokes->UpdateInstanceTransform(Slot * 2 + Side, FTransform(Turn, At, Shows ? FVector(Long, Thick, 0.012) : FVector::ZeroVector), true, false, true);
			const float Numbers[4] = { Colour.R, Colour.G, Colour.B, 0.5f };
			Strokes->SetCustomData(Slot * 2 + Side, MakeArrayView(Numbers, 4), false);
		}
	}
	if (bNew) { Strokes->MarkRenderStateDirty(); }
	if (!Strokes->GetVisibleFlag()) { Strokes->SetVisibility(true); }
}

void UBakuRuns::Flags(bool bShow)
{
	if (bShow == bFlags || Finish.Num() < 4) { return; }
	bFlags = bShow;
	const FRun& Run = Runs[FMath::Max(On, 0)];
	const FVector To = Run.Line.Last(), Way = (To - Run.Line[Run.Line.Num() - 4]).GetSafeNormal2D(), Right(-Way.Y, Way.X, 0.0);
	for (int32 Side = 0; Side < 2; Side++)
	{
		FVector Foot = To;
		// As far out as there is even ground, so that no pole stands in a house or in the air.
		for (double Out = 750.0; bShow && Out >= 300.0; Out -= 50.0)
		{
			Foot = To + Right * (Side ? Out : -Out);
			FHitResult Ground;
			FCollisionQueryParams Rule(NAME_None, false, GetOwner());
			if (GetWorld()->LineTraceSingleByChannel(Ground, Foot + FVector(0.0, 0.0, 700.0), Foot - FVector(0.0, 0.0, 300.0), ECC_WorldStatic, Rule) && Ground.ImpactNormal.Z > 0.8 && FMath::Abs(Ground.ImpactPoint.Z - To.Z) < 150.0) { Foot = Ground.ImpactPoint; break; }
		}
		// The cloth is four metres long and two high, from its upper corner at the pole. Both fly the same way in the wind, broad side to the driver.
		Finish[Side * 2]->SetWorldTransform(FTransform(FQuat::Identity, Foot + FVector(0.0, 0.0, 340.0), FVector(0.14, 0.14, 6.8)));
		Finish[Side * 2 + 1]->SetWorldTransform(FTransform(Right.Rotation(), Foot + FVector(0.0, 0.0, 670.0)));
		Finish[Side * 2]->SetVisibility(bShow); Finish[Side * 2 + 1]->SetVisibility(bShow);
	}
}

void UBakuRuns::Draw(int32 Which)
{
	if (Which == Drawn) { return; }
	Drawn = Which;
	TArray<FVector2D>& Route = CastChecked<ABakuDrivePawn>(GetOwner())->GetMap()->Route;
	Route.Reset();
	if (Which == INDEX_NONE) { return; }
	const TArray<FVector>& Line = Runs[Which].Line;
	for (int32 i = 0; i < Line.Num(); i += Runs[Which].bFree ? Line.Num() : 2) { Route.Add(FVector2D(Line[i].X / 100.0, -Line[i].Y / 100.0)); }
	Route.Add(FVector2D(Line.Last().X / 100.0, -Line.Last().Y / 100.0));
}

bool UBakuRuns::Fits(const FRun& Run) const
{
	const ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	// The bike he sits on: his own stands somewhere all the time.
	const bool bBike = Car->Rides(), bCar = Car->IsDriven();
	return Run.By == TEXT("any") || (Run.By == TEXT("bike") ? bBike : Run.By == TEXT("foot") ? !bBike && !bCar : bCar);
}

void UBakuRuns::Begin(int32 Which)
{
	Closest = FVector::Dist2D(Runs[Which].Line[0], Runs[Which].Line.Last());
	On = Which; Does = Drives; Time = 0.0f; Gap = 0.0f; Lost = 0.0f; Since = 0.0f; Reached = 0.0; Now.Reset();
	UE_LOG(LogTemp, Display, TEXT("Runs: off on %s"), *Runs[On].Id);
}

void UBakuRuns::End(bool bThere)
{
	FRun& Run = Runs[On];
	Does = bThere ? Ended : Free; Since = 0.0f;
	if (!bThere) { Flags(false); }
	Marks(INDEX_NONE, 0.0, 0.0f);
	Ghost->SetVisibility(false); Draw(INDEX_NONE);
	UE_LOG(LogTemp, Display, TEXT("Runs: %s %s after %.2f s, his father %.2f, best before %.2f"), *Run.Id, bThere ? TEXT("done") : TEXT("left"), Time, Run.Dad, Run.Best);
	if (!bThere) { if (!Run.bFree) { Say(TEXT(""), TEXT("Race left."), White, 4.0f); } return; }
	const bool bFirst = Run.Best <= 0.0f, bBetter = bFirst || Time < Run.Best, bBeats = Time < Run.Dad, bBeatBefore = !bFirst && Run.Best < Run.Dad;
	const float Was = Run.Best;
	FString Small = Run.bFree ? (bBeats ? FString::Printf(TEXT("You were there %.1f s before the train"), Run.Dad - Time) : FString::Printf(TEXT("The train was there %.1f s before you"), Time - Run.Dad)) : bBeats && !bBeatBefore ? FString::Printf(TEXT("You beat your father by %.1f s"), Run.Dad - Time)
		: bBeatBefore ? (bBetter ? FString::Printf(TEXT("Your best, by %.1f s"), Was - Time) : FString::Printf(TEXT("%.1f s behind your best"), Time - Was))
		: FString::Printf(TEXT("Your father was %.1f s faster"), Time - Run.Dad);
	Say(Said(Time), Small + (CastChecked<ABakuDrivePawn>(GetOwner())->IsDriven() ? TEXT("      R  again") : TEXT("")), bBeats && bBetter ? Good : White, 9.0f);
	if (bBetter) { Run.Best = Time; Run.Mine = Now; Save(Run); Load(Run); }
}

bool UBakuRuns::Again()
{
	if (Does != Ended || On == INDEX_NONE || Since > 9.0f) { return false; }
	// Two car lengths before the start, the nose along the way.
	const FRun& Run = Runs[On];
	const FVector Way = (Run.Line[2] - Run.Line[0]).GetSafeNormal2D();
	// On the street as it is there: where the way goes down, the street two lengths behind lies higher than the line.
	FVector Place = Run.Line[0] - Way * 1000.0;
	FHitResult Road;
	FCollisionQueryParams Rule(NAME_None, false, GetOwner());
	if (GetWorld()->LineTraceSingleByChannel(Road, Place + FVector(0.0, 0.0, 300.0), Place - FVector(0.0, 0.0, 400.0), ECC_WorldStatic, Rule) && Road.ImpactNormal.Z > 0.7) { Place = Road.ImpactPoint; }
	if (!CastChecked<ABakuDrivePawn>(GetOwner())->PutBack(FTransform(Way.Rotation(), Place + FVector(0.0, 0.0, 60.0)))) { return false; }
	Does = Free; Since = 0.0f; Before = -1000.0; Flags(false);
	if (Box) { Box->SetVisibility(EVisibility::Collapsed); }
	return true;
}

void UBakuRuns::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	const ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	const APlayerController* Player = GetWorld()->GetFirstPlayerController();
	const FVector At = Car->Here()->GetActorLocation(), Eye = Player && Player->PlayerCameraManager ? Player->PlayerCameraManager->GetCameraLocation() : At;
	Since += Delta;
	// Half of the hits of the testers were cars of the street: there are fewer from the moment he comes near a start.
	if (UBakuTraffic* Traffic = Car->GetTraffic()) { Traffic->Calm = Does == Drives || (Does == Waits && Fits(Runs[On])) ? 0.45f : 1.0f; }
	if (Shown > 0.0f && (Shown -= Delta) <= 0.0f && Box) { Box->SetVisibility(EVisibility::Collapsed); }

	if (Does == Drives)
	{
		FRun& Run = Runs[On];
		Time += Delta;
		const bool bFoot = Run.By == TEXT("foot");
		if (Run.bFree)
		{
			// The train goes on whatever he does. Whoever goes the other way for good has other things to do.
			const double Far = FVector::Dist2D(At, Run.Line.Last());
			Closest = FMath::Min(Closest, Far);
			Say(FString::Printf(TEXT("%.0f"), FMath::Max(Run.Dad - Time, 0.0f)), FString::Printf(TEXT("%s      %.0f m"), Time < Run.Dad ? TEXT("until the train is there") : TEXT("The train was faster"), Far / 100.0), Time < Run.Dad ? White : Late, 1.0f);
			Flags(Far < 30000.0);
			// On the street, not in the train below it.
			if (Far < 1500.0 && FMath::Abs(At.Z - Run.Line.Last().Z) < 800.0) { End(true); return; }
			if (Far > Closest + 35000.0 || Time > 2.0f * Run.Dad) { End(false); }
			return;
		}
		double Off = 0.0;
		Reached = Follow(Run, At, Reached, Off);
		// One wrong turn does not end it, only driving off for good, or getting out.
		const bool bOff = Off > Wide(Run);
		Lost = Off < 60000.0 && Fits(Run) ? 0.0f : Lost + Delta;
		while (Now.Num() * 0.1f <= Time) { Now.Add(FTransform(Car->Here()->GetActorQuat(), At)); }
		// Whoever has beaten the father drives against himself.
		const bool bMine = Run.Best > 0.0f && Run.Best < Run.Dad && Run.Mine.Num() > 1 && Run.MyWhen.Num() == Run.Line.Num();
		if (bFoot) { Ghost->SetVisibility(false); }
		else if (bMine)
		{
			const float k = Time * 10.0f; const int32 i = FMath::Min(int32(k), Run.Mine.Num() - 2);
			FTransform Place; Place.Blend(Run.Mine[i], Run.Mine[i + 1], FMath::Clamp(k - i, 0.0f, 1.0f));
			Put(Place, Eye, At);
		}
		else { Put(Leads(Run, Time), Eye, At); }
		Gap = Time - TimeAt(Run, bMine ? Run.MyWhen : Run.When, Reached);
		const FVector To = Run.Line.Last(), Last = (To - Run.Line[Run.Line.Num() - 4]).GetSafeNormal2D();
		const double Far = FVector::Dist2D(At, To);
		Flags(Far < 30000.0);
		Marks(On, Reached, Car->Here()->GetVelocity().Size() / 100.0f);
		// Off it the seconds behind say nothing; how far it still is always helps.
		if (bOff) { Say(Said(Time), FString::Printf(TEXT("off the way      %.0f m to the flags"), Far / 100.0), White, 1.0f); }
		else { Say(Said(Time), FString::Printf(TEXT("%s  %s%.1f      %.0f m"), bMine ? TEXT("you") : TEXT("Dad"), Gap > 0.0f ? TEXT("+") : TEXT("\u2212"), FMath::Abs(Gap), (Run.Along.Last() - Reached) / 100.0), Gap > 0.0f ? Late : Good, 1.0f); }
		// Through between the flags, or a little beside them.
		const FVector Past = At - To;
		if (Reached > Run.Along.Last() - 3000.0 && FVector::DotProduct(Past, Last) > -200.0 && FMath::Abs(Past.X * Last.Y - Past.Y * Last.X) < (bFoot ? 800.0 : 1800.0)) { End(true); return; }
		if (Lost > 10.0f || Time > 4.0f * Run.Dad) { End(false); }
		return;
	}

	if (Does == Ended && Since > 9.0f) { Does = Free; Flags(false); }
	if (Does == Ended) { return; }
	// The nearest start. His car waits there, a little ahead of the line.
	int32 Next = INDEX_NONE; double Least = FMath::Square(20000.0);
	for (int32 i = 0; i < Runs.Num(); i++)
	{
		const double Far = FVector::DistSquared2D(Runs[i].Line[0], At);
		if (Far < Least) { Least = Far; Next = i; }
	}
	if (Next == INDEX_NONE) { if (Ghost->GetVisibleFlag()) { Ghost->SetVisibility(false); } Does = Free; On = INDEX_NONE; Draw(INDEX_NONE); Marks(INDEX_NONE, 0.0, 0.0f); return; }
	const FRun& Run = Runs[Next];
	const FVector Way = (Run.Line[2] - Run.Line[0]).GetSafeNormal2D(), To = At - Run.Line[0];
	const double Past = FVector::DotProduct(To, Way), Aside = FMath::Abs(To.X * Way.Y - To.Y * Way.X);
	if (On != Next) { Before = Past; }
	On = Next; Does = Waits; Draw(Fits(Runs[Next]) ? Next : INDEX_NONE);
	const bool bCarThere = !Run.bFree && Run.By != TEXT("foot"), bFits = Fits(Run);
	// From the start on, so that he sees where it goes before he goes.
	Marks(bFits && !Run.bFree && Least < FMath::Square(9000.0) ? Next : INDEX_NONE, 0.0, 0.0f);
	if (bCarThere) { Put(Leads(Run, 0.0f), Eye, At); } else if (Ghost->GetVisibleFlag()) { Ghost->SetVisibility(false); }
	if (bFits && Least < FMath::Square(bCarThere ? 6000.0 : 2500.0) && Past < 0.0 && Shown <= 0.0f)
	{
		if (Run.bFree) { Say(Run.Name, FString::Printf(TEXT("The train needs %.0f seconds. Any way you like."), Run.Dad), White, 0.5f); }
		else Say(Run.Name, FString::Printf(TEXT("Dad: %s%s%s"), *Said(Run.Dad), *(Run.Best > 0.0f ? TEXT("      you: ") + Said(Run.Best) : FString()), bCarThere ? TEXT("      drive past his car") : TEXT("")), White, 0.5f);
	}
	const FVector Goes = Car->Here()->GetVelocity();
	if (bFits && FMath::Abs(At.Z - Run.Line[0].Z) < 800.0 && Before < 0.0 && Past >= 0.0 && Past - Before < 500.0 && Aside < (bCarThere ? 900.0 : Run.bFree ? 1500.0 : 500.0) && FVector::DotProduct(Goes, Way) > 100.0) { Begin(Next); }
	Before = Past;
}
