// After ArcadeCarPhysics, Copyright (c) 2018 Sergey Makeev, MIT licence: the whole notice is in BakuArcade.h.
#include "BakuArcade.h"
#include "Curves/RichCurve.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "PhysicsProxy/SingleParticlePhysicsProxy.h"
#include <atomic>

namespace
{
	// Written by the game, read by the car's sum, which runs with the physics.
	std::atomic<bool> bUsed{ false }, bSpace{ false };
	std::atomic<float> SteerKey{ 0.0f }, GasKey{ 0.0f }, Pulls{ 1.0f }, Tops{ 1.0f }, Shaken{ 0.0f }, LooseNow{ 0.0f }, TurnedNow{ 0.0f };

	/** `-BakuTune="Hold=0.5 Brake=7"` tries other numbers. */
	float Of(const TCHAR* Name, float Value)
	{
		static const FString Tune = [] { FString Says; FParse::Value(FCommandLine::Get(), TEXT("BakuTune="), Says); return Says; }();
		FParse::Value(*Tune, *(FString(Name) + TEXT("=")), Value);
		return Value;
	}

	/** His numbers, out of his demo's fast car. Where ours differ his stand in brackets: ours came out of the steering test and of robots with human hands in Baku's streets. */
	struct FNumbers
	{
		float Hold = Of(TEXT("Hold"), 0.6f);				// how much of its slide a tyre takes away in one of his steps
		float FrontBrake = Of(TEXT("Brake"), 6.0f), RearBrake = Of(TEXT("BrakeRear"), 2.0f);	// m/s2 for each wheel (14 and 2: from 100 km/h to nothing in 13 m). 6 and 2: 25 m, one has to think before a bend
		float Roll = Of(TEXT("Roll"), 0.012f);				// what is left of the hold along the road without gas (0.03, it braked by itself)
		float AfterBrake = Of(TEXT("AfterBrake"), 0.5f);	// times the hold in the second after the brake goes down
		float FrontSpace = Of(TEXT("SpaceFront"), 0.35f), RearSpace = Of(TEXT("SpaceRear"), 0.09f), SpaceTime = Of(TEXT("SpaceTime"), 1.1f);	// (0.3 and 0.2: the tail hardly came out)
		// Ours: a tap on Space is a small slide, only a key held so many seconds is the whole one. And with gas a slide keeps this much of the speed that its tyres would eat: without it 60 km/h became 29 from one tap.
		float SpaceFill = Of(TEXT("SpaceFill"), 0.12f), Keep = Of(TEXT("Keep"), 0.7f);
		float AfterFlight = Of(TEXT("AfterFlight"), 0.02f);
		float Press = Of(TEXT("Press"), 10.0f);				// m/s2 onto the road at 200 km/h
		float Upright = 6.0f, Calm = 0.7f;					// in the air
		float Back = Of(TEXT("Back"), 300.0f);				// degrees a second the wheels go straight again (55, and the robots swung from side to side; 160, and a lane change at 60 went 1.4 m too far, now 0.4)
		float Key = Of(TEXT("Key"), 6.0f);					// from no key to all of it, so many times a second (3)
		float Quick = Of(TEXT("Quick"), 2.4f), Most = Of(TEXT("Most"), 1.15f);	// times his speed of the wheels, times his furthest turn (1 and 1: 60 degrees in the first second at 50 km/h, now 93)
		// Ours: how much of the way up to the middle of the weight a tyre pushes. His body has its weight at the road, ours would lie down.
		float Lift = Of(TEXT("Lift"), 0.75f);
		// Ours: with his numbers a held key pulls nearly 6 g at 120 km/h, and Space throws the car right round. So the turn ends here (g), and from so many degrees on the tail holds again.
		float Side = Of(TEXT("Side"), 4.2f), Catch = Of(TEXT("Catch"), 40.0f);
	};
	const FNumbers& His() { static const FNumbers All; return All; }

	constexpr float Step = 0.02f;		// s, his steps
	constexpr float Wide = 1.55f, Long = 2.8f;

