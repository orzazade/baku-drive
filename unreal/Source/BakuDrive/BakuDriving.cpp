#include "BakuDriving.h"
#include "BakuArcade.h"
#include "BakuDrivePawn.h"
#include "BakuEpicDrive.h"
#include "ChaosVehicleWheel.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

namespace
{
	constexpr float WheelBase = 2.6f;	// metres
	constexpr float FullTurn = 38.0f;	// degrees, how far the front wheels turn at all
	constexpr float GripFront = 3.4f, GripRear = 4.0f;
	// How fast a held key turns the car, radians a second: far more than a real car, a corner of a street has to work at 80 km/h. A player found the car almost impossible to
	// steer with a third of it and still hard to turn with two thirds; people drive 60 to 90 km/h in the streets.
	float Turns(float Speed)
	{
		static const FVector2f At[] = { { 0.0f, 2.1f }, { 8.0f, 2.3f }, { 14.0f, 2.05f }, { 22.0f, 1.7f }, { 33.0f, 1.25f }, { 50.0f, 0.85f } };
		float Rate = At[5].Y;
		for (int32 i = 1; i < 6; i++) { if (Speed < At[i].X) { Rate = FMath::Lerp(At[i - 1].Y, At[i].Y, (Speed - At[i - 1].X) / (At[i].X - At[i - 1].X)); break; } }
		return FMath::Min(Rate, Speed * FMath::Tan(FMath::DegreesToRadians(FullTurn - 2.0f)) / WheelBase);
	}
	constexpr float Aside = 40.0f;		// degrees the car stands across its way in a full drift
	constexpr float DriftTurn = 0.95f;	// how fast the way itself bends in a drift, against the turn with hold. It was a third: the car stood across and still went straight on
	constexpr float Hold = 34.0f;		// m/s2, the most the car is pulled to the side to go where it points
}

UBakuWheelFront::UBakuWheelFront()
{
	AxleType = EAxleType::Front;
	WheelRadius = 39.0f; WheelWidth = 35.0f;
	FrictionForceMultiplier = GripFront;
	MaxSteerAngle = FullTurn;
	bAffectedBySteering = true; bAffectedByEngine = true; bAffectedByHandbrake = false;
	bABSEnabled = true; bTractionControlEnabled = true;
	MaxBrakeTorque = 2400.0f;
	SuspensionDampingRatio = 0.7f;
}

UBakuWheelRear::UBakuWheelRear()
{
	AxleType = EAxleType::Rear;
	WheelRadius = 40.0f; WheelWidth = 40.0f;
	// A little more hold behind than in front: when it is too much, the nose goes wide, not the tail.
	FrictionForceMultiplier = GripRear;
	MaxSteerAngle = 0.0f;
	bAffectedBySteering = false; bAffectedByEngine = true; bAffectedByHandbrake = true;
	bABSEnabled = true; bTractionControlEnabled = true;
	MaxBrakeTorque = 1500.0f; MaxHandBrakeTorque = 5000.0f;
	SuspensionDampingRatio = 0.7f;
}

float UBakuDriving::MostTurn(float Speed) { return Turns(Speed); }

UBakuDriving::UBakuDriving()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PrePhysics;
}

bool UBakuDriving::Wanted()
{
	static const bool bWanted = !FParse::Param(FCommandLine::Get(), TEXT("BakuPlain"));
	return bWanted;
}

