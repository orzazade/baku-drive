#include "BakuBikeBody.h"
#include "BakuDrive.h"
#include "Animation/Skeleton.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Misc/PackageName.h"
#include "PhysicsEngine/BodyInstance.h"
#include "PhysicsEngine/BodySetup.h"
#include "PhysicsEngine/PhysicsAsset.h"

namespace
{
	template <class T> T* Get(const FString& Name)
	{
		return FPackageName::DoesPackageExist(Name) ? LoadObject<T>(nullptr, *(Name + TEXT(".") + FPackageName::GetShortName(Name))) : nullptr;
	}
	/** parts.json: metres to the left, to the back, up. */
	FVector Of(double Left, double Back, double Up_) { return FVector(Left, -Back, Up_) * 100.0; }
	FVector WayOf(double Left, double Back, double Up_) { return FVector(Left, -Back, Up_).GetSafeNormal(); }
	/** Its angles are counted in a space that is the mirror of ours. */
	FQuat TurnOf(const FVector& Axis, double Angle) { return FQuat(Axis, -Angle); }
	double Deg(double A) { return FMath::DegreesToRadians(A); }

	const FVector Bars = Of(0, -.3754, .9), Fork = Of(0, -.725, .3265), Arm = Of(0, .177, .437), Rear = Of(0, .725, .3185), ShockTop = Of(0, .255, .65), ShockLow = Of(0, .285, .395);
	const FVector ForkWay = WayOf(0, .44307, .89649), Aside(1, 0, 0);
	constexpr double Teeth = 0.106;		// m, the chain wheel at the back, measured on the picture of the model
}

UStaticMeshComponent* UBakuBikeBody::Part(const TCHAR* Name, USceneComponent* On, const FVector& Hinge, const FVector& OnsHinge)
{
	UStaticMesh* Shape = Get<UStaticMesh>(FString(TEXT("/Game/Bike/")) + Name);
	if (!Shape) { UE_LOG(LogBakuDrive, Warning, TEXT("Bike: the part %s is missing"), Name); return nullptr; }
	UStaticMeshComponent* One = NewObject<UStaticMeshComponent>(GetOwner());
	One->SetStaticMesh(Shape);
	One->SetMobility(EComponentMobility::Movable);
	One->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	One->SetupAttachment(On);
	One->SetRelativeLocation(Hinge - OnsHinge);
	One->RegisterComponent();
	Parts.Add(Name, One);
	return One;
}

