#include "BakuWalker.h"
#include "BakuBike.h"
#include "BakuNight.h"
#include "BakuBody.h"
#include "BakuDrive.h"
#include "BakuDrivePawn.h"
#include "BakuHelp.h"
#include "BakuMetro.h"
#include "BakuMetroRide.h"
#include "BakuSounds.h"
#include "BakuStory.h"
#include "BakuTraffic.h"
#include "BakuVault.h"
#include "Animation/AnimInstance.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/InputComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/AssetManager.h"
#include "Engine/LocalPlayer.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StreamableManager.h"
#include "EnhancedInputSubsystems.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "InputMappingContext.h"
#include "Misc/PackageName.h"

namespace
{
	constexpr float Strolls = 165.0f, Goes = 262.0f, Runs = 620.0f;	// cm/s. The moves were made at 139, 241 and 589: 313 played the run at half its speed, like slow motion
	constexpr double Reach = 260.0;						// cm from the side of a car
	// Made by tools/walking.zsh
	const TCHAR* EpicsWalker = TEXT("/Game/Walking/BP_Walker.BP_Walker_C"), *HisBody = TEXT("/Game/Walking/Player.Player"), *HisMoves = TEXT("/Game/Walking/ABP_Player.ABP_Player_C");

	template <class T> T* Find(const TCHAR* Path) { return FPackageName::DoesPackageExist(FPackageName::ObjectPathToPackageName(FString(Path))) ? LoadObject<T>(nullptr, Path) : nullptr; }
}

ABakuWalker::ABakuWalker()
{
	PrimaryActorTick.bCanEverTick = true;
	SpawnCollisionHandlingMethod = ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn;
	GetCapsuleComponent()->InitCapsuleSize(30.0f, 90.0f);
	GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	bUseControllerRotationYaw = bUseControllerRotationPitch = bUseControllerRotationRoll = false;
	UCharacterMovementComponent* Legs = GetCharacterMovement();
	Legs->bOrientRotationToMovement = true;
	Legs->RotationRate = FRotator(0.0, 540.0, 0.0);
	Legs->MaxWalkSpeed = Strolls;
	Legs->MaxAcceleration = 1400.0f;
	Legs->BrakingDecelerationWalking = 1500.0f;
	Legs->JumpZVelocity = 430.0f;
	Legs->AirControl = 0.25f;
	Legs->MaxStepHeight = 48.0f;
	Legs->SetWalkableFloorAngle(50.0f);
	Legs->PushForceFactor = 20000.0f;	// he leans on a car, he does not shove it down the street
	Arm = CreateDefaultSubobject<USpringArmComponent>(TEXT("Arm"));
	Arm->SetupAttachment(GetCapsuleComponent());
	Arm->SetRelativeLocation(FVector(0.0, 0.0, 62.0));
	Arm->TargetArmLength = 330.0f;
	Arm->SocketOffset = FVector(0.0, 42.0, 14.0);
	Arm->bUsePawnControlRotation = true;
	Arm->bEnableCameraLag = true;
	Arm->CameraLagSpeed = 14.0f;
	Arm->ProbeSize = 14.0f;
	Eye = CreateDefaultSubobject<UCameraComponent>(TEXT("Eye"));
	Eye->SetupAttachment(Arm);
	Eye->SetFieldOfView(78.0f);
	GetMesh()->SetRelativeLocationAndRotation(FVector(0.0, 0.0, -91.0), FRotator(0.0, -90.0, 0.0));
	GetMesh()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}

TSharedPtr<FStreamableHandle> ABakuWalker::Fetch()
{
	TArray<FSoftObjectPath> Parts;
	for (const TCHAR* Part : { EpicsWalker, HisBody, HisMoves }) { if (FPackageName::DoesPackageExist(FPackageName::ObjectPathToPackageName(FString(Part)))) { Parts.Add(FSoftObjectPath(FString(Part))); } }
	return Parts.Num() == 3 ? UAssetManager::GetStreamableManager().RequestAsyncLoad(Parts) : nullptr;
}

UClass* ABakuWalker::Best()
{
	UClass* Epics = Find<UClass>(EpicsWalker);
	return Epics && Epics->IsChildOf(StaticClass()) ? Epics : StaticClass();
}