void UBakuDriving::Prepare(UChaosWheeledVehicleMovementComponent* Drive)
{
	for (int32 i = 0; i < Drive->WheelSetups.Num(); i++) { Drive->WheelSetups[i].WheelClass = i < 2 ? UBakuWheelFront::StaticClass() : UBakuWheelRear::StaticClass(); }
	// All shaping of the keys happens in one place, here. Unreal's own curves are flat and fast.
	FRichCurve* Curve = Drive->SteeringSetup.SteeringCurve.GetRichCurve();
	Drive->SteeringSetup.SteeringCurve.ExternalCurve = nullptr;
	Curve->Reset(); Curve->AddKey(0.0f, 1.0f); Curve->AddKey(400.0f, 1.0f);
	Drive->SteeringInputRate.InputCurveFunction = EInputFunctionType::LinearFunction;
	Drive->SteeringInputRate.RiseRate = Drive->SteeringInputRate.FallRate = 50.0f;
	Drive->ThrottleInputRate.RiseRate = Drive->ThrottleInputRate.FallRate = 50.0f;
	Drive->DifferentialSetup.DifferentialType = EVehicleDifferential::AllWheelDrive;
	Drive->DifferentialSetup.FrontRearSplit = 0.5f;
	Drive->EngineSetup.MaxTorque = 700.0f;
	Drive->TransmissionSetup.GearChangeTime = 0.12f;
}