bool UBakuBikeBody::Make()
{
	if (FPackageName::DoesPackageExist(TEXT("/Game/Bike/Body")))
	{
		const FVector Zero = FVector::ZeroVector;
		if (UStaticMeshComponent* Body = Part(TEXT("Body"), this, Zero, Zero))
		{
			Part(TEXT("BodyGlass"), Body, Zero, Zero);
			Part(TEXT("ShockBody"), Body, ShockTop, Zero);
			Part(TEXT("ShockSpring"), Body, ShockTop, Zero);
			Part(TEXT("SideStand"), Body, Of(.118, .14025, .27893), Zero);
			Part(TEXT("BrakePedal"), Body, Of(-.176, .2333, .29288), Zero);
			Part(TEXT("GearPedal"), Body, Of(.172, .248, .296), Zero);
			if (UStaticMeshComponent* Bar = Part(TEXT("Bars"), Body, Bars, Zero))
			{
				Part(TEXT("Throttle"), Bar, Of(-.312, -.15804, 1.14333), Bars);
				Part(TEXT("FrontLever"), Bar, Of(-.208, -.25, 1.15), Bars);
				Part(TEXT("ClutchLever"), Bar, Of(.208, -.25, 1.15), Bars);
				if (UStaticMeshComponent* Low = Part(TEXT("ForkLower"), Bar, Fork, Bars)) { Part(TEXT("FrontWheel"), Low, Fork, Fork); }
			}
			if (UStaticMeshComponent* Swing = Part(TEXT("Swingarm"), Body, Arm, Zero))
			{
				Part(TEXT("RearWheel"), Swing, Rear, Arm);
				Part(TEXT("Chain"), Swing, Arm, Arm);
				Part(TEXT("ChainRun"), Swing, Arm, Arm);
				Part(TEXT("ShockRod"), Swing, ShockLow, Arm);
			}
			// Its screen is a picture that always says 78 in fifth gear. Two small dark plates lie over those numbers, with true ones on them.
			UStaticMesh* Plate = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
			UMaterialInterface* Black = Get<UMaterialInterface>(TEXT("/Game/Bike/Paint/M_Deep"));
			for (int32 k = 0; k < 2 && Plate && Black; k++)
			{
				const double U = k ? .172 : .51, V = k ? .555 : .545, Wide = k ? .9 : 4.6, High = k ? 1.35 : 3.0;
				const FVector Out = FVector(0, -.875, .483).GetSafeNormal(), Rise = FVector(0, .483, .875).GetSafeNormal(), Mid(8.45 - 16.9 * U, 46.51 - 4.84 * V, 122.1 - 8.74 * V);
				const FRotator Faces = FRotationMatrix::MakeFromXZ(Out, Rise).Rotator();
				UStaticMeshComponent* Dark = NewObject<UStaticMeshComponent>(GetOwner());
				Dark->SetStaticMesh(Plate); Dark->SetMaterial(0, Black);
				Dark->SetCollisionEnabled(ECollisionEnabled::NoCollision); Dark->SetCastShadow(false);
				Dark->SetupAttachment(Body);
				Dark->SetRelativeLocationAndRotation(Mid + Out * 0.04, Faces);
				Dark->SetRelativeScale3D(FVector(0.0008, Wide / 100.0, High / 100.0));
				Dark->RegisterComponent();
				UTextRenderComponent* Text = Digits[k] = NewObject<UTextRenderComponent>(GetOwner());
				Text->SetHorizontalAlignment(EHTA_Center); Text->SetVerticalAlignment(EVRTA_TextCenter);
				Text->SetWorldSize(k ? 1.5f : 3.3f);
				Text->SetTextRenderColor(k ? FColor(40, 235, 140) : FColor(225, 235, 255));
				Text->SetCastShadow(false);
				Text->SetupAttachment(Body);
				Text->SetRelativeLocationAndRotation(Mid + Out * 0.12, Faces);
				Text->RegisterComponent();
			}
			// As a real lamp: a weak wide light before the wheel, and a strong narrow one down the road.
			for (int32 k = 0; k < 2; k++)
			{
				USpotLightComponent* Beam = NewObject<USpotLightComponent>(GetOwner());
				Beam->SetMobility(EComponentMobility::Movable);
				Beam->SetIntensityUnits(ELightUnits::Candelas);
				Beam->SetAttenuationRadius(k ? 9000.0f : 2500.0f);
				Beam->SetInnerConeAngle(k ? 1.0f : 5.0f);
				Beam->SetOuterConeAngle(k ? 19.0f : 38.0f);
				Beam->SetSourceRadius(6.0f);
				Beam->SetLightColor(FColor(255, 246, 232));
				Beam->SetCastShadows(k == 1);
				Beam->SetupAttachment(Body);
				// Before the front, or its own nose stands in the light.
				Beam->SetRelativeLocationAndRotation(Of(0, -1.0, .98), FRotator(k ? -1.5 : -7.0, 90.0, 0.0));
				Beam->SetVisibility(false);
				Beam->RegisterComponent();
				Beams.Add(Beam);
			}
		}
	}
	if (USkeletalMesh* Figure = Get<USkeletalMesh>(TEXT("/Game/Walking/Player")))
	{
		Man = NewObject<UPoseableMeshComponent>(GetOwner());
		Man->SetSkinnedAssetAndUpdate(Figure);
		Man->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Man->SetupAttachment(this);
		Man->SetVisibility(false);
		Man->RegisterComponent();
		const FReferenceSkeleton& Bones = Figure->GetRefSkeleton();
		Up.Reset();
		for (int32 i = 0; i < Bones.GetNum(); i++) { Up.Add(Bones.GetParentIndex(i)); }
		if (Bone(TEXT("pelvis")) == INDEX_NONE || Bone(TEXT("hand_l")) == INDEX_NONE || Bone(TEXT("foot_l")) == INDEX_NONE)
		{
			UE_LOG(LogBakuDrive, Warning, TEXT("Bike: the figure has other bones than Epic's, nobody sits on it"));
			Man->DestroyComponent(); Man = nullptr;
		}
	}
	return HasModel();
}