void ABakuWalker::Wish(const TCHAR* What, bool bOn)
{
	const FStructProperty* State = FindFProperty<FStructProperty>(GetClass(), TEXT("CharacterInputState"));
	if (!State) { return; }
	// Unreal puts a number behind the name of a field that was made in the editor.
	for (TFieldIterator<FBoolProperty> It(State->Struct); It; ++It) { if (It->GetName().StartsWith(What)) { It->SetPropertyValue_InContainer(State->ContainerPtrToValuePtr<void>(this), bOn); } }
}

bool ABakuWalker::ArmsHang() const
{
	const USkeletalMeshComponent* Seen = Shown ? Shown.Get() : GetMesh();
	double Least = 1.0e9;
	for (const TCHAR* Side : { TEXT("l"), TEXT("r") }) { Least = FMath::Min(Least, Seen->GetBoneLocation(*FString::Printf(TEXT("upperarm_%s"), Side)).Z - Seen->GetBoneLocation(*FString::Printf(TEXT("hand_%s"), Side)).Z); }
	return Seen->IsVisible() && Least > 25.0;
}

const TCHAR* ABakuWalker::Keys() const
{
	return bEpic ? TEXT("W A S D  run      Ctrl  walk      Shift  faster      Space  jump      C  crouch      F  get in, any parked car will do")
		: TEXT("W A S D  walk      Shift  run      Space  jump      F  get in, any parked car will do");
}

void ABakuWalker::EpicsKeys(bool bOn)
{
	const APlayerController* Hand = Cast<APlayerController>(GetController());
	UEnhancedInputLocalPlayerSubsystem* Keys = bEpic && Hand && Hand->GetLocalPlayer() ? Hand->GetLocalPlayer()->GetSubsystem<UEnhancedInputLocalPlayerSubsystem>() : nullptr;
	const UInputMappingContext* Map = Keys ? Find<UInputMappingContext>(TEXT("/Game/Input/IMC_Sandbox.IMC_Sandbox")) : nullptr;
	if (!Map) { return; }
	if (bOn) { Keys->AddMappingContext(Map, 10); } else { Keys->RemoveMappingContext(Map); }
}

void ABakuWalker::PossessedBy(AController* Hand) { bEpic = !GetClass()->HasAnyClassFlags(CLASS_Native); Super::PossessedBy(Hand); EpicsKeys(true); }
void ABakuWalker::UnPossessed() { EpicsKeys(false); Super::UnPossessed(); }

void ABakuWalker::PawnClientRestart()
{
	Super::PawnClientRestart();
	// The cross of the gamepad is the clock of the game; Epic changes the camera with it, which the mouse wheel does too.
	if (bEpic && InputComponent)
	{
		InputComponent->KeyBindings.RemoveAll([this](const FInputKeyBinding& One) { return (One.Chord.Key == EKeys::Gamepad_DPad_Up || One.Chord.Key == EKeys::Gamepad_DPad_Down) && One.KeyDelegate.GetUObject() == this; });
	}
}

void ABakuWalker::BeginPlay()
{
	bEpic = !GetClass()->HasAnyClassFlags(CLASS_Native);
	Super::BeginPlay();
	Dry = GetActorLocation();
	if (bEpic)
	{
		Eye->DestroyComponent(); Arm->DestroyComponent();
		Wish(TEXT("WantsToStrafe"), false);	// he looks where he goes, not where the camera looks
		USkeletalMesh* His = Find<USkeletalMesh>(HisBody);
		UClass* Follows = Find<UClass>(HisMoves);
		if (!His || !Follows) { return; }	// then Epic's own figure is seen
		Shown = NewObject<USkeletalMeshComponent>(this, TEXT("Shown"));
		Shown->ComponentTags.Add(TEXT("Player"));	// Epic's blueprint finds by this name how a body follows
		Shown->SetupAttachment(GetMesh());
		Shown->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Shown->SetSkeletalMeshAsset(His);
		Shown->SetAnimInstanceClass(Follows);
		Shown->RegisterComponent();
		Shown->AddTickPrerequisiteComponent(GetMesh());
		GetMesh()->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
		GetMesh()->SetVisibility(false);
		NewObject<UBakuVault>(this, TEXT("Vault"))->RegisterComponent();	// Space goes over walls and up on things
		return;
	}
	USkeletalMesh* Body = Find<USkeletalMesh>(TEXT("/Game/People/Player.Player"));
	if (!Body) { Body = Find<USkeletalMesh>(TEXT("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple.SKM_Manny_Simple")); }
	if (Body)
	{
		GetMesh()->SetSkeletalMeshAsset(Body);
		if (UClass* Moves = Find<UClass>(TEXT("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed.ABP_Unarmed_C"))) { GetMesh()->SetAnimInstanceClass(Moves); }
	}
}