void UBakuDriving::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	const ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	UChaosWheeledVehicleMovementComponent* Drive = Car->GetChaosVehicleMovement();
	USkeletalMeshComponent* Body = Car->GetMesh();
	const FVector Local = Body->GetComponentTransform().InverseTransformVectorNoScale(Body->GetPhysicsLinearVelocity()) / 100.0;
	const float Ahead = Local.X, Speed = FMath::Abs(Ahead);
	Slide = Ahead > 3.0f ? FMath::RadiansToDegrees(FMath::Atan2(Local.Y, Local.X)) : 0.0f;
	if (!Wanted() || BakuEpicDrive::Now())
	{
		// Nothing between the keys and the car: Unreal does what the settings say.
		GasNow = GasKey; BrakeNow = BrakeKey;
		Drifting = FMath::FInterpConstantTo(Drifting, bHand && Ahead > 5.0f && FMath::Abs(SteerKey) > 0.1f ? 1.0f : 0.0f, Delta, bHand ? 6.0f : 3.0f);
		WheelsNow = Drive->Wheels.Num() ? Drive->Wheels[0]->GetSteerAngle() : 0.0f;
		Drive->SetSteeringInput(SteerKey);
		Drive->SetThrottleInput(GasKey);
		Drive->SetBrakeInput(BrakeKey);
		// Space with a steering key lets the tail out: the rear tyres hold less. Straight on, and in a slow car, it is the handbrake.
		if (BakuArcade::On())
		{
			// His tyres and steering (`BakuArcade`): the keys go there as they are. Unreal gets them as well, for the gears, the sound and the spinning wheels.
			BakuArcade::Keys(SteerKey, GasKey - BrakeKey, bHand || !Car->IsDriven());	// who gets out leaves it with the handbrake on
			Drifting = BakuArcade::Loose(); WheelsNow = BakuArcade::Turned();
			for (int32 i = 2; i < Drive->Wheels.Num(); i++) { Drive->SetWheelFrictionMultiplier(i, Drive->Wheels[i]->FrictionForceMultiplier); }
			Drive->SetHandbrakeInput(bHand && GasKey < 0.1f && BrakeKey < 0.1f);
			return;
		}
		if (BakuEpicDrive::Now())
		{
			for (int32 i = 2; i < Drive->Wheels.Num(); i++) { Drive->SetWheelFrictionMultiplier(i, Drive->Wheels[i]->FrictionForceMultiplier * FMath::Lerp(1.0f, BakuEpicDrive::Loose(), Drifting)); }
			Drive->SetHandbrakeInput(bHand && (Ahead < 5.0f || FMath::Abs(SteerKey) < 0.1f));
			return;
		}
		Drive->SetHandbrakeInput(bHand);
		return;
	}
	int32 Down = 0;
	for (int32 i = 0; i < Drive->GetNumWheels(); i++) { Down += Drive->GetWheelState(i).bInContact ? 1 : 0; }

	// The key: it answers at once with a bit more than half of the turn, and held for a quarter of a second it gives all. So a tap is a small turn and a held key a sharp one.
	Held = SteerKey != 0.0f && SteerKey * Key >= 0.0f ? Held + Delta : 0.0f;
	// A stick on a gamepad says itself how much.
	const float Ask = SteerKey * (bHand || FMath::Abs(SteerKey) < 0.99f ? 1.0f : FMath::GetMappedRangeValueClamped(FVector2f(0.08f, 0.28f), FVector2f(0.55f, 1.0f), Held));
	const float Rate = SteerKey == 0.0f ? 16.0f : SteerKey * Key < 0.0f ? 20.0f : FMath::GetMappedRangeValueClamped(FVector2f(14.0f, 33.0f), FVector2f(13.0f, 11.0f), Speed);
	Key = FMath::FInterpTo(Key, Ask, Delta, Rate);
	if (SteerKey == 0.0f && FMath::Abs(Key) < 0.01f) { Key = 0.0f; }

	// Space with a steering key throws the tail out. It stays out while the key and the gas are held a moment longer, and comes back softly.
	const float Planar = Local.Size2D(), Across = FMath::DegreesToRadians(Slide);
	const bool bThrow = bHand && Ahead > 5.0f && (FMath::Abs(SteerKey) > 0.1f || FMath::Abs(Slide) > 9.0f);
	const bool bHold = GasKey > 0.1f && FMath::Abs(SteerKey) > 0.1f && SteerKey * Slide < 0.0f && FMath::Abs(Slide) > 12.0f;
	Drifting = Ahead < 3.0f || Down < 3 ? 0.0f : FMath::FInterpConstantTo(Drifting, bThrow ? 1.0f : 0.0f, Delta, bThrow ? 14.0f : bHold ? 1.1f : 3.5f);
	Drive->SetWheelFrictionMultiplier(0, FMath::Lerp(GripFront, 2.2f, Drifting)); Drive->SetWheelFrictionMultiplier(1, FMath::Lerp(GripFront, 2.2f, Drifting));
	Drive->SetWheelFrictionMultiplier(2, FMath::Lerp(GripRear, 0.9f, Drifting)); Drive->SetWheelFrictionMultiplier(3, FMath::Lerp(GripRear, 0.9f, Drifting));

	// The front wheels: as far as this turn needs. In a slide they look where the car goes, as a driver would hold them.
	const float Turn = Key * Turns(Speed) * Temper.Turn;
	// How fast the way itself comes round in a drift: half by the key, so it bends from the first moment, half by how far the car stands across.
	const float Bend = Turns(Planar) * Temper.Turn * DriftTurn * (0.5f * Key - 0.5f * FMath::Clamp(FMath::Sin(Across) / FMath::Sin(FMath::DegreesToRadians(Aside)), -1.2f, 1.2f));
	Angle = FMath::RadiansToDegrees(FMath::Atan(WheelBase * Turn / FMath::Max(Speed, 1.0f))) + Key * 2.0f;
	if (Speed < 1.0f) { Angle = Key * FullTurn; }
	const float Loose = FMath::Sign(Slide) * FMath::Max(0.0f, FMath::Abs(Slide) - 4.0f);
	const float Wheels = FMath::Lerp(Angle + (Down >= 3 ? Loose * 0.6f : 0.0f), Slide + Key * 8.0f, Drifting);
	WheelsNow = Wheels;
	Drive->SetSteeringInput(FMath::Clamp(Wheels / FullTurn, -1.0f, 1.0f));

	if (Down >= 3 && Speed > 1.5f)
	{
		// With hold it turns as fast as the key says. In a drift the nose goes to its angle across the way, and the way itself comes round.
		const float Swing = Bend + 8.0f * (Across + FMath::DegreesToRadians(Aside) * Key);
		const float Goal = FMath::Lerp(Turn * FMath::Sign(Ahead), FMath::Clamp(Swing, -4.4f, 4.4f), Drifting);
		const float Off = Goal - Body->GetPhysicsAngularVelocityInRadians().Z;
		Body->AddTorqueInRadians(FVector(0.0, 0.0, FMath::Clamp(Off * 12.0f, -24.0f, 24.0f) * FMath::Min(1.0f, Speed / 4.0f)), NAME_None, true);
		// With hold it goes where its nose points: the faster, the more the tyres alone would let it run wide.
		// Most of the bend is given straight away, before the tyres slip: the car goes round as it turns, not a moment later.
		const float Pull = FMath::GetMappedRangeValueClamped(FVector2f(6.0f, 22.0f), FVector2f(2.0f, 9.0f), Speed);
		const float Given = 0.6f * Turn * Speed;	// backwards the middle of the bend lies on the same side
		Body->AddForce(Body->GetRightVector() * FMath::Clamp(Given - Local.Y * Pull, -Hold, Hold) * 100.0 * (1.0f - Drifting), NAME_None, true);
		// Held in a hard bend it slows down by itself, down to a speed the corner of a street takes. A tap or a long soft bend costs nothing.
		const float Scrub = FMath::GetMappedRangeValueClamped(FVector2f(13.0f, 33.0f), FVector2f(0.0f, 8.0f), Speed) * FMath::GetMappedRangeValueClamped(FVector2f(0.25f, 0.7f), FVector2f(0.0f, 1.0f), Held) * FMath::Abs(Key);
		if (Ahead > 0.0f) { Body->AddForce(Body->GetForwardVector() * -Scrub * 100.0 * (1.0f - Drifting), NAME_None, true); }
		if (Drifting > 0.0f && Planar > 2.0f)
		{
			const FVector Way = Body->GetPhysicsLinearVelocity().GetSafeNormal2D(), Right(-Way.Y, Way.X, 0.0);
			Body->AddForce(Right * FMath::Clamp(Bend * Planar, -Hold, Hold) * 100.0 * Drifting, NAME_None, true);
		}
	}

	// A blow on a corner may lift one side. It comes down on its wheels, unless it is far over.
	const FVector Up = Body->GetUpVector();
	if (Down < 4 && Up.Z > 0.35 && Up.Z < 0.94)
	{
		const FVector Turning = Body->GetPhysicsAngularVelocityInRadians();
		Body->AddTorqueInRadians(FVector::CrossProduct(Up, FVector::UpVector) * 9.0 - FVector(Turning.X, Turning.Y, 0.0) * 2.5, NAME_None, true);
	}

	// Gas and brake.
	GasNow = FMath::FInterpConstantTo(GasNow, GasKey, Delta, GasKey > GasNow ? 9.0f : 12.0f);
	const float Ease = bHand || Drifting > 0.0f ? 1.0f : FMath::GetMappedRangeValueClamped(FVector2f(6.0f, 18.0f), FVector2f(1.0f, 0.25f), FMath::Abs(Slide));
	// In a drift the engine holds the speed, it does not add to it.
	Drive->SetThrottleInput(GasNow * Ease * FMath::Lerp(1.0f, 0.45f, Drifting) * Temper.Gas * FMath::Clamp((Temper.Top - Ahead) / 4.0f, 0.0f, 1.0f));
	// Backwards it goes 35 km/h at most.
	// A tap only slows it a little; held, the brake is full after a quarter of a second. Standing or rolling back it is the key for backwards.
	BrakeNow = FMath::FInterpConstantTo(BrakeNow, BrakeKey, Delta, BrakeKey > BrakeNow ? 2.5f : 10.0f);
	if (BrakeKey > 0.05f) { BrakeNow = FMath::Max(BrakeNow, 0.3f); }
	Drive->SetBrakeInput(Ahead < -9.7f ? 0.0f : Ahead > 1.0f ? BrakeNow : BrakeKey);
	const bool bFree = GasKey < 0.05f && BrakeKey < 0.05f;
	// Straight on, Space only locks the wheels behind. In a drift they roll, or it would stand after a second.
	Drive->SetHandbrakeInput((bHand && Drifting < 0.5f) || (bFree && Speed < 0.7f));
	if (bFree && Down >= 3 && Speed > 0.7f) { Body->AddForce(Body->GetForwardVector() * -FMath::Sign(Ahead) * 120.0, NAME_None, true); }
}