void UBakuBikeBody::Show(const FLook& Look, float Delta)
{
	const auto Set = [this](const TCHAR* Name, const FQuat& Turned) { if (UStaticMeshComponent* One = Parts.FindRef(Name)) { One->SetRelativeRotation(Turned); } };
	Stand = FMath::FInterpConstantTo(Stand, Look.bStand ? 1.0 : 0.0, Delta, 2.5);
	Squeezed = FMath::FInterpTo(Squeezed, Look.Clutch, Delta, 18.0);
	if (HasModel())
	{
		const double Steers = FMath::Clamp(Look.Steer, Deg(-34), Deg(34)), Swings = FMath::Clamp(Look.ArmUp, Deg(-3.5), Deg(9.5));
		FrontRound = FMath::Fmod(FrontRound + Look.Rolls / .3265, UE_DOUBLE_TWO_PI);
		RearRound = FMath::Fmod(RearRound + (Look.Rolls + Look.Slips) / .3185, UE_DOUBLE_TWO_PI * 1000.0);
		Set(TEXT("Bars"), TurnOf(ForkWay, -Steers));
		if (UStaticMeshComponent* Low = Parts.FindRef(TEXT("ForkLower"))) { Low->SetRelativeLocation(Fork - Bars + ForkWay * (100.0 * FMath::Clamp(Look.ForkIn, -.059, .115))); }
		Set(TEXT("FrontWheel"), TurnOf(Aside, FrontRound));
		Set(TEXT("RearWheel"), TurnOf(Aside, RearRound));
		const FQuat Swung = TurnOf(Aside, Swings);
		Set(TEXT("Swingarm"), Swung);
		// The shock points from the frame to the arm, and its spring is as long as the room between them.
		const FVector Rest = ShockLow - ShockTop, Is = Arm + Swung.RotateVector(ShockLow - Arm) - ShockTop;
		const FQuat Leans = FQuat::FindBetweenVectors(Rest, Is);
		Set(TEXT("ShockBody"), Leans);
		Set(TEXT("ShockSpring"), Leans);
		if (UStaticMeshComponent* Coil = Parts.FindRef(TEXT("ShockSpring"))) { Coil->SetRelativeScale3D(FVector(1.0, 1.0, Is.Size() / Rest.Size())); }
		Set(TEXT("ShockRod"), Swung.Inverse() * Leans);
		Set(TEXT("Throttle"), TurnOf(WayOf(-.89878, .43142, -.07789), Deg(70) * Look.Gas));
		Set(TEXT("FrontLever"), TurnOf(FVector::UpVector, Deg(-5.5) * Look.Brake));
		Set(TEXT("ClutchLever"), TurnOf(FVector::UpVector, Deg(5.5) * Squeezed));
		Set(TEXT("GearPedal"), TurnOf(Aside, Deg(-5) * Squeezed));
		Set(TEXT("BrakePedal"), TurnOf(Aside, Deg(9) * Look.Brake));
		Set(TEXT("SideStand"), TurnOf(WayOf(-.86031, -.0277, -.50902), Deg(94.4) * Stand));
		// Standing or crawling one sees the links, faster the picture of them that runs.
		const bool bRuns = FMath::Abs(Look.Speed) > 0.6;
		if (UStaticMeshComponent* Links = Parts.FindRef(TEXT("Chain"))) { Links->SetVisibility(!bRuns); }
		if (UStaticMeshComponent* Band = Parts.FindRef(TEXT("ChainRun"))) { Band->SetVisibility(bRuns); Band->SetCustomPrimitiveDataFloat(2, float(FMath::Frac(RearRound * Teeth * 31.4961))); }
		for (int32 k = 0; k < 2; k++)
		{
			const int32 Says = k ? Look.Gear : FMath::RoundToInt32(FMath::Abs(Look.Speed) * 3.6);
			if (Digits[k] && Says != Shown[k]) { Shown[k] = Says; Digits[k]->SetText(FText::AsNumber(Says)); }
		}
		if (UStaticMeshComponent* Body = Parts.FindRef(TEXT("Body")))
		{
			Body->SetCustomPrimitiveDataFloat(0, Look.bRider ? 1.0f : 0.0f);
			Body->SetCustomPrimitiveDataFloat(1, Look.bRider && Look.Brake > 0.03 ? 1.0f : 0.0f);
		}
		for (int32 k = 0; k < Beams.Num(); k++) { Beams[k]->SetIntensity((k ? 11000.0f : 60.0f) * Look.Dark); Beams[k]->SetVisibility(Look.bRider && Look.Dark > 0.01f); }
	}
	if (Man)
	{
		const bool bSits = Look.bRider && !Doll;
		if (Man->IsVisible() != bSits) { Man->SetVisibility(bSits); }
		if (bSits) { Sit(Look, Delta); }
	}
}