void ABakuWalker::SetupPlayerInputComponent(UInputComponent* Keys)
{
	Super::SetupPlayerInputComponent(Keys);
	Keys->BindKey(EKeys::T, IE_Pressed, GetWorld()->GetSubsystem<UBakuNight>(), &UBakuNight::Next);
	Keys->BindKey(EKeys::Gamepad_DPad_Up, IE_Pressed, GetWorld()->GetSubsystem<UBakuNight>(), &UBakuNight::Next);
	Keys->BindKey(EKeys::F, IE_Pressed, this, &ABakuWalker::Door);
	Keys->BindKey(EKeys::Gamepad_FaceButton_Top, IE_Pressed, this, &ABakuWalker::Door);
	Keys->BindKey(EKeys::R, IE_Pressed, this, &ABakuWalker::Back);
	if (bEpic) { return; }	// all others are Epic's
	// The keys as they are: the car's own actions belong to the car.
	Keys->BindAxisKey(EKeys::Gamepad_LeftY, this, &ABakuWalker::Ahead);
	Keys->BindAxisKey(EKeys::Gamepad_LeftX, this, &ABakuWalker::Aside);
	Keys->BindAxisKey(EKeys::Gamepad_RightX, this, &ABakuWalker::StickAside);
	Keys->BindAxisKey(EKeys::Gamepad_RightY, this, &ABakuWalker::StickUp);
	Keys->BindKey(EKeys::Gamepad_LeftThumbstick, IE_Pressed, this, &ABakuWalker::Run);
	Keys->BindKey(EKeys::Gamepad_LeftThumbstick, IE_Released, this, &ABakuWalker::NoRun);
	Keys->BindAxisKey(EKeys::MouseX, this, &ABakuWalker::MouseAside);
	Keys->BindAxisKey(EKeys::MouseY, this, &ABakuWalker::MouseUp);
	Keys->BindKey(EKeys::LeftShift, IE_Pressed, this, &ABakuWalker::Run);
	Keys->BindKey(EKeys::LeftShift, IE_Released, this, &ABakuWalker::NoRun);
	Keys->BindKey(EKeys::Gamepad_FaceButton_Bottom, IE_Pressed, this, &ACharacter::Jump);
	Keys->BindKey(EKeys::SpaceBar, IE_Pressed, this, &ACharacter::Jump);
	Keys->BindKey(EKeys::SpaceBar, IE_Released, this, &ACharacter::StopJumping);
}

void ABakuWalker::Ahead(float Value) { if (FMath::Abs(Value) > 0.15f) { AddMovementInput(FRotator(0.0, GetControlRotation().Yaw, 0.0).Vector(), Value); } }
void ABakuWalker::Aside(float Value) { if (FMath::Abs(Value) > 0.15f) { AddMovementInput(FRotator(0.0, GetControlRotation().Yaw + 90.0, 0.0).Vector(), Value); } }
/** A stick turns the view as long as it is held, whatever the picture rate: degrees a second. */
void ABakuWalker::Turn(float Aside, float Up)
{
	if (!Controller) { return; }
	const float Delta = GetWorld()->GetDeltaSeconds();
	FRotator Sees = Controller->GetControlRotation();
	Sees.Yaw += Aside * 150.0f * Delta;
	Sees.Pitch = FMath::Clamp(FRotator::NormalizeAxis(Sees.Pitch) + Up * 95.0f * Delta, -70.0f, 60.0f);
	Controller->SetControlRotation(Sees);
}
void ABakuWalker::StickAside(float Value) { if (FMath::Abs(Value) > 0.12f) { Turn(Value, 0.0f); } }
void ABakuWalker::StickUp(float Value) { if (FMath::Abs(Value) > 0.12f) { Turn(0.0f, Value); } }
void ABakuWalker::MouseAside(float Value) { if (Value != 0.0f && FMath::Abs(Value) < 60.0f) { AddControllerYawInput(Value); } }
void ABakuWalker::MouseUp(float Value) { if (Value != 0.0f && FMath::Abs(Value) < 60.0f) { AddControllerPitchInput(-Value); } }

