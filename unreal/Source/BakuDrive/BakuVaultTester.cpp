#include "BakuVaultTester.h"
#include "BakuDrive.h"
#include "BakuDrivePawn.h"
#include "BakuVault.h"
#include "BakuWalker.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/LocalPlayer.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EnhancedInputSubsystems.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformMisc.h"
#include "InputAction.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "UnrealClient.h"
#include "UObject/StructOnScope.h"

namespace
{
	/** What it is, how high and deep (cm), and whether he ends behind it (1), on it (2) or before it (0). */
	struct FWall { const TCHAR* Name; double High, Deep; int32 Ends; };
	const FWall Walls[] = { { TEXT("a bench"), 50.0, 50.0, 1 }, { TEXT("a garden wall"), 100.0, 30.0, 1 }, { TEXT("a thick wall (no climbing yet)"), 110.0, 120.0, 0 }, { TEXT("a platform (no climbing yet)"), 190.0, 700.0, 0 }, { TEXT("a high wall"), 340.0, 60.0, 0 } };
	const FVector Floor(0.0, 0.0, 60000.0);
	double Takes = 170.0;							// cm before the wall he jumps, `-BakuTakes=`
	constexpr double Lane = 1500.0, Stands = 900.0;	// from lane to lane, and from him to the wall
	FVector Before(int32 i) { return Floor + FVector(0.0, i * Lane, 50.0); }
}

// What Epic's own check answers here, for the log: whether it finds nothing to go over, or no animation for it. When it finds one he goes.
static void Ask(ABakuWalker* Man)
{
	UFunction* Give = nullptr;
	for (TFieldIterator<UFunction> It(Man->GetClass()); It; ++It) { if (It->GetName().Contains(TEXT("Traversal"))) { UE_LOG(LogBakuDrive, Display, TEXT("Climbing: he can %s"), *It->GetName()); if (It->GetName().Contains(TEXT("CheckInputs"))) { Give = *It; } } }
	UActorComponent* Does = nullptr;
	for (UActorComponent* One : Man->GetComponents()) { if (One && One->GetClass()->GetName().Contains(TEXT("TraversalLogic"))) { Does = One; } }
	UFunction* Try = Does ? Does->FindFunction(TEXT("TryTraversalAction")) : nullptr;
	if (!Give || !Try) { UE_LOG(LogBakuDrive, Display, TEXT("Climbing: cannot be asked, %d %d"), Give != nullptr, Try != nullptr); return; }
	FStructOnScope Given(Give), Tried(Try);
	Man->ProcessEvent(Give, Given.GetStructMemory());
	for (TFieldIterator<FStructProperty> From(Give); From && From->HasAnyPropertyFlags(CPF_Parm); ++From)
	{
		for (TFieldIterator<FStructProperty> To(Try); To && To->HasAnyPropertyFlags(CPF_Parm); ++To)
		{
			if (From->Struct != To->Struct) { continue; }
			To->CopyCompleteValue(To->ContainerPtrToValuePtr<void>(Tried.GetStructMemory()), From->ContainerPtrToValuePtr<void>(Given.GetStructMemory()));
			FString Said; From->ExportTextItem_InContainer(Said, Given.GetStructMemory(), nullptr, nullptr, PPF_None);
			UE_LOG(LogBakuDrive, Display, TEXT("Climbing: he gives %s"), *Said);
		}
	}
	Does->ProcessEvent(Try, Tried.GetStructMemory());
	for (TFieldIterator<FBoolProperty> It(Try); It; ++It) { if (It->HasAnyPropertyFlags(CPF_OutParm)) { UE_LOG(LogBakuDrive, Display, TEXT("Climbing: %s %d"), *It->GetName(), It->GetPropertyValue_InContainer(Tried.GetStructMemory())); } }
}

UBakuVaultTester::UBakuVaultTester() { PrimaryComponentTick.bCanEverTick = true; }

void UBakuVaultTester::BeginPlay()
{
	Super::BeginPlay();
	FParse::Value(FCommandLine::Get(), TEXT("BakuTakes="), Takes);
	UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
	const auto Box = [&](const FVector& Middle, const FVector& Size)
	{
		AStaticMeshActor* One = GetWorld()->SpawnActor<AStaticMeshActor>(Middle, FRotator::ZeroRotator);
		One->SetMobility(EComponentMobility::Movable);
		One->GetStaticMeshComponent()->SetStaticMesh(Cube);
		One->SetActorScale3D(Size / 100.0);
	};
	Box(Floor + FVector(0.0, 3000.0, 0.0), FVector(8000.0, 12000.0, 100.0));
	for (int32 i = 0; i < int32(UE_ARRAY_COUNT(Walls)); i++) { Box(Before(i) + FVector(Stands + Walls[i].Deep * 0.5, 0.0, Walls[i].High * 0.5), FVector(Walls[i].Deep, 600.0, Walls[i].High)); }
}