int32 UBakuBikeBody::Bone(const TCHAR* Name) const { return Man ? Man->GetBoneIndex(Name) : INDEX_NONE; }

void UBakuBikeBody::Spread(int32 From)
{
	// A bone comes after the one it hangs on.
	for (int32 i = From; i < Own.Num(); i++) { All[i] = Up[i] == INDEX_NONE ? Own[i] : Own[i] * All[Up[i]]; }
}

void UBakuBikeBody::Turn(int32 At, const FQuat& By)
{
	if (At == INDEX_NONE) { return; }
	const FQuat Above = Up[At] == INDEX_NONE ? FQuat::Identity : All[Up[At]].GetRotation();
	Own[At].SetRotation((Above.Inverse() * By * All[At].GetRotation()).GetNormalized());
	Spread(At);
}

void UBakuBikeBody::Stretch(int32 Upper, int32 Lower, int32 End, const FVector& To, const FVector& Bulge)
{
	const FVector Root = All[Upper].GetLocation(), Mid = All[Lower].GetLocation(), Tip = All[End].GetLocation();
	const double A = FVector::Dist(Root, Mid), B = FVector::Dist(Mid, Tip), Far = FMath::Clamp(FVector::Dist(Root, To), FMath::Abs(A - B) + 1.0, (A + B) * 0.998);
	const FVector Way = (To - Root).GetSafeNormal(), Out = (Bulge - Way * (Bulge | Way)).GetSafeNormal();
	const double Along = (A * A - B * B + Far * Far) / (2.0 * Far), High = FMath::Sqrt(FMath::Max(A * A - Along * Along, 0.0));
	Turn(Upper, FQuat::FindBetweenVectors(Mid - Root, Way * Along + Out * High));
	Turn(Lower, FQuat::FindBetweenVectors(All[End].GetLocation() - All[Lower].GetLocation(), Root + Way * Far - All[Lower].GetLocation()));
	Off = FMath::Max(Off, FVector::Dist(All[End].GetLocation(), To));
}