void ABakuWalker::Back()
{
	// Below the street his car is far over him, behind a city that is not there just now.
	if (UBakuMetroRide::Rescue(this) || !Car.IsValid()) { return; }
	// To the door of his car. When he stands there already, or both doors are blocked, out onto the next street.
	const FTransform Last = Car->GetBody()->Stands();
	const bool bThere = FVector::Dist(Last.GetLocation(), GetActorLocation()) < 450.0;
	for (const double Side : { -165.0, 165.0 })
	{
		FVector Here;
		if (bThere || !Car->RoomBeside(Last, FVector(10.0, Side, 0.0), Here, this)) { continue; }
		SetActorLocation(Here, false, nullptr, ETeleportType::TeleportPhysics);
		GetCharacterMovement()->StopMovementImmediately();
		if (GetController()) { GetController()->SetControlRotation(FRotator(-8.0, (Last.GetLocation() - Here).Rotation().Yaw, 0.0)); }
		return;
	}
	FTransform Spot;
	if ( Car->GetHelp()->RoadNear(GetActorLocation(), GetActorRotation().Yaw, Spot, bThere ? 900.0f : 0.0f)) { SetActorLocation(Spot.GetLocation() + FVector(0.0, 0.0, 120.0), false, nullptr, ETeleportType::TeleportPhysics); GetCharacterMovement()->StopMovementImmediately(); }
}

/** The motorcycle is at hand, and nearer than any car; or he stands between them and looks at it. */
bool ABakuWalker::WantsBike(double ToLast, double ToOther) const
{
	const double ToBike = Car->ToBike(GetActorLocation());
	if (ToBike > Reach * 0.7) { return false; }
	const auto Looks = [this](const FVector& What) { return GetControlRotation().Vector().GetSafeNormal2D() | (What - GetActorLocation()).GetSafeNormal2D(); };
	return ToBike <= FMath::Min(ToLast, ToOther) || Looks(Car->GetBike()->Stands().GetLocation()) > FMath::Max(0.5, Looks(Car->GetBody()->Stands().GetLocation()));
}

bool ABakuWalker::GetIn()
{
	// Twice F at a gate: the second one would put him into the car beside it while the first takes him below.
	if (UBakuMetroRide::Busy(this) || UBakuMetroRide::Use(this)) { return true; }
	if (const UBakuMetro* Metro = UBakuMetro::Of(this); Metro && Metro->IsUnder()) { return false; }	// the cars in the street over him
	if (!Car.IsValid()) { return false; }
	if (Car->GetStory() && Car->GetStory()->Use(GetActorLocation())) { return true; }
	// His last car stands where he left it, or he has seen another one that is nearer.
	const FTransform Last = Car->GetBody()->Stands();
	const FVector In = Last.InverseTransformPositionNoScale(GetActorLocation());
	const double ToLast = In.Z < -150.0 || In.Z > 300.0 ? 1.0e9 : FVector2D(FMath::Max(FMath::Abs(In.X) - 220.0, 0.0), FMath::Max(FMath::Abs(In.Y) - 90.0, 0.0)).Size();
	UBakuTraffic::FFound Found;
	const bool bOther = Car->GetTraffic() && Car->GetTraffic()->Nearest(GetActorLocation(), Reach, Found, GetControlRotation().Vector());
	if (WantsBike(ToLast, bOther ? Found.Far : 1.0e9)) { Car->OntoTheBike(); return true; }
	if (ToLast > Reach && !bOther) { return false; }
	// Nobody is thrown out of his car while the own one is at hand.
	Car->Enter(bOther && Found.Far < ToLast && !(Found.bDriven && ToLast <= Reach) ? &Found : nullptr);
	return true;
}