	/** One of Unity's curves: keys with the slopes he drew. */
	struct FCurve { FRichCurve Its; FCurve(std::initializer_list<FVector3f> Keys)
	{
		for (const FVector3f& One : Keys) { const FKeyHandle Key = Its.AddKey(One.X, One.Y); Its.SetKeyInterpMode(Key, RCIM_Cubic); Its.SetKeyTangentMode(Key, RCTM_User); FRichCurveKey& It = Its.GetKey(Key); It.ArriveTangent = It.LeaveTangent = One.Z; }
	} };
	const FRichCurve& Forward() { static const FCurve One{ { 0.0f, 0.0f, 37.153f }, { 10.8016f, 178.663f, 0.1519f } }; return One.Its; }			// s, km/h
	const FRichCurve& Backward() { static const FCurve One{ { 0.0f, 0.0f, 8.859f }, { 8.8404f, 147.317f, 4.0f } }; return One.Its; }
	const FRichCurve& Furthest() { static const FCurve One{ { 0.0f, 40.086f, -0.3749f }, { 197.413f, 4.065f, -0.0181f } }; return One.Its; }		// km/h, degrees
	const FRichCurve& Quickness() { static const FCurve One{ { 0.0f, 6.0f, -0.4194f }, { 6.8692f, 2.9183f, -0.1113f }, { 35.6265f, 1.3433f, -0.02825f }, { 99.7683f, 0.3806f, -0.00606f } }; return One.Its; }	// km/h, degrees a step

	/** How fast a curve of speed grows (m/s2) where it is at this speed (m/s). */
	float Grows(const FRichCurve& Curve, float Speed)
	{
		const float Top = Tops.load(), Asks = FMath::Max(0.0f, Speed) * 3.6f / Top, Last = Curve.GetLastKey().Time;
		if (Asks >= Curve.GetLastKey().Value) { return 0.0f; }
		float From = 0.0f, To = Last;
		for (int32 i = 0; i < 14; i++) { const float Middle = (From + To) * 0.5f; (Curve.Eval(Middle) < Asks ? From : To) = Middle; }
		return FMath::Max(0.0f, Curve.Eval(From + 0.01f) - Curve.Eval(From)) / 0.01f / 3.6f * Pulls.load();
	}

	/** Unreal's sum of a car, with his tyres and steering instead of its own while that is on. */
	class FSum : public UChaosWheeledVehicleSimulation
	{
	protected:
		float Angle = 0.0f, Pushed = 0.0f, SpaceLeft = 0.0f, BrakeLeft = 0.0f, FlightLeft = 0.0f, Share = 0.0f;
		bool bGas = false, bReverse = false, bBrake = false, bHandbrake = false;

		float Slips() const { const float X = SpaceLeft / FMath::Max(0.1f, His().SpaceTime); return X * X * X * (X * (X * 6.0f - 15.0f) + 10.0f); }

		virtual void ProcessSteering(const FControlInputs& ControlInputs) override
		{
			if (!bUsed) { Angle = Pushed = SpaceLeft = BrakeLeft = FlightLeft = 0.0f; bBrake = false; Shaken = LooseNow = 0.0f; UChaosWheeledVehicleSimulation::ProcessSteering(ControlInputs); return; }
			for (int32 i = 0; i < PVehicle->Wheels.Num(); i++)
			{
				// The inner wheel goes the smaller round.
				const float Round = FMath::Abs(Angle) > 0.1f ? Long / FMath::Tan(FMath::DegreesToRadians(Angle)) + (i % 2 ? -0.5f : 0.5f) * Wide : 0.0f;
				PVehicle->Wheels[i].SetSteeringAngle(PVehicle->Wheels[i].SteeringEnabled && Round != 0.0f ? FMath::RadiansToDegrees(FMath::Atan(Long / Round)) : 0.0f);
			}
		}

		void Press(float Time)
		{
			const FNumbers& N = His();
			const float Speed = VehicleState.ForwardSpeed / 100.0f, Gas = GasKey, Steer = FMath::Abs(SteerKey.load()) < 0.1f ? 0.0f : SteerKey.load();	// a stick never rests quite in its middle
			const bool bHand = bSpace, bBraked = bBrake;
			bGas = Gas > 0.1f && Speed >= -0.5f; bReverse = Gas < -0.1f && Speed <= 0.5f;
			bBrake = (Gas > 0.1f && Speed < -0.5f) || (Gas < -0.1f && Speed > 0.5f); Share = FMath::Min(1.0f, FMath::Abs(Gas));
			if (bBrake && !bBraked) { BrakeLeft = 1.0f; }
			if (bHand) { const float All = FMath::Max(0.1f, N.SpaceTime); SpaceLeft = FMath::Min(All, SpaceLeft + Time * (1.0f + All / FMath::Max(0.02f, N.SpaceFill))); }	// a step takes its own time away again below
			bHandbrake = bHand && !bGas && !bReverse;
			// A key grows to its full push, as Unity's keys do, and a key let go is let go at once.
			Pushed = Steer == 0.0f || Steer * Pushed < 0.0f ? 0.0f : Pushed;
			Pushed = FMath::FInterpConstantTo(Pushed, Steer == 0.0f ? 0.0f : FMath::Sign(Steer), Time, N.Key);
			const float Fast = FMath::Abs(Speed) * 3.6f;
			// The furthest turn at this speed, less for a stick that is only partly pushed. Into the turn with his speed, back and over to the other side quicker.
			const float Most = FMath::Min(Furthest().Eval(Fast) * N.Most, FMath::RadiansToDegrees(FMath::Atan(Long * N.Side * 9.81f / FMath::Max(1.0f, Speed * Speed)))) * Steer;
			const float Into = FMath::Abs(Pushed) * Quickness().Eval(Fast * FMath::Clamp(0.4f + (1.0f - Slips()) * 0.6f, 0.0f, 1.0f)) * N.Quick / Step;
			const bool bBack = Angle * Most < 0.0f || FMath::Abs(Angle) > FMath::Abs(Most);
			Angle = FMath::FInterpConstantTo(Angle, Most, Time, bBack ? FMath::Max(N.Back * (Steer == 0.0f ? FMath::Clamp(Fast / 2.0f, 0.0f, 1.0f) : 1.0f), Into) : Into);
		}