/** He sits: from standing straight, bone by bone. x is his left, y ahead, z up. */
void UBakuBikeBody::Sit(const FLook& Look, float Delta)
{
	const TArray<FTransform>& Straight = Man->GetSkinnedAsset()->GetRefSkeleton().GetRefBonePose();
	Own = Straight; All.SetNum(Own.Num()); Off = 0.0;
	Spread(0);
	const FQuat FlatLeft = All[Bone(TEXT("foot_l"))].GetRotation(), FlatRight = All[Bone(TEXT("foot_r"))].GetRotation();
	Foot = FMath::FInterpTo(Foot, Look.Speed < 1.2 ? 1.0 : 0.0, Delta, Look.Speed < 1.2 ? 7.0 : 5.0);
	const auto Bows = [](double A) { return FQuat(FVector(1, 0, 0), -Deg(A)); };		// forwards
	const auto Tips = [](double A) { return FQuat(FVector(0, 1, 0), A); };				// his head to the left
	const auto Looks = [](double A) { return FQuat(FVector(0, 0, 1), A); };				// to his right

	// On the seat. His weight goes a little to the inside, and he slides back when he pulls.
	const int32 Hip = Bone(TEXT("pelvis"));
	const FVector Seat = Of(0, .35, .812) + FVector(-60.0 * FMath::Clamp(Look.Side, -.15, .15) + 5.0 * Foot, -60.0 * FMath::Clamp(Look.Back, -.12, .2), 11.0);
	const FTransform Above = All[Up[Hip]];
	Own[Hip].SetLocation(Above.InverseTransformPosition(Seat));
	Spread(Hip);
	Turn(Hip, Bows(6.0));
	const double Low = 17.0 + 24.0 * FMath::Clamp(Look.Tuck, -0.4, 1.0);
	for (const TCHAR* Name : { TEXT("spine_01"), TEXT("spine_02"), TEXT("spine_03"), TEXT("spine_04"), TEXT("spine_05") }) { Turn(Bone(Name), Tips(-0.03 * Look.Lean) * Bows(Low / 5.0)); }
	// He looks where the road goes, and keeps his head upright.
	const double Ahead = FMath::Clamp(0.55 * Look.Lean + 0.5 * Look.Steer * Foot, -0.6, 0.6);
	for (const TCHAR* Name : { TEXT("neck_01"), TEXT("neck_02"), TEXT("head") }) { Turn(Bone(Name), Tips(0.18 * Look.Lean) * Looks(Ahead / 3.0) * Bows(-(Low + 2.0) / 3.0)); }

	const FQuat Steered = TurnOf(ForkWay, -FMath::Clamp(Look.Steer, Deg(-34), Deg(34)));
	for (const double Left : { 1.0, -1.0 })
	{
		const auto His = [&](const TCHAR* Name) { return Bone(*(FString(Name) + (Left > 0.0 ? TEXT("_l") : TEXT("_r")))); };
		// The hand on the grip: the fingers over it and forwards, the thumb to the inside.
		const FVector Grip = Bars + Steered.RotateVector(Of(.318 * Left, -.15516, 1.14281) - Bars);
		const FVector In = Steered.RotateVector(FVector(-.899 * Left, .431, .078)).GetSafeNormal(), Down = Steered.RotateVector(FVector(0, 1, -.42));
		const FVector Long = (Down - In * (Down | In)).GetSafeNormal(), Palm = (Long ^ In) * -Left;
		const int32 Hand = His(TEXT("hand")), Wrist = His(TEXT("lowerarm"));
		Turn(His(TEXT("clavicle")), Looks(Deg(6.0) * Left));
		Stretch(His(TEXT("upperarm")), Wrist, Hand, Grip - Long * 8.0 - Palm * 3.6, FVector(1.0 * Left, -.35, -.55));
		const auto Spot = [&](const TCHAR* Name) { return All[His(Name)].GetLocation(); };
		if (His(TEXT("middle_01")) != INDEX_NONE && His(TEXT("index_01")) != INDEX_NONE && His(TEXT("pinky_01")) != INDEX_NONE)
		{
			const FQuat Is = FRotationMatrix::MakeFromXY(Spot(TEXT("middle_01")) - All[Hand].GetLocation(), Spot(TEXT("index_01")) - Spot(TEXT("pinky_01"))).ToQuat(), Shall = FRotationMatrix::MakeFromXY(Long, In).ToQuat();
			Turn(Hand, Shall * Is.Inverse());
			const FQuat Curls[3] = { FQuat((Long ^ Palm).GetSafeNormal(), Deg(38)), FQuat((Long ^ Palm).GetSafeNormal(), Deg(62)), FQuat((Long ^ Palm).GetSafeNormal(), Deg(42)) };
			for (const TCHAR* Finger : { TEXT("index"), TEXT("middle"), TEXT("ring"), TEXT("pinky") })
			{
				for (int32 k = 0; k < 3; k++) { Turn(His(*FString::Printf(TEXT("%s_%02d"), Finger, k + 1)), Curls[k]); }
			}
		}
		// The foot on the peg, the knee at the tank. When it stands the left one is on the road.
		const int32 Sole = His(TEXT("foot"));
		const double Stands = Left > 0.0 ? Foot : 0.0;
		const FVector Peg = Of(.225 * Left, .29, .435), Road = FVector(37.0, -16.0, 9.0), Knee = Of(.205 * Left, -.1, .8);
		Stretch(His(TEXT("thigh")), His(TEXT("calf")), Sole, FMath::Lerp(Peg, Road, Stands) + FVector(0, 0, 12.0 * FMath::Sin(UE_DOUBLE_PI * Stands)), Knee - FMath::Lerp(Peg, Road, Stands) + FVector(0, 30, 0));
		Turn(Sole, Looks(Deg(-9.0) * Left) * Bows(FMath::Lerp(7.0, 12.0, Stands)) * (Left > 0.0 ? FlatLeft : FlatRight) * All[Sole].GetRotation().Inverse());
	}
	// Out of his own eyes one does not see his head from the inside.
	if (Look.bEyes) { Own[Bone(TEXT("neck_01"))].SetScale3D(FVector(0.001)); }
	Man->BoneSpaceTransforms = Own;
	Man->RefreshBoneTransforms();
}