void UBakuVaultTester::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	Clock += Delta;
	ABakuWalker* Man = Car->OnFoot();
	if (!Man) { if (Clock > 3.0f && !Car->GetOut() && Clock > 25.0f) { Text += TEXT("BAD  he does not get out of the car\n"); bGood = false; Finish(); } return; }
	UBakuVault* Vault = Man->FindComponentByClass<UBakuVault>();
	if (!Vault || !Man->IsEpics()) { Text += TEXT("BAD  no climbing here\n"); bGood = false; Finish(); return; }
	const double Half = Man->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
	const auto Put = [&](int32 i) { Man->SetActorLocationAndRotation(Before(i) + FVector(0.0, 0.0, Half + 4.0), FRotator::ZeroRotator, false, nullptr, ETeleportType::TeleportPhysics); Clock = 0.0f; Jumped = -1.0f; Top = 0.0f; Had = Vault->Done; Shots = 0; };
	if (Part < 0) { if (Clock > 4.0f) { Part = 0; Put(0); } return; }
	const FWall& Wall = Walls[Part];
	const FVector At = Man->GetActorLocation() - Before(Part);
	const double Feet = At.Z - Half;
	Top = FMath::Max(Top, float(Feet));
	if (Clock < 1.0f) { return; }
	const bool bPast = Wall.Ends == 1 ? At.X > Stands + Wall.Deep + 40.0 : At.X > Stands + 60.0;
	Man->Walk(bPast ? FVector::ZeroVector : FVector::ForwardVector, false);
	// He jumps a step and a half before it.
	if (Jumped < 0.0f && At.X > Stands - Takes)
	{
		Jumped = Clock;
		const APlayerController* Hand = Cast<APlayerController>(Man->GetController());
		UEnhancedInputLocalPlayerSubsystem* Keys = Hand && Hand->GetLocalPlayer() ? Hand->GetLocalPlayer()->GetSubsystem<UEnhancedInputLocalPlayerSubsystem>() : nullptr;
		const UInputAction* Space = LoadObject<UInputAction>(nullptr, TEXT("/Game/Input/IA_Jump.IA_Jump"));
		if (FParse::Param(FCommandLine::Get(), TEXT("BakuAsk"))) { Ask(Man); }
		else if (Keys && Space) { Keys->InjectInputForAction(Space, FInputActionValue(true), {}, {}); }
	}
	if (FString Folder; Jumped > 0.0f && Shots < 4 && Clock > Jumped + 0.15f + 0.25f * Shots && FParse::Value(FCommandLine::Get(), TEXT("BakuShots="), Folder)) { FScreenshotRequest::RequestScreenshot(Folder / FString::Printf(TEXT("vault%d_%d.png"), Part, Shots), false, false); Shots++; }
	if (Jumped < 0.0f ? Clock < 9.0f : Clock < Jumped + 3.0f) { return; }
	const bool bUsed = Vault->Done > Had, bStands = Man->GetCharacterMovement()->IsMovingOnGround();
	const bool bRight = bStands && (Wall.Ends == 1 ? bUsed && bPast && Feet < 20.0 : Wall.Ends == 2 ? bUsed && Feet > Wall.High - 12.0 : !bUsed && At.X < Stands && Feet < 20.0);
	Text += FString::Printf(TEXT("%s  %s, %.0f cm high and %.0f deep: %s, he is %.0f cm %s its front, %.0f cm high, was %.0f cm high at most\n"), bRight ? TEXT("good") : TEXT("BAD "), Wall.Name, Wall.High, Wall.Deep,
		bUsed ? TEXT("Epic's move") : TEXT("no move"), FMath::Abs(At.X - Stands), At.X > Stands ? TEXT("behind") : TEXT("before"), Feet, Top);
	bGood &= bRight;
	if (++Part >= int32(UE_ARRAY_COUNT(Walls))) { Finish(); return; }
	Put(Part);
}

void UBakuVaultTester::Finish()
{
	Text += bGood ? TEXT("VAULT OK\n") : TEXT("VAULT FAILED\n");
	UE_LOG(LogBakuDrive, Display, TEXT("%s"), *Text);
	FString Report;
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuReport="), Report)) { FFileHelper::SaveStringToFile(Text, *Report); }
	SetComponentTickEnabled(false);
	FPlatformMisc::RequestExit(false);
}
