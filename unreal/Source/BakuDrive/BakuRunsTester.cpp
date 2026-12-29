#include "BakuRunsTester.h"
#include "BakuBike.h"
#include "BakuDrivePawn.h"
#include "BakuRuns.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Algo/BinarySearch.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformMisc.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"

UBakuRunsTester::UBakuRunsTester()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PrePhysics;
}

void UBakuRunsTester::Check(bool bGood, const FString& Words)
{
	Bad += bGood ? 0 : 1;
	Text += Words + (bGood ? TEXT(": ok\n") : TEXT(": BAD\n"));
}

void UBakuRunsTester::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	const UBakuRuns* Runs = Car->GetRuns();
	Clock += Delta;
	if (Clock < 0.0f) { return; }
	static const float Faster[] = { 0.95f, 0.90f, 0.85f, 0.95f, 0.90f };
	if (Runs && Runs->All().Num() > 1 && Round < 5)
	{
		// The last round is a way on foot, while his motorcycle stands parked: with a motorcycle in the world no way on foot began (28 Dec 2026).
		const bool bFoot = Round == 4;
		const UBakuRuns::FRun& Run = Runs->All()[bFoot ? 1 : 0];
		const TArray<FVector>& Line = Run.Line;
		const FVector Way = (Line[2] - Line[0]).GetSafeNormal2D();
		if (bFoot && !bOut)
		{
			const TArray<FVector>& Road = Runs->All()[0].Line;
			Car->SetActorLocationAndRotation(Road[0] + (Road[2] - Road[0]) * double(FMath::FloorToInt(Clock) % 8) + FVector(0.0, 0.0, 40.0), (Road[2] - Road[0]).Rotation(), false, nullptr, ETeleportType::TeleportPhysics);
			Car->GetMesh()->SetPhysicsLinearVelocity(FVector::ZeroVector);
			bOut = Car->GetOut();
			if (!bOut && Clock < 30.0f) { return; }
			Check(bOut && Car->GetBike() && !Car->Rides(), TEXT("on foot, and the motorcycle stands parked"));
			if (!bOut) { Round = 5; return; }
			Clock = 0.0f;
		}
		bWent |= Runs->State() == UBakuRuns::Drives;
		FVector Place, Looks = Way; double Pace = 1000.0;
		if (!bWent)
		{
			// Rolls over the start at 36 km/h.
			At += 1000.0 * Delta; Place = Line[0] + Way * At;
		}
		else
		{
			const float When = Runs->Clock() / Faster[Round];
			const int32 i = FMath::Clamp(Algo::UpperBound(Run.When, When) - 1, 0, Line.Num() - 2);
			Place = FMath::Lerp(Line[i], Line[i + 1], double(FMath::Clamp((When - Run.When[i]) / FMath::Max(Run.When[i + 1] - Run.When[i], 0.001f), 0.0f, 1.0f)));
			Looks = (Line[i + 1] - Line[i]).GetSafeNormal2D();
			// A wrong turn, 80 m beside the way for a fifth of it; and driving off for good.
			if (Round == 2 && When > Run.Dad * 0.3f && When < Run.Dad * 0.5f) { Place += FVector(-Looks.Y, Looks.X, 0.0) * 8000.0; }
			if (Round == 3 && When > Run.Dad * 0.3f) { Place += FVector(-Looks.Y, Looks.X, 0.0) * 70000.0; }
			if (Runs->State() == UBakuRuns::Drives && Round == 0 && Runs->Clock() > 5.0f) { WorstGap = FMath::Max(WorstGap, FMath::Abs(Runs->Behind() - Runs->Clock() * (1.0f - 1.0f / Faster[Round]))); }
		}
		if (ACharacter* He = bFoot ? const_cast<ACharacter*>(Cast<ACharacter>(Car->Here())) : nullptr)
		{
			He->SetActorLocation(Place + FVector(0.0, 0.0, 100.0), false, nullptr, ETeleportType::TeleportPhysics);
			He->GetCharacterMovement()->Velocity = Looks * Pace;
		}
		else
		{
			Car->SetActorLocationAndRotation(Place + FVector(0.0, 0.0, 40.0), Looks.Rotation(), false, nullptr, ETeleportType::TeleportPhysics);
			Car->GetMesh()->SetPhysicsLinearVelocity(Looks * Pace);
		}
		const bool bOver = bWent && Runs->State() != UBakuRuns::Drives;
		if (bOver && Round < 3)
		{
			Check(Runs->State() == UBakuRuns::Ended && FMath::IsNearlyEqual(Run.Best, Run.Dad * Faster[Round], 0.6f), FString::Printf(TEXT("round %d: %.2f s where the father took %.2f"), Round + 1, Run.Best, Run.Dad));
			Check(Run.Mine.Num() > int32(Run.Best * 9.0f) && Run.MyWhen.Num() == Line.Num() && FMath::Abs(Run.MyWhen[Line.Num() / 2] - Run.When[Line.Num() / 2] * Faster[Round]) < 0.6f, TEXT("  the drive was kept and goes ahead next time"));
			if (Round == 2) { Text += TEXT("  with a wrong turn on the way, and it still counts\n"); }
			if (Round == 0) { Check(WorstGap < 0.5f, FString::Printf(TEXT("  the seconds shown on the way are at most %.2f wrong"), WorstGap)); }
		}
		if (bOver && Round == 3) { Check(Runs->State() == UBakuRuns::Free || Runs->State() == UBakuRuns::Waits, TEXT("round 4: off for good, the clock stops without a result")); }
		if (bOver && bFoot) { Check(Runs->State() == UBakuRuns::Ended && FMath::IsNearlyEqual(Run.Best, Run.Dad * Faster[Round], 0.6f), FString::Printf(TEXT("round 5, on foot: %.2f s where the father took %.2f"), Run.Best, Run.Dad)); }
		if (bOver) { Round++; bWent = false; At = -3000.0; Clock = -10.0f; }
		if (Clock < (bFoot ? 60.0f : 400.0f) && Round < 5) { return; }
	}
	Check(Runs && Runs->All().Num(), TEXT("there are ways"));
	Check(Round == 5, FString::Printf(TEXT("%d of 5 rounds"), Round));
	Text += Bad ? TEXT("RUNS FAILED\n") : TEXT("RUNS OK\n");
	FString File;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuReport="), File)) { FFileHelper::SaveStringToFile(Text, *File); }
	if (Runs) { for (const UBakuRuns::FRun& Run : Runs->All()) { IFileManager::Get().Delete(*UBakuRuns::Kept(Run.Id)); } }
	SetComponentTickEnabled(false);
	FPlatformMisc::RequestExit(false);
}
