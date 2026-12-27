#include "BakuDiary.h"
#include "BakuBreak.h"
#include "BakuChase.h"
#include "BakuCrash.h"
#include "BakuDrivePawn.h"
#include "BakuDriving.h"
#include "BakuHelp.h"
#include "BakuRest.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "HAL/FileManager.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"

UBakuDiary::UBakuDiary()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
}

void UBakuDiary::BeginPlay()
{
	Super::BeginPlay();
	const FString Given(FCommandLine::Get());
	for (const TCHAR* Robot : { TEXT("BakuRobot"), TEXT("BakuHandling"), TEXT("BakuRam"), TEXT("BakuViews="), TEXT("BakuBreakTest"), TEXT("BakuNoDiary"), TEXT("nullrhi"), TEXT("unattended") })
	{
		if (Given.Contains(Robot)) { SetComponentTickEnabled(false); return; }
	}
	const FString Folder = FPaths::ConvertRelativePathToFull(FPaths::ProjectLogDir());
	TArray<FString> Old;
	IFileManager::Get().FindFiles(Old, *(Folder / TEXT("BakuDiary-*.csv")), true, false);
	Old.Sort();
	for (int32 i = 0; i + 7 < Old.Num(); i++) { IFileManager::Get().Delete(*(Folder / Old[i])); }
	File = Folder / FString::Printf(TEXT("BakuDiary-%s.csv"), *FDateTime::Now().ToString(TEXT("%Y%m%d-%H%M%S")));
	Lines = TEXT("s,x,y,kmh,gas,brake,hand,key,wheels,turn,way,slide,drift,lean,down,crashes,broken,ms,worst_ms,height,gb\n");
}

void UBakuDiary::Write()
{
	if (!File.IsEmpty() && !Lines.IsEmpty()) { FFileHelper::SaveStringToFile(Lines, *File, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM, &IFileManager::Get(), FILEWRITE_Append); }
	Lines.Reset(); Unsaved = 0.0f;
}

void UBakuDiary::EndPlay(EEndPlayReason::Type Why)
{
	Write();
	Super::EndPlay(Why);
}

void UBakuDiary::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	Clock += Delta; Since += Delta; Unsaved += Delta; Pictures++; Longest = FMath::Max(Longest, Delta);
	if (Since < 0.1f) { return; }
	const ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	const USkeletalMeshComponent* Body = Car->GetMesh();
	const UBakuDriving* Hands = Car->GetDriving();
	UChaosWheeledVehicleMovementComponent* Drive = Car->GetChaosVehicleMovement();
	const FVector At = Body->GetComponentLocation() / 100.0, Goes = Body->GetPhysicsLinearVelocity() / 100.0;
	const float Points = Body->GetComponentRotation().Yaw, Heads = Goes.Size2D() > 1.5 ? float(Goes.Rotation().Yaw) : Points;
	int32 Down = 0;
	for (int32 i = 0; i < Drive->GetNumWheels(); i++) { Down += Drive->GetWheelState(i).bInContact ? 1 : 0; }
	if (Clock > Asked + 1.0)
	{
		Asked = Clock; Held = BakuRest::Holds();
		// The game takes up to 14 GB. Much more is a fault, and the computer gets slow for everything else.
		if (Held > 30.0) { Car->GetHelp()->Tell(TEXT("The game takes too much memory. Please close it and open it again.")); }
	}
	Lines += FString::Printf(TEXT("%.1f,%.1f,%.1f,%.0f,%.1f,%.1f,%d,%.1f,%.2f,%.0f,%.0f,%.0f,%.1f,%.0f,%d,%d,%d,%.0f,%.0f,%.0f,%.1f\n"), Clock, At.X, -At.Y, Goes.Size2D() * 3.6, Hands->GasPressed(), Hands->BrakePressed(), Hands->IsHand() ? 1 : 0,
		Hands->SteerPressed(), Hands->Turned(), FMath::FindDeltaAngleDegrees(Yaw, Points) / Since, FMath::FindDeltaAngleDegrees(Way, Heads) / Since, Hands->Slide, Hands->Drifting, Body->GetComponentRotation().Roll, Down,
		Car->GetCrash()->Count, Car->GetBreaks()->Count, 1000.0f * Since / Pictures, 1000.0f * Longest, Car->GetChase()->GetHeight(), Held);
	Yaw = Points; Way = Heads; Since = 0.0f; Pictures = 0; Longest = 0.0f;
	// To the disk only now and then, and never while the car is fast, unless it has been long.
	if (Unsaved > 20.0f || (Unsaved > 5.0f && Goes.Size() < 3.0)) { Write(); }
}