		virtual void ApplyWheelFrictionForces(float Time) override
		{
			if (!bUsed || Time <= 0.0f || !RigidHandle) { UChaosWheeledVehicleSimulation::ApplyWheelFrictionForces(Time); return; }
			const FNumbers& N = His();
			Press(Time);
			// `VehicleWorldCOM` is counted from the car here, whatever its name says.
			const FVector Up = VehicleState.VehicleUpAxis, Middle = VehicleState.VehicleWorldTransform.TransformPosition(RigidHandle->CenterOfMass());
			const float Mass = float(RigidHandle->M()), Speed = VehicleState.ForwardSpeed / 100.0f, Loose = Slips();
			const bool bStands = !bGas && !bReverse && FMath::Abs(Speed) < 0.6f && VehicleState.VehicleWorldVelocity.SizeSquared() < 100.0 * 100.0;
			const float Pull = (bGas ? Grows(Forward(), Speed) : bReverse ? -Grows(Backward(), -Speed) * 1.6f : 0.0f) * FMath::Clamp(0.8f + (1.0f - Loose) * 0.2f, 0.0f, 1.0f) * Share;
			if (const float Shook = Shaken.exchange(0.0f); Shook > 0.0f) { FlightLeft = FMath::Max(FlightLeft, Shook); }
			// His share is for his steps, ours are shorter and not all the same.
			const auto Takes = [&](float Share) { return 1.0f - FMath::Pow(1.0f - FMath::Clamp(Share, 0.0f, 0.95f), Time / Step); };
			const float Slides = Speed > 3.0f ? FMath::Abs(FMath::RadiansToDegrees(FMath::Atan2(VehicleState.VehicleLocalVelocity.Y, VehicleState.VehicleLocalVelocity.X))) : 0.0f;
			const float Rear = FMath::Lerp(N.RearSpace, 1.0f, FMath::SmoothStep(N.Catch, N.Catch + 25.0f, Slides));
			int32 Down = 0;
			double Eaten = 0.0;
			for (int32 i = 0; i < PVehicle->Wheels.Num(); i++)
			{
				Chaos::FSimpleWheelSim& Wheel = PVehicle->Wheels[i];
				if (!Wheel.InContact()) { Wheel.SetVehicleGroundSpeed(FVector::ZeroVector); Wheel.SetWheelLoadForce(0.0f); Wheel.Simulate(Time); continue; }
				Down++;
				const FHitResult& Hit = WheelState.TraceResult[i];
				// Unreal's wheel still spins and slips by its own rules: for the eye, the gears and the sound.
				if (Hit.PhysMaterial.IsValid()) { Wheel.SetSurfaceFriction(Hit.PhysMaterial->Friction); }
				Wheel.SetVehicleGroundSpeed(FRotator(0.0f, Wheel.SteeringAngle, 0.0f).UnrotateVector(WheelState.LocalWheelVelocity[i]));
				Wheel.Simulate(Time);

				const FVector Normal = Hit.ImpactNormal.Z > 0.3f ? FVector(Hit.ImpactNormal) : Up, At = Hit.ImpactPoint;
				const FVector Ahead = FVector::VectorPlaneProject(VehicleState.VehicleForwardAxis.RotateAngleAxis(Wheel.SteeringAngle, Up), Normal).GetSafeNormal();
				const FVector Side = FVector::CrossProduct(Normal, Ahead);
				const FVector Goes = VehicleState.VehicleWorldVelocity + FVector::CrossProduct(VehicleState.VehicleWorldAngularVelocity, At - Middle);
				const bool bFront = i < 2;
				float Slip = 1.0f;
				if (FlightLeft > 0.0f) { Slip = FMath::Min(Slip, FMath::Lerp(1.0f, N.AfterFlight, FMath::Min(1.0f, FlightLeft))); }
				if (BrakeLeft > 0.0f) { Slip = FMath::Min(Slip, FMath::Lerp(1.0f, N.AfterBrake, FMath::Min(1.0f, BrakeLeft))); }
				if (Loose > 0.0f) { Slip = FMath::Min(Slip, FMath::Lerp(1.0f, bFront ? N.FrontSpace : Rear, Loose)); }
				const auto Pushes = [&](float Its) { return Takes(0.5f * FMath::Clamp(N.Hold, 0.0f, 1.0f) * Its) * Mass / Time / PVehicle->Wheels.Num(); };
				// Space lets the tyres slip, but a slow car it holds, on a steep street as well.
				float Along = -FVector::DotProduct(Goes, Ahead) * Pushes(bStands || (bHandbrake && FMath::Abs(Speed) < 3.0f) ? 1.0f : Slip);
				const float Across = -FVector::DotProduct(Goes, Side) * Pushes(bStands ? 1.0f : Slip);
				if (bBrake || bHandbrake) { const float Most = (bFront ? N.FrontBrake : N.RearBrake) * 100.0f * Mass * (bBrake ? Share : 1.0f); Along = FMath::Clamp(Along, -Most, Most) * (bHandbrake ? 0.8f : 1.0f); }
				else if (!bStands) { Along *= bGas || bReverse ? 0.0f : N.Roll; }
				FVector Force = Ahead * Along + Side * Across;
				Eaten -= Across * FVector::DotProduct(Goes, Side);
				// Standing, it does not creep down a hill.
				if (bStands) { Force += FVector::VectorPlaneProject(FVector(0.0, 0.0, 981.0 * Mass / PVehicle->Wheels.Num()), Normal); }
				AddForceAtPosition(Force, At + Up * FVector::DotProduct(Middle - At, Up) * N.Lift);
				if (!bFront && !bBrake && Pull != 0.0f) { AddForceAtPosition(Ahead * Pull * 100.0f * Mass * 0.5f, At + Up * FVector::DotProduct(Middle - At, Up) * N.Lift); }
			}
			if (!Down)
			{
				// The longer it flew, the longer it takes to hold again: a hump is no flight.
				FlightLeft = FMath::Min(1.0f, FlightLeft + Time * 5.0f);
				AddTorqueInRadians(FVector::CrossProduct(Up, FVector::UpVector) * N.Upright - FVector(VehicleState.VehicleWorldAngularVelocity.X, VehicleState.VehicleWorldAngularVelocity.Y, 0.0) * N.Calm, true, true);
			}
			else
			{
				const FVector Goes = VehicleState.VehicleWorldVelocity;
				if (bGas && Loose > 0.0f && Eaten > 0.0 && Goes.Size() > 300.0) { AddForce(Goes.GetSafeNormal() * Eaten / Goes.Size() * N.Keep * Loose * Share); }
				AddForce(-Up * Mass * N.Press * 100.0f * FMath::Clamp(FMath::Abs(Speed) * 3.6f / 200.0f, 0.0f, 1.0f));
			}
			// A car that stands falls asleep and nothing is counted any more: what is left now would wait for the next start.
			for (float* One : { &FlightLeft, &BrakeLeft, &SpaceLeft }) { *One = bStands && Down ? 0.0f : FMath::Max(0.0f, *One - Time); }
			LooseNow = Loose; TurnedNow = Angle;
		}
	};
}

bool BakuArcade::On() { return bUsed; }
void BakuArcade::Set(bool bOn) { bUsed = bOn; }
void BakuArcade::Keys(float Steer, float Gas, bool bHand) { SteerKey = Steer; GasKey = Gas; bSpace = bHand; }
void BakuArcade::Temper(float Pull, float Top) { Pulls = Pull; Tops = Top; }
void BakuArcade::Jolt(float Seconds) { Shaken = Seconds; }
float BakuArcade::Loose() { return LooseNow; }
float BakuArcade::Turned() { return TurnedNow; }

TUniquePtr<Chaos::FSimpleWheeledVehicle> UBakuWheels::CreatePhysicsVehicle()
{
	VehicleSimulationPT = MakeUnique<FSum>();
	return UChaosVehicleMovementComponent::CreatePhysicsVehicle();
}