void ABakuWalker::Tick(float Delta)
{
	Super::Tick(Delta);
	if (const APlayerController* Hand = bEpic ? nullptr : Cast<APlayerController>(GetController()))
	{
		const float Y = (Hand->IsInputKeyDown(EKeys::W) || Hand->IsInputKeyDown(EKeys::Up) ? 1.0f : 0.0f) - (Hand->IsInputKeyDown(EKeys::S) || Hand->IsInputKeyDown(EKeys::Down) ? 1.0f : 0.0f);
		const float X = (Hand->IsInputKeyDown(EKeys::D) || Hand->IsInputKeyDown(EKeys::Right) ? 1.0f : 0.0f) - (Hand->IsInputKeyDown(EKeys::A) || Hand->IsInputKeyDown(EKeys::Left) ? 1.0f : 0.0f);
		Ahead(Y); Aside(X);
	}
	if (!Told.IsNearlyZero()) { AddMovementInput(Told); }
	if (!bEpic) { GetCharacterMovement()->MaxWalkSpeed = FMath::FInterpTo(GetCharacterMovement()->MaxWalkSpeed, bRuns ? Runs : Goes, Delta, 9.0f); }
	else if (!Told.IsNearlyZero()) { Wish(TEXT("WantsToSprint"), bRuns); Wish(TEXT("WantsToWalk"), !bRuns); }
	if (!Car.IsValid()) { return; }
	if (const UBakuPeople::FFigure* Mine = !bEpic && Car->GetPeople() ? Car->GetPeople()->Player() : nullptr)
	{
		if (!Figure)
		{
			Figure = UBakuPeople::Draw(this, *Mine, 1);
			Figure->SetupAttachment(GetCapsuleComponent());
			Figure->SetRelativeLocation(FVector(0.0, 0.0, -91.0));
			Figure->RegisterComponent();
			GetMesh()->SetVisibility(false);
		}
		const float Speed = GetVelocity().Size2D();
		Gait.Go(Speed < 20.0f ? UBakuPeople::Stands : Speed < 185.0f ? UBakuPeople::WalksOn : Speed < 380.0f ? UBakuPeople::Hurries : UBakuPeople::Runs);
		Gait.Tick(*Mine, Speed, Delta);
		if (const float Made = Mine->Clips[Gait.Now].Speed; Made > 1.0f) { Paces = Speed / Made; }
		float Numbers[4];
		Gait.Write(*Mine, 0.5f, Numbers);
		Figure->SetCustomData(0, MakeArrayView(Numbers, 4), true);
	}
	if (!bEpic && GetCharacterMovement()->IsMovingOnGround())
	{
		const float Speed = GetVelocity().Size2D();
		Trod += Speed * Delta;
		if (Speed > 40.0f && Trod > (Speed > 250.0f ? 125.0f : 78.0f)) { Trod = 0.0f; BakuSounds::Play(this, Speed > 250.0f ? TEXT("steprun") : TEXT("step"), Speed > 250.0f ? 0.3f : 0.16f, FMath::FRandRange(0.92f, 1.08f)); }
	}
	// He does not swim, and he does not fall out of the world.
	const FVector Here = GetActorLocation();
	if (Here.Z < Car->SeaAt() + 40.0 && !Car->IsIndoors(Here)) { SetActorLocation(Dry, false, nullptr, ETeleportType::TeleportPhysics); GetCharacterMovement()->StopMovementImmediately(); }
	else if (GetCharacterMovement()->IsMovingOnGround() && FVector::Dist2D(Dry, Here) > 400.0) { Dry = Here; }
	Asked -= Delta;
	if (Asked <= 0.0f)
	{
		Asked = 0.15f;
		UBakuTraffic::FFound Found;
		const FVector In = Car->GetBody()->Stands().InverseTransformPositionNoScale(Here);
		const bool bLast = FMath::Abs(In.X) < 220.0 + Reach && FMath::Abs(In.Y) < 90.0 + Reach && FMath::Abs(In.Z) < 300.0;
		const bool bOther = Car->GetTraffic() && Car->GetTraffic()->Nearest(Here, Reach, Found, GetControlRotation().Vector());
		const FString Tells = Car->GetStory() ? Car->GetStory()->Offers(Here) : FString();
		Car->GetHelp()->Offer(!Tells.IsEmpty() ? Tells : WantsBike(FVector2D(FMath::Max(FMath::Abs(In.X) - 220.0, 0.0), FMath::Max(FMath::Abs(In.Y) - 90.0, 0.0)).Size(), bOther ? Found.Far : 1.0e9) ? TEXT("F  ride the motorcycle") : bOther && Found.bDriven && !bLast ? TEXT("F  take this car") : bLast || bOther ? TEXT("F  get in") : FString());
		UBakuMetroRide::Offer(this);
	}
}