bool UBakuBikeBody::Throw(const FVector& Speed)
{
	// Made for this figure by tools/bike-model.zsh.
	UPhysicsAsset* Limbs = Get<UPhysicsAsset>(TEXT("/Game/Bike/PA_Rider"));
	if (!Man || !Limbs || Doll) { return Doll != nullptr; }
	Doll = NewObject<USkeletalMeshComponent>(GetOwner());
	Doll->SetSkeletalMesh(CastChecked<USkeletalMesh>(Man->GetSkinnedAsset()));
	Doll->SetPhysicsAsset(Limbs);
	Doll->SetupAttachment(GetOwner()->GetRootComponent());
	Doll->SetUsingAbsoluteLocation(true); Doll->SetUsingAbsoluteRotation(true); Doll->SetUsingAbsoluteScale(true);
	Doll->SetCollisionProfileName(TEXT("Ragdoll"));
	Doll->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	Doll->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
	Doll->RegisterComponent();
	Doll->SetWorldTransform(Man->GetComponentTransform(), false, nullptr, ETeleportType::ResetPhysics);
	Doll->SetSimulatePhysics(true);
	// From the seat, as he sat.
	for (FBodyInstance* One : Doll->Bodies)
	{
		const UBodySetup* Setup = One ? One->GetBodySetup() : nullptr;
		const int32 At = Setup ? Man->GetBoneIndex(Setup->BoneName) : INDEX_NONE;
		if (!All.IsValidIndex(At)) { continue; }
		One->SetBodyTransform(FTransform(All[At].GetRotation(), All[At].GetLocation()) * Man->GetComponentTransform(), ETeleportType::TeleportPhysics);
		One->SetUseCCD(true);
	}
	Doll->SetAllPhysicsLinearVelocity(Speed);
	Man->SetVisibility(false);
	return true;
}

bool UBakuBikeBody::Lies(FVector& Where) const
{
	if (!Doll) { return false; }
	Where = Doll->GetBoneLocation(TEXT("pelvis"));
	return !Where.ContainsNaN();
}

void UBakuBikeBody::Gather() { if (Doll) { Doll->DestroyComponent(); Doll = nullptr; } }
