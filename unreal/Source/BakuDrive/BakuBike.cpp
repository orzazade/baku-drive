#include "BakuBike.h"
#include "BakuBikeBody.h"
#include "BakuNight.h"
#include "BakuBits.h"
#include "BakuDrive.h"
#include "BakuDrivePawn.h"
#include "BakuHelp.h"
#include "BakuNight.h"
#include "BakuSounds.h"
#include "BakuStreets.h"
#include "BakuTraffic.h"
#include "Camera/CameraComponent.h"
#include "Components/BoxComponent.h"
#include "Components/InputComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "ProjectRide/BikeNumbers.h"

namespace
{
	constexpr double M = 100.0;				// cm in a metre: the physics counts in metres
	constexpr double WheelFront = 32.65, WheelRear = 31.85;	// cm, the tyres of the model
	constexpr double Round = 6.5;			// cm, how round the tyres are
	const FVector HullHalf(98.0, 22.0, 42.0);
	constexpr double HullUp = 82.0;			// cm, the middle of the box over the ground: a kerb goes under it
	constexpr double LeadsBy = 6.0;			// m/s2 sideways, as hard as a street leads it round a corner by itself
	constexpr double Backwards = 1.3;		// m/s, pushed by the feet

	double Toward(double From, double To, double Rate, double Delta) { return From + (To - From) * (1.0 - FMath::Exp(-Rate * Delta)); }
	double Smooth(double From, double To, double Value) { const double x = FMath::Clamp((Value - From) / (To - From), 0.0, 1.0); return x * x * (3.0 - 2.0 * x); }
	double Turned(double From, double To) { return FMath::FindDeltaAngleRadians(From, To); }
}

ABakuBike::ABakuBike()
{
	PrimaryActorTick.bCanEverTick = true;
	// Before the physics: then the traffic and what lies about meet it where it is.
	PrimaryActorTick.TickGroup = TG_PrePhysics;
	SpawnCollisionHandlingMethod = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Place")));
	Hull = CreateDefaultSubobject<UBoxComponent>(TEXT("Hull"));
	Hull->SetupAttachment(RootComponent);
	Hull->SetUsingAbsoluteLocation(true); Hull->SetUsingAbsoluteRotation(true);
	Hull->SetBoxExtent(HullHalf, false);
	Hull->SetCollisionObjectType(ECC_Vehicle);
	Hull->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
	Hull->SetCollisionResponseToAllChannels(ECR_Block);
	Hull->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	Hull->SetCollisionResponseToChannel(ECC_Visibility, ECR_Ignore);
	Hull->SetCanEverAffectNavigation(false);
	Hull->SetNotifyRigidBodyCollision(true);
	Body = CreateDefaultSubobject<UBakuBikeBody>(TEXT("Body"));
	Body->SetupAttachment(Hull);
	Body->SetRelativeLocationAndRotation(FVector(0.0, 0.0, -HullUp), FRotator(0.0, -90.0, 0.0));
	Eye = CreateDefaultSubobject<UCameraComponent>(TEXT("Eye"));
	Eye->SetupAttachment(RootComponent);
	Eye->SetUsingAbsoluteLocation(true); Eye->SetUsingAbsoluteRotation(true);
	AutoPossessPlayer = EAutoReceiveInput::Disabled;
	AutoPossessAI = EAutoPossessAI::Disabled;
	bUseControllerRotationYaw = false;
}

void ABakuBike::BeginPlay()
{
	Super::BeginPlay();
	Hull->OnComponentHit.AddDynamic(this, &ABakuBike::OnHit);
	FString Kind, Tune;
	FParse::Value(FCommandLine::Get(), TEXT("BakuBikeKind="), Kind);
	Cfg = Kind == TEXT("fast") ? BikeNumbers::Fast() : BikeNumbers::Voge();
	Cfg.railDistance = 1.0e9;				// the rails of its own motorway: here the city has the walls
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuBikeTune="), Tune, false))
	{
		TArray<FString> Each;
		Tune.ParseIntoArray(Each, TEXT(","));
		for (const FString& One : Each)
		{
			FString Name, Value;
			bool bKnown = false;
			One.Split(TEXT("="), &Name, &Value);
#define BAKU_TUNE(What) if (Name == TEXT(#What)) { Cfg.What = FCString::Atod(*Value); bKnown = true; }
			CONFIG_NUMBERS(BAKU_TUNE)
#undef BAKU_TUNE
			UE_LOG(LogBakuDrive, Display, TEXT("Bike: %s = %s%s"), *Name, *Value, bKnown ? TEXT("") : TEXT("  NO SUCH NUMBER"));
		}
	}
	if (Body->Make())
	{
		if (UStaticMesh* Pieces = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Bike/Rough.Rough")))
		{
			Rough = NewObject<UStaticMeshComponent>(this);
			Rough->SetStaticMesh(Pieces);
			Rough->SetupAttachment(Hull);
			Rough->SetRelativeTransform(Body->GetRelativeTransform());
			Rough->SetVisibility(false);
			Rough->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Rough->RegisterComponent();
		}
	}
	// A game without the model shows a plain box.
	else if (UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")))
	{
		const auto Box = [&](const FVector& Middle, const FVector& Size)
		{
			UStaticMeshComponent* One = NewObject<UStaticMeshComponent>(this);
			One->SetStaticMesh(Cube);
			One->SetupAttachment(Hull);
			One->SetRelativeLocation(Middle - FVector(0.0, 0.0, HullUp));
			One->SetRelativeScale3D(Size / 100.0);
			One->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			One->RegisterComponent();
			Shapes.Add(One);
		};
		Box(FVector(0, 0, 75), FVector(120, 22, 50));
		Box(FVector(72.8, 0, WheelFront), FVector(2.0 * WheelFront, 10, 2.0 * WheelFront));
		Box(FVector(-72.8, 0, WheelRear), FVector(2.0 * WheelRear, 14, 2.0 * WheelRear));
		Box(FVector(45, 0, 112), FVector(8, 80, 5));
		if (!Body->HasRider()) { Box(FVector(-20, 0, 128), FVector(26, 40, 62)); }
	}
	else { UE_LOG(LogBakuDrive, Warning, TEXT("Bike: no plain box to show")); }
	StandAt(GetActorLocation(), GetActorRotation().Yaw);
}

void ABakuBike::SetupPlayerInputComponent(UInputComponent* Keys)
{
	Super::SetupPlayerInputComponent(Keys);
	Keys->BindKey(EKeys::F, IE_Pressed, this, &ABakuBike::Door);
	Keys->BindKey(EKeys::Gamepad_FaceButton_Top, IE_Pressed, this, &ABakuBike::Door);
	Keys->BindKey(EKeys::Gamepad_Special_Left, IE_Pressed, this, &ABakuBike::OtherView);
	Keys->BindKey(EKeys::Gamepad_Special_Right, IE_Pressed, this, &ABakuBike::Renew);
	Keys->BindKey(EKeys::R, IE_Pressed, this, &ABakuBike::Renew);
	Keys->BindKey(EKeys::Tab, IE_Pressed, this, &ABakuBike::OtherView);
	Keys->BindKey(EKeys::T, IE_Pressed, GetWorld()->GetSubsystem<UBakuNight>(), &UBakuNight::Next);
	Keys->BindKey(EKeys::Gamepad_DPad_Up, IE_Pressed, GetWorld()->GetSubsystem<UBakuNight>(), &UBakuNight::Next);
	Keys->BindAxisKey(EKeys::MouseX, this, &ABakuBike::MouseAside);
	Keys->BindAxisKey(EKeys::MouseY, this, &ABakuBike::MouseUp);
	// Read in Feel, but Unreal only counts the sticks somebody has asked for.
	for (const FKey& One : { EKeys::Gamepad_LeftX, EKeys::Gamepad_RightX, EKeys::Gamepad_RightY, EKeys::Gamepad_LeftTriggerAxis, EKeys::Gamepad_RightTriggerAxis }) { Keys->BindAxisKey(One); }
}

void ABakuBike::MouseAside(float Value) { if (Car.IsValid() && Value != 0.0f && FMath::Abs(Value) < 12.0f) { Around += Value * 2.4; Still = 0.0; } }
void ABakuBike::MouseUp(float Value) { if (Car.IsValid() && Value != 0.0f && FMath::Abs(Value) < 12.0f) { Above = FMath::Clamp(Above + Value * 1.4, -40.0, 30.0); Still = 0.0; } }

void ABakuBike::StandAt(const FVector& Spot, float ToYaw)
{
	Now = Before = Bike{};
	Now.frontHeat = Now.rearHeat = -10.0;
	Yaw = YawWas = FMath::DegreesToRadians(double(ToYaw));
	At = Was = Spot;
	Left = Gas = Brake = Lean = Pushed = Along = Held = AtLimit = 0.0;
	On = INDEX_NONE; bTurns = false; bJump = true; Blow = 0.0f;
	Moves = FVector::ZeroVector;
	Hull->SetSimulatePhysics(false);
	Hull->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
	if (Rough && Rough->GetCollisionEnabled() != ECollisionEnabled::NoCollision)
	{
		Rough->SetSimulatePhysics(false);
		Rough->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Rough->AttachToComponent(Hull, FAttachmentTransformRules::KeepRelativeTransform);
		Rough->SetRelativeTransform(Body->GetRelativeTransform());
	}
	Body->Gather();
	Settles = 0.0;
	Heights();
	const double Half = Cfg.wheelbase * 0.5 * M, Front = Under(Half) / M, Back = Under(-Half) / M;
	Now.roadFront = Now.bodyFront = Now.wheelFront = Front;
	Now.roadRear = Now.bodyRear = Now.wheelRear = Back;
	Before = Now;
	At.Z = Was.Z = (Front + Back) * 0.5 * M;
	Place();
}

void ABakuBike::Launch(double Speed)
{
	Now.speed = Speed;
	Now.gear = 1.0;
	while (Now.gear < Cfg.gearCount && rpmFromSpeed(Speed, Now.gear, Cfg) > 0.62 * Cfg.redlineRpm) { Now.gear += 1.0; }
	Now.gearGas = 0.4;
	Before = Now;
}

/** The ground from behind the rear wheel to where the front one will be after this picture. A step higher than a kerb is a wall: the box finds that. */
void ABakuBike::Heights()
{
	const double Half = Cfg.wheelbase * 0.5 * M, Extra = FMath::Clamp(32.0 + 5.5 * Now.speed, 32.0, 160.0) + 10.0;
	FloorAt = At;
	FloorWay = FVector(FMath::Cos(Yaw), FMath::Sin(Yaw), 0.0);
	Rear = Half + Extra + Pushed * 12.0;
	const int32 Num = FMath::Min(FMath::CeilToInt32((2.0 * Half + 2.0 * Extra + Now.speed * M * 0.1 + Pushed * 12.0) / Grain) + 1, 96);
	Floor.SetNumUninitialized(Num);
	FCollisionQueryParams Rule(NAME_None, true, this);
	Rule.AddIgnoredActor(Car.Get());
	const UBakuTraffic* Traffic = Car.IsValid() ? Car->GetTraffic() : nullptr;
	const int32 Middle = FMath::Clamp(FMath::RoundToInt32(Rear / Grain), 0, Num - 1);
	const auto Ask = [&](int32 i, double Guess)
	{
		const FVector P = FloorAt + FloorWay * (i * Grain - Rear);
		FHitResult Hit;
		if (!GetWorld()->LineTraceSingleByChannel(Hit, FVector(P.X, P.Y, Guess + 75.0), FVector(P.X, P.Y, Guess - 5000.0), ECC_Visibility, Rule)) { return Guess - 300.0; }
		if (Hit.bStartPenetrating || Hit.ImpactPoint.Z > Guess + 32.0) { return Guess; }
		if (Traffic && (Traffic->Parks(Hit.GetComponent()) || Traffic->Owns(Hit.GetComponent()))) { return Guess; }
		return double(Hit.ImpactPoint.Z);
	};
	Floor[Middle] = Ask(Middle, At.Z);
	for (int32 i = Middle + 1; i < Num; i++) { Floor[i] = Ask(i, Floor[i - 1]); }
	for (int32 i = Middle - 1; i >= 0; i--) { Floor[i] = Ask(i, Floor[i + 1]); }
}

/** The height a wheel rides at there, cm: it rolls over an edge and does not climb it at once. The faster, the bigger the wheel is thought, so a kerb is a push and no blow. */
double ABakuBike::Under(double Ahead) const
{
	const double Big = FMath::Clamp(32.0 + 5.5 * Now.speed, 32.0, 160.0), Spot = (Ahead + Rear) / Grain;
	double High = -1.0e9;
	for (int32 i = FMath::Max(FMath::CeilToInt32(Spot - Big / Grain), 0); i <= FMath::Min(FMath::FloorToInt32(Spot + Big / Grain), Floor.Num() - 1); i++)
	{
		const double Off = (i - Spot) * Grain;
		High = FMath::Max(High, Floor[i] - (Big - FMath::Sqrt(FMath::Max(Big * Big - Off * Off, 0.0))));
	}
	// Right under it, between two samples.
	const int32 k = FMath::Clamp(FMath::FloorToInt32(Spot), 0, Floor.Num() - 2);
	return FMath::Max(High, FMath::Lerp(Floor[k], Floor[k + 1], FMath::Clamp(Spot - k, 0.0, 1.0)));
}

/** Which street it rides on, and how much that one helps: nothing on a square, off the road, and while he turns into another street. */
void ABakuBike::Street(float Delta)
{
	const FBakuStreets* Streets = Car.IsValid() && Car->GetHelp() ? &Car->GetHelp()->Streets : nullptr;
	FBakuStreets::FSpot Spot;
	double Want = 0.0;
	if (Streets && Streets->On(At, FMath::RadiansToDegrees(Yaw), On, Spot))
	{
		const double New = FMath::DegreesToRadians(Spot.Yaw);
		// Another street: its help begins at nothing. The nose does not move by that, only what it is measured against.
		if (Spot.Street != On && FMath::Abs(Turned(StreetYaw, New)) > FMath::DegreesToRadians(8.0)) { Along = 0.0; }
		if (Along <= 0.0) { StreetYaw = New; }
		On = Spot.Street;
		// The lines have corners. It is led round them no faster than a bike can lean at that speed; a sharper one he has to ride himself.
		const double Fast = FMath::Max(Now.speed, 4.0), Most = LeadsBy / Fast;
		StreetYaw += FMath::Clamp(Turned(StreetYaw, New), -Most * Delta, Most * Delta);
		Bend = Toward(Bend, FMath::Clamp(Spot.Bend, -Most / Fast, Most / Fast), 8.0, Delta);
		Aside_ = Spot.Aside;
		const double Off = FMath::Abs(FMath::RadiansToDegrees(Turned(New, Yaw)));
		Want = (1.0 - Smooth(32.0, 52.0, Off)) * (1.0 - Smooth(Spot.Half + 60.0, Spot.Half + 220.0, FMath::Abs(Spot.Aside)));
	}
	else { On = INDEX_NONE; Bend = Toward(Bend, 0.0, 8.0, Delta); if (Along <= 0.0) { StreetYaw = Yaw; } }

	// Does he want into another street? He holds the key, and there is one on that side; or he holds it on and on.
	const double Side = Lean > 0.5 ? 1.0 : Lean < -0.5 ? -1.0 : 0.0;
	if (Side == 0.0 || Side * Held < 0.0) { Held = AtLimit = 0.0; bTurns = false; }
	Held += Side * Delta;
	const double Heading = Turned(StreetYaw, Yaw), Aim = FMath::Asin(FMath::Min(Cfg.asideSpeed / FMath::Max(Now.speed, 1.0), FMath::Sin(FMath::DegreesToRadians(Cfg.asideAngle))));
	AtLimit = Side != 0.0 && Heading * Side > 0.75 * Aim ? AtLimit + Delta : 0.0;
	// Slowly it takes a short press, fast a long one: there the same press is a change of lanes.
	if (!bTurns && FMath::Abs(Held) > FMath::GetMappedRangeValueClamped(FVector2D(8.0, 16.0), FVector2D(0.2, 0.7), Now.speed) && On != INDEX_NONE && Now.speed < 25.0)
	{
		bTurns = (AtLimit > 0.45 && Now.speed < 18.0) || Streets->Leaves(At, FMath::RadiansToDegrees(StreetYaw), Side, 900.0 + 60.0 * Now.speed);
	}
	HelpWanted = bTurns ? 0.0 : Want;
	Along = HelpWanted < Along ? FMath::Max(HelpWanted, Along - Delta * 7.0) : FMath::Min(HelpWanted, Along + Delta * 2.2);
}

/** What the player wants. */
void ABakuBike::Feel(float Delta)
{
	const APlayerController* Hand = Cast<APlayerController>(GetController());
	if (bTold || !Hand) { return; }
	const auto Key = [Hand](const FKey& A, const FKey& B) { return Hand->IsInputKeyDown(A) || Hand->IsInputKeyDown(B) ? 1.0f : 0.0f; };
	ToldGas = FMath::Max(Key(EKeys::W, EKeys::Up), Hand->GetInputAnalogKeyState(EKeys::Gamepad_RightTriggerAxis));
	ToldBrake = FMath::Max(Key(EKeys::S, EKeys::Down), Hand->GetInputAnalogKeyState(EKeys::Gamepad_LeftTriggerAxis));
	const float Stick = Hand->GetInputAnalogKeyState(EKeys::Gamepad_LeftX);
	ToldLean = FMath::Clamp(Key(EKeys::D, EKeys::Right) - Key(EKeys::A, EKeys::Left) + (FMath::Abs(Stick) > 0.12f ? Stick : 0.0f), -1.0f, 1.0f);
	bToldPull = Hand->IsInputKeyDown(EKeys::SpaceBar) || Hand->IsInputKeyDown(EKeys::Gamepad_FaceButton_Bottom);
	const float Aside = Hand->GetInputAnalogKeyState(EKeys::Gamepad_RightX), Up = Hand->GetInputAnalogKeyState(EKeys::Gamepad_RightY);
	if (FMath::Abs(Aside) > 0.15f) { Around += Aside * 150.0 * Delta; Still = 0.0; }
	if (FMath::Abs(Up) > 0.15f) { Above = FMath::Clamp(Above + Up * 70.0 * Delta, -40.0, 30.0); Still = 0.0; }
}

void ABakuBike::Step()
{
	const bool bRides = State == Ridden;
	const auto Hand = [](double From, double To, double In, double Out) { return To > From ? FMath::Min(To, From + In * Tick240) : FMath::Max(To, From - Out * Tick240); };
	Gas = Hand(Gas, bRides ? ToldGas : 0.0, BikeNumbers::GasOn, BikeNumbers::GasOff);
	Brake = Hand(Brake, bRides ? ToldBrake : 1.0, BikeNumbers::GasOn, BikeNumbers::GasOff);
	Lean = Hand(Lean, bRides ? ToldLean : 0.0, BikeNumbers::Steer, BikeNumbers::Steer);
	bPull = bRides && bToldPull;

	// It stands and he still holds the brake: his feet push it back.
	const bool bBack = bRides && ToldBrake > 0.3f && ToldGas < 0.1f && Now.speed < 0.05;
	Pushed = Hand(Pushed, bBack ? Backwards : 0.0, 1.8, 4.0);

	const FVector Way(FMath::Cos(Yaw), FMath::Sin(Yaw), 0.0);
	const double Half = Cfg.wheelbase * 0.5 * M, Here = (At - FloorAt) | FloorWay;
	Ground Road;
	Road.front = Under(Here + Half) / M;
	Road.rear = Under(Here - Half) / M;
	Road.slope = FMath::Clamp((Road.front - Road.rear) / Cfg.wheelbase, -0.6, 0.6);
	Road.along = Along;
	Input Keys;
	Keys.throttle = Gas; Keys.brake = Pushed > 0.0 ? 0.0 : Brake; Keys.steer = Lean; Keys.pull = bPull ? 1.0 : 0.0;

	// The physics measures from the street. What it turns is added to where the nose points in the world, so another street never moves the nose.
	Now.heading = Turned(StreetYaw, Yaw);
	Now.x = 0.0;
	const double Heading = Now.heading, Distance = Now.distance;
	stepBike(Now, Keys, Cfg, Tick240, Bend, Road);
	if (Pushed > 0.0) { Now.speed = 0.0; }
	const double Turns = Now.heading - Heading + Bend * (Now.distance - Distance) - Pushed * Lean * 0.5 * Tick240;
	Yaw += Turns;
	At += FVector(FMath::Cos(Yaw), FMath::Sin(Yaw), 0.0) * ((Now.speed - Pushed) * M * Tick240);
	At.Z = (Now.wheelFront + Now.wheelRear) * 0.5 * M;
}

/** Walls, posts and cars. A flat touch scrapes, more than `hitCrash` m/s straight into something throws him off. */
void ABakuBike::Walls(const FVector& From, float Delta)
{
	const FVector Went = At - From;
	const FQuat Looks = FRotator(FMath::RadiansToDegrees(FMath::Atan2(Now.wheelFront - Now.wheelRear, Cfg.wheelbase)), FMath::RadiansToDegrees(Yaw), 0.0).Quaternion();
	const FVector Up(0.0, 0.0, HullUp);
	FCollisionQueryParams Rule(NAME_None, false, this);
	const FCollisionShape Box = FCollisionShape::MakeBox(HullHalf);
	UBakuTraffic* Traffic = Car.IsValid() ? Car->GetTraffic() : nullptr;
	Scraped = FMath::Max(Scraped - Delta, 0.0f);
	double WallWants = 0.0;
	FVector Start = From, Rest = Went;
	for (int32 Round_ = 0; Round_ < 3; Round_++)
	{
		FHitResult Hit;
		if (!GetWorld()->SweepSingleByChannel(Hit, Start + Up, Start + Rest + Up, Looks, ECC_Vehicle, Box, Rule)) { Start += Rest; break; }
		const FVector N = Hit.bStartPenetrating ? Hit.Normal : Hit.ImpactNormal;
		// A steep road is no wall.
		if (N.Z > 0.65 && !Hit.bStartPenetrating) { Start += Rest; break; }
		FVector Out = N.GetSafeNormal2D();
		// Under it or in it, with no side to say: away from its middle.
		if (Out.SizeSquared() < 0.1 || FMath::Abs(N.Z) > 0.9) { Out = (Start - (Hit.GetComponent() ? Hit.GetComponent()->Bounds.Origin : Hit.ImpactPoint)).GetSafeNormal2D(); }
		const FVector Speed = FVector(FMath::Cos(Yaw), FMath::Sin(Yaw), 0.0) * ((Now.speed - Pushed) * M);
		FVector Theirs = FVector::ZeroVector, After = Speed;
		UPrimitiveComponent* What = Hit.GetComponent();
		if (Traffic && What)
		{
			if (Traffic->Parks(What) && -(Speed | Out) > 120.0) { if (UPrimitiveComponent* Loose = Traffic->Unpark(What, Hit.Item, Hit.ImpactPoint)) { What = Loose; } }
			if (Traffic->Owns(What)) { Theirs = Traffic->MovesOf(What); Traffic->Strike(What, Hit.ImpactPoint, Out, Speed, After, Cfg.mass); }
		}
		const double Into = ((Theirs - Speed) | Out) / M;
		if (Into > 0.3 || Scraped <= 0.0f)
		{
			Touched = FString::Printf(TEXT("%s"), *GetNameSafe(Hit.GetActor()));
			if (const UStaticMeshComponent* Mesh = Cast<UStaticMeshComponent>(Hit.GetComponent())) { Touched = GetNameSafe(Mesh->GetStaticMesh()); }
			Blow = Into;
			if (Into > 0.3) { Bumps++; }
		}
		if (Into > Cfg.hitCrash && State == Ridden)
		{
			At = Start + Rest * Hit.Time;
			Moves = After - Out * FMath::Min((After | Out) + 0.0, 0.0) * 0.9;
			UE_LOG(LogBakuDrive, Log, TEXT("Bike: fell, %.1f m/s into %s, x %.0f y %.0f, %.0f cm over the road, %.0f ahead, %.0f aside, its face %.2f %.2f %.2f%s"), Into, *Touched, At.X / 100.0, -At.Y / 100.0, Hit.ImpactPoint.Z - Start.Z,
				Stands().InverseTransformPositionNoScale(Hit.ImpactPoint).X, Stands().InverseTransformPositionNoScale(Hit.ImpactPoint).Y, N.X, N.Y, N.Z, Hit.bStartPenetrating ? TEXT(", was in it already") : TEXT(""));
			Fall(3);
			return;
		}
		// Up to it, a hair away, and on along it.
		Start += Hit.bStartPenetrating ? Out * (Hit.PenetrationDepth + 0.5) : Rest * Hit.Time + Out * 0.4;
		Rest = FVector::VectorPlaneProject(Rest * (Hit.bStartPenetrating ? 1.0 : 1.0 - Hit.Time), Out);
		if (Into > 0.05 && Now.speed > 0.1)
		{
			// Rubber and metal on stone cost speed, and the nose comes round along the wall over some moments, never at once.
			const double Wall = FMath::Atan2(Out.X, -Out.Y), Way = FMath::Abs(Turned(Yaw, Wall)) < HALF_PI ? Wall : Wall + UE_DOUBLE_PI;
			const double Turn = Turned(Yaw, Way) + ((Out.X * -FMath::Sin(Way) + Out.Y * FMath::Cos(Way)) > 0.0 ? 1.0 : -1.0) * FMath::Min(Cfg.railNudge / FMath::Max(Now.speed, 2.0), 0.3);
			WallWants = FMath::Clamp(Turn * 9.0, -2.2, 2.2);
			Now.speed = FMath::Max(0.0, Now.speed - Into * FMath::Min(1.0, 9.0 * Delta) - 8.0 * FMath::Clamp(Now.speed / 5.0, 0.0, 1.0) * Delta);
			if (Scraped <= 0.0f && Now.speed > 2.0)
			{
				BakuSounds::Play(this, TEXT("bump"), FMath::Clamp(float(Into) / 5.0f, 0.12f, 0.6f), 1.2f);
				if (Car.IsValid() && Car->GetBits()) { Car->GetBits()->Throw(UBakuBits::Spark, 26, Hit.ImpactPoint, FVector(12, 12, 12), Speed * 0.6, 220.0f, At.Z, FLinearColor(1.0f, 0.55f, 0.18f)); }
			}
			Scraped = 0.22f;
		}
		if (Rest.SizeSquared() < 0.01) { break; }
	}
	At = FVector(Start.X, Start.Y, At.Z);
	// Softly in and softly out.
	WallTurn += FMath::Clamp(WallWants - WallTurn, -14.0 * Delta, 14.0 * Delta);
	Yaw += WallTurn * Delta;
}

void ABakuBike::Tick(float Delta)
{
	Super::Tick(Delta);
	const double Began = FPlatformTime::Seconds();
	Delta = FMath::Min(Delta, 0.1f);
	if (State == Lies) { Fallen(Delta); if (State == Lies) { SeaCheck(); } See(Delta); return; }
	if (State == Ridden) { Feel(Delta); }
	Street(Delta);
	const bool bStill = State == Parked && Now.speed < 0.01 && FMath::Abs(Now.wheelFrontRate) + FMath::Abs(Now.wheelRearRate) < 0.001;
	Settles = bStill ? Settles + Delta : 0.0;
	if (Settles < 1.5)
	{
		double Mark = FPlatformTime::Seconds();
		const auto Lap = [this, &Mark](int32 Which) { const double Is = FPlatformTime::Seconds(); Spent[Which] = (Is - Mark) * 1000.0; Mark = Is; };
		Heights();
		Lap(0);
		const FVector From = At;
		Left += Delta;
		while (Left >= Tick240)
		{
			Before = Now; Was = At; YawWas = Yaw;
			Step();
			Left -= Tick240;
			if (Now.fallen != 0.0) { UE_LOG(LogBakuDrive, Log, TEXT("Bike: fell by itself, kind %.0f, %.0f km/h, lean %.0f"), Now.fallen, Now.speed * 3.6, FMath::RadiansToDegrees(Now.lean)); Fall(int32(Now.fallen)); return; }
		}
		const FVector Steps = At - Was;
		const double Swung = Yaw - YawWas;
		Lap(1);
		Walls(From, Delta);
		Lap(2);
		if (State == Lies) { return; }
		// A wall moves both ends of the last step, or it trembles when the pictures come unevenly.
		Was = At - Steps;
		YawWas = Yaw - Swung;
		Moves = FVector(FMath::Cos(Yaw), FMath::Sin(Yaw), 0.0) * ((Now.speed - Pushed) * M);
		Rolled = (Now.speed - Pushed) * Delta; Slipped = FMath::Clamp(Now.slip, -20.0, 20.0) * Delta;
		Place();
		Lap(3);
		// The ground itself, not the rounded one the wheels are led over.
		const double Here = (At - FloorAt) | FloorWay, Half = Cfg.wheelbase * 0.5 * M;
		const auto Real = [this](double Ahead) { const double Spot = FMath::Clamp((Ahead + Rear) / Grain, 0.0, Floor.Num() - 1.001); const int32 k = int32(Spot); return FMath::Lerp(Floor[k], Floor[k + 1], Spot - k); };
		DeepFront = Real(Here + Half) - Now.wheelFront * M;
		DeepRear = Real(Here - Half) - Now.wheelRear * M;
	}
	SeaCheck();
	if (State == Ridden) { See(Delta); }
	const double Took = (FPlatformTime::Seconds() - Began) * 1000.0;
	Worked += Took; Ticks++;
	if (Took > Slowest) { Slowest = Took; UE_LOG(LogBakuDrive, Log, TEXT("Bike: %.2f ms of work at %.0f km/h: ground %.2f, steps %.2f, walls %.2f, shape %.2f"), Took, Now.speed * 3.6, Spent[0], Spent[1], Spent[2], Spent[3]); }
}

/** Puts everything where it is just now, between the last two steps of the physics. */
void ABakuBike::Place()
{
	const double Part = Left / Tick240;
	const auto Mix = [Part](double A, double B) { return FMath::Lerp(A, B, Part); };
	const double Nose = Mix(YawWas, Yaw) + Mix(Before.slide, Now.slide), Leans = Mix(Before.shownLean, Now.shownLean) + (State == Parked ? FMath::DegreesToRadians(-8.0) : 0.0);
	// The frame rides on the springs: how far each one is pressed, m, as far as the model can.
	const double PressFront = FMath::Clamp(Mix(Before.wheelFront - Before.bodyFront, Now.wheelFront - Now.bodyFront), -0.052, 0.103), PressRear = FMath::Clamp(Mix(Before.wheelRear - Before.bodyRear, Now.wheelRear - Now.bodyRear), -0.033, 0.092);
	const double Front = (Mix(Before.wheelFront, Now.wheelFront) - PressFront) * M, Back = (Mix(Before.wheelRear, Now.wheelRear) - PressRear) * M;
	const double Up = Mix(Before.wheelie, Now.wheelie), Tail = Mix(Before.stoppie, Now.stoppie), Half = Cfg.wheelbase * 0.5 * M;
	const FVector Spot = FMath::Lerp(Was, At, Part);
	SetActorLocationAndRotation(FVector(Spot.X, Spot.Y, (Front + Back) * 0.5), FRotator(0.0, FMath::RadiansToDegrees(Nose), 0.0), false, nullptr, ETeleportType::None);

	// It rolls over the round edge of the tyre, and tips around the wheel that stays on the road.
	const FQuat Looks = FRotator(FMath::RadiansToDegrees(FMath::Atan2(Front - Back, 2.0 * Half)), FMath::RadiansToDegrees(Nose), FMath::RadiansToDegrees(Leans)).Quaternion();
	const FVector Middle = FVector(Spot.X, Spot.Y, (Front + Back) * 0.5) + FRotator(0.0, FMath::RadiansToDegrees(Nose), 0.0).RotateVector(FVector(0.0, -Round * FMath::Sin(Leans), Round * (1.0 - FMath::Cos(Leans))));
	const FQuat Tips = FRotator(FMath::RadiansToDegrees(Up - Tail), 0.0, 0.0).Quaternion();
	const FVector Hinge = Up > 0.0 ? FVector(-Half, 0.0, WheelRear) : FVector(Half, 0.0, WheelFront);
	const FQuat All = Looks * Tips;
	const FVector Foot = Middle + Looks.RotateVector(Hinge - Tips.RotateVector(Hinge));
	Hull->SetWorldLocationAndRotation(Foot + All.RotateVector(FVector(0.0, 0.0, HullUp)), All, false, nullptr, ETeleportType::None);

	UBakuBikeBody::FLook Look;
	Look.Steer = Mix(Before.steerAngle + Before.wobble, Now.steerAngle + Now.wobble);
	if (Pushed > 0.0) { Look.Steer = -Lean * 0.4; }
	Look.ForkIn = PressFront / 0.89649;
	Look.ArmUp = PressRear / 0.548;
	Look.Rolls = Rolled; Look.Slips = Slipped;
	Rolled = Slipped = 0.0;
	Look.Gas = Gas; Look.Brake = State == Ridden ? Brake : 0.0;
	Look.Clutch = State == Ridden && (Now.clutch != 0.0 || Now.shiftTimer > 0.0) ? 1.0 : 0.0;
	Look.Gear = int32(Now.gear);
	Look.Speed = Now.speed - Pushed; Look.Lean = Leans; Look.Side = Now.bodySide; Look.Back = Now.bodyBack; Look.Tuck = Now.tuck;
	Look.bRider = State == Ridden; Look.bStand = State == Parked; Look.bEyes = bEyes;
	Look.Dark = UBakuNight::In(GetWorld());
	Body->Show(Look, GetWorld()->GetDeltaSeconds());
}

void ABakuBike::Mount()
{
	// It lies somewhere: up with it first, or its shape goes on tumbling without it.
	if (State == Lies) { StandAt(Hull->GetComponentLocation() - FVector(0.0, 0.0, 25.0), Hull->GetComponentRotation().Yaw); }
	bThrown = false;
	State = Ridden;
	Down = 0.0f; Now.fallen = 0.0;
	Around = Above = 0.0; bJump = true;
	Gas = Brake = Lean = 0.0;
}

void ABakuBike::Door()
{
	if (State != Ridden || !Car.IsValid()) { return; }
	if (Now.speed > 2.5) { Car->GetHelp()->Tell(TEXT("Stop first, then  F  get off")); return; }
	// The side stand is on the left.
	FVector Place_;
	for (const FVector& Try : { FVector(-10, -85, 0), FVector(-10, 85, 0), FVector(-60, -95, 0), FVector(60, 95, 0), FVector(-190, 0, 0), FVector(190, 0, 0) })
	{
		if (!Car->RoomBeside(Stands(), Try, Place_, this)) { continue; }
		State = Parked;
		Now.speed = Pushed = 0.0;
		Moves = FVector::ZeroVector;
		Place();
		Car->OffTheBike(Place_, FMath::RadiansToDegrees(Yaw) + 90.0);
		return;
	}
	Car->GetHelp()->Tell(TEXT("No room to get off here"));
}

void ABakuBike::Renew()
{
	if (!Car.IsValid()) { return; }
	const double Clock_ = GetWorld()->GetTimeSeconds();
	const bool bAgain = Clock_ - LastReset < 20.0 && FVector::Dist(At, LastPlace) < 2000.0;
	Tries = bAgain ? Tries + 1 : 0;
	LastReset = Clock_;
	FTransform Road;
	if (!Car->GetHelp()->RoadNear(bAgain ? LastPlace : At, FMath::RadiansToDegrees(Yaw), Road, Tries * 1000.0f)) { return; }
	if (!bAgain) { LastPlace = Road.GetLocation(); }
	if (Car->GetTraffic()) { Car->GetTraffic()->Clear(Road.GetLocation(), 2500.0); }
	if (State == Lies) { Rescue(Road); } else { StandAt(Road.GetLocation(), Road.Rotator().Yaw); }
}

void ABakuBike::Rescue(const FTransform& Where)
{
	const bool bHim = bThrown && GetController();
	StandAt(Where.GetLocation(), Where.Rotator().Yaw);
	State = bHim ? Ridden : Parked;
	bThrown = false;
	NoPlace = 0;
	if (bHim) { Door(); }
}

/** He does not swim, and nobody falls off the world: back to where it was dry some seconds ago. */
void ABakuBike::SeaCheck()
{
	DryClock += GetWorld()->GetDeltaSeconds();
	if (DryClock < 0.5f || !Car.IsValid()) { return; }
	DryClock = 0.0f;
	const float Sea = Car->SeaAt();
	if (At.Z < Sea - 60.0f && !Dry.IsEmpty() && !Car->IsIndoors(At + FVector(0, 0, 60)))
	{
		const FTransform Back = Dry[0];
		Dry.SetNum(1);
		UE_LOG(LogBakuDrive, Log, TEXT("Bike: in the sea or off the world, back to x %.0f y %.0f"), Back.GetLocation().X / 100.0, -Back.GetLocation().Y / 100.0);
		if (State == Lies) { Rescue(Back); } else { StandAt(Back.GetLocation(), Back.Rotator().Yaw); }
		return;
	}
	if (State == Lies || Now.airborne != 0.0 || At.Z < Sea + 100.0f) { return; }
	Dry.Add(Stands());
	if (Dry.Num() > 8) { Dry.RemoveAt(0); }
}

UPrimitiveComponent* ABakuBike::Tumbles() const { return Rough ? static_cast<UPrimitiveComponent*>(Rough) : Hull; }

void ABakuBike::Fall(int32 How)
{
	bThrown = State == Ridden;
	State = Lies;
	Down = 0.0f; FellBy = How; NoPlace = 0;
	const FVector Way(FMath::Cos(Yaw), FMath::Sin(Yaw), 0.0);
	if (How < 3) { Moves = Way * (Now.speed * M); }
	const bool bFlies = bThrown && Body->Throw(Moves + FVector(0.0, 0.0, 130.0));
	UPrimitiveComponent* One = Tumbles();
	if (Rough)
	{
		// Its true shape tumbles, the box goes along with it.
		Rough->SetCollisionObjectType(ECC_Vehicle);
		Rough->SetCollisionResponseToAllChannels(ECR_Block);
		Rough->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
		Rough->SetCollisionResponseToChannel(ECC_Visibility, ECR_Ignore);
		Rough->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
		Hull->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	}
	// He starts in the middle of it: they don't push each other away.
	One->SetCollisionResponseToChannel(ECC_PhysicsBody, bFlies ? ECR_Ignore : ECR_Block);
	One->SetSimulatePhysics(true);
	One->SetMassOverrideInKg(NAME_None, 206.0f, true);
	One->SetUseCCD(true);
	One->SetPhysicsLinearVelocity(Moves + FVector(0.0, 0.0, 60.0));
	// It goes down to the side it leaned to.
	const double Side = Now.lean >= 0.0 ? 1.0 : -1.0;
	One->SetPhysicsAngularVelocityInDegrees(Hull->GetForwardVector() * (-Side * 170.0));
	Now.speed = Gas = Brake = Lean = Pushed = 0.0;
	BakuSounds::Play(this, How >= 3 ? TEXT("crash") : TEXT("bump"), 0.8f, 1.1f);
	if (Car.IsValid() && Car->GetBits()) { Car->GetBits()->Throw(UBakuBits::Spark, 40, At + FVector(0, 0, 30), FVector(40, 40, 10), Moves * 0.7, 260.0f, At.Z, FLinearColor(1.0f, 0.55f, 0.18f)); }
}

bool ABakuBike::Knock(const FVector& Speed)
{
	const double Now_ = GetWorld()->GetTimeSeconds();
	if (State == Ridden || Now_ - LastKnock < 0.25) { return false; }
	LastKnock = Now_;
	if (State == Lies) { Tumbles()->SetPhysicsLinearVelocity(Speed + FVector(0.0, 0.0, 80.0)); return true; }
	Moves = Speed;
	// Away from the car that comes.
	Now.lean = (Speed | FVector(-FMath::Sin(Yaw), FMath::Cos(Yaw), 0.0)) >= 0.0 ? 0.01 : -0.01;
	UE_LOG(LogBakuDrive, Log, TEXT("Bike: knocked over where it stood, %.1f m/s"), Speed.Size() / 100.0);
	Fall(4);
	return true;
}

/** Whoever touches it while it stands alone. The player's own car tells it by itself (BakuCrash), with the speed it had before. */
void ABakuBike::OnHit(UPrimitiveComponent* Mine, AActor* Other, UPrimitiveComponent* Theirs, FVector Push, const FHitResult& Hit)
{
	if (State != Parked || !Theirs || Other == Car.Get()) { return; }
	const FVector Speed = Theirs->GetPhysicsLinearVelocity();
	if (Speed.Size2D() > 120.0) { Knock(Speed * 0.8); }
}

void ABakuBike::Fallen(float Delta)
{
	const float Was_ = Down;
	Down += Delta;
	Moves = Tumbles()->GetPhysicsLinearVelocity();
	if (Rough) { Hull->SetWorldTransform(Body->GetRelativeTransform().Inverse() * Rough->GetComponentTransform(), false, nullptr, ETeleportType::TeleportPhysics); }
	At = Hull->GetComponentLocation() - FVector(0.0, 0.0, 25.0);
	SetActorLocation(At);
	if (bThrown && Was_ < GetsUp && Down >= GetsUp && Car.IsValid() && GetController())
	{
		const FTransform Lying(FRotator(0.0, Hull->GetComponentRotation().Yaw, 0.0), At);
		FVector Place_, Where;
		// Where he lies himself, if he flew off.
		if (Body->Lies(Where) && FVector::Dist2D(Where, At) < 4000.0 && Where.Z > Car->SeaAt())
		{
			const FTransform His(Lying.GetRotation(), Where);
			for (const FVector& Try : { FVector(0, 0, 0), FVector(0, -70, 0), FVector(0, 70, 0), FVector(-70, 0, 0), FVector(70, 0, 0), FVector(0, -140, 0), FVector(0, 140, 0) })
			{
				if (!bNoRoom && Car->RoomBeside(His, Try, Place_, this)) { Body->Gather(); bThrown = false; Car->OffTheBike(Place_, Lying.Rotator().Yaw); return; }
			}
		}
		for (const FVector& Try : { FVector(0, -140, 0), FVector(0, 140, 0), FVector(-200, 0, 0), FVector(200, 0, 0), FVector(0, -260, 0), FVector(0, 260, 0) })
		{
			if (!bNoRoom && Car->RoomBeside(Lying, Try, Place_, this)) { Body->Gather(); bThrown = false; Car->OffTheBike(Place_, Lying.Rotator().Yaw); return; }
		}
		Down = GetsUp - 0.5f;	// no room yet: he lies a moment longer
		if (++NoPlace < 5) { return; }
		// There will be none: back to the last good place, or to the nearest road.
		FTransform Road;
		if (!Dry.IsEmpty()) { Rescue(FTransform(Dry.Last())); }
		else if (Car->GetHelp()->RoadNear(At, FMath::RadiansToDegrees(Yaw), Road)) { Rescue(Road); }
	}
}

FVector ABakuBike::Lying() const { return Hull->GetComponentLocation(); }
FVector ABakuBike::EyeAt() const { return Eye->GetComponentLocation(); }

/** The two views: from behind, and out of the rider's eyes. */
void ABakuBike::See(float Delta)
{
	if (!GetController()) { return; }
	const bool bLies = State == Lies;
	const double Fast = FMath::Clamp(Now.speed / 83.0, 0.0, 1.0), Leans = bLies ? 0.0 : Now.shownLean, Nose = bLies ? Follow : Yaw;
	FVector Thrown;
	const FVector Middle = bLies ? (Body->Lies(Thrown) ? Thrown - FVector(0, 0, 20) : Hull->GetComponentLocation() - FVector(0, 0, 40)) : GetActorLocation();
	const double Slope = bLies ? 0.0 : FMath::Atan2(Now.roadFront - Now.roadRear, Cfg.wheelbase);
	if (bJump) { Follow = Nose; Head = Leans; Dip = 0.0; Hill = Slope; Reach = 100.0; bJump = false; }
	Follow += Turned(Follow, Nose) * (1.0 - FMath::Exp(-(bEyes ? 11.0 : 4.0) * Delta));
	Head = Toward(Head, Leans, BikeNumbers::HeadFollow, Delta);
	Dip = Toward(Dip, bLies ? 0.0 : Brake, 7.0, Delta);
	Hill = Toward(Hill, FMath::Clamp(Slope, -0.35, 0.35), 4.0, Delta);
	Clock += Delta;
	Still += Delta;
	if (Still > 2.5 && Now.speed > 2.0) { Around = FRotator::NormalizeAxis(Around) * FMath::Exp(-2.0 * Delta); Above *= FMath::Exp(-2.0 * Delta); }
	Buzz += Now.rpm / 60.0 * 0.13 * 2.0 * UE_DOUBLE_PI * Delta;
	const auto Gust = [this](double A, double B) { return 0.6 * FMath::Sin(Clock * A) + 0.4 * FMath::Sin(Clock * B + 1.0); };
	const bool bIn = bEyes && !bLies;
	const double Engine = (bLies ? 0.0 : bIn ? 1.0 : 0.4) * 0.0005 * (0.4 + 0.6 * Gas), Wind = (bIn ? 1.0 : 0.5) * 0.0045 * Fast * Fast, Scrape = Scraped > 0.0f && Now.speed > 1.0 ? 0.003 : 0.0;
	const double ShakeUp = Engine * FMath::Sin(Buzz) + Wind * Gust(23, 37) + Scrape * Gust(83, 47), ShakeAside = 0.6 * Wind * Gust(19, 31);
	const double ShakeRoll = 0.8 * Wind * Gust(17, 29) + Engine * FMath::Sin(1.7 * Buzz) + Scrape * Gust(37, 67);
	FVector From;
	double Up, Aside, Roll, Wide;
	if (bIn)
	{
		// 1.39 m above the road when it stands upright; it goes to the inside with the bike.
		From = Hull->GetComponentTransform().TransformPositionNoScale(FVector(-18.0, 0.0, 139.0 - HullUp));
		Up = Hill - 0.226 - 0.06 * Dip;
		Aside = Follow;
		Roll = BikeNumbers::EyesTilt * Head;
		Wide = FMath::Lerp(74.0, 90.0, Fast);
	}
	else
	{
		const double Far = (4.3 + 1.1 * Fast) * M, Turn = Follow + FMath::DegreesToRadians(Around);
		const FVector Inside = FVector(-FMath::Sin(Follow), FMath::Cos(Follow), 0.0) * (40.0 * FMath::Sin(Head));
		// It looks at a spot 7 m ahead of the bike, from 1.75 m up.
		const FVector Pivot = Middle + Inside + FVector(0.0, 0.0, 130.0);
		const FVector Want = Middle + Inside + FVector(-FMath::Cos(Turn), -FMath::Sin(Turn), 0.0) * Far * FMath::Cos(FMath::DegreesToRadians(Above)) + FVector(0.0, 0.0, 175.0 - Far * FMath::Sin(Hill) - Far * FMath::Sin(FMath::DegreesToRadians(Above)));
		// No wall in between: nearer at once, back slowly.
		FHitResult Wall;
		FCollisionQueryParams Rule(NAME_None, false, this);
		const double Long = FVector::Dist(Pivot, Want);
		const bool bHit = GetWorld()->SweepSingleByChannel(Wall, Pivot, Want, FQuat::Identity, ECC_Camera, FCollisionShape::MakeSphere(18.0f), Rule) && !Wall.bStartPenetrating;
		const double Free = bHit ? FMath::Max(double(Wall.Distance), 60.0) : Long;
		Reach = Free < Reach ? Free : FMath::Min(Toward(Reach, Free, 2.5, Delta), Free);
		From = Pivot + (Want - Pivot).GetSafeNormal() * Reach;
		const FVector To = Middle + Inside + FVector(FMath::Cos(Turn), FMath::Sin(Turn), 0.0) * 700.0 + FVector(0.0, 0.0, 75.0 + 700.0 * FMath::Sin(Hill) + 700.0 * FMath::Sin(FMath::DegreesToRadians(Above)));
		const FRotator Looks = (To - Want).Rotation();
		Up = FMath::DegreesToRadians(Looks.Pitch);
		Aside = Turn;
		Roll = BikeNumbers::BehindTilt * Head;
		Wide = FMath::Lerp(58.0, 74.0, Fast);
	}
	if (bIn) { Aside += FMath::DegreesToRadians(FMath::Clamp(Around, -110.0, 110.0)); Up += FMath::DegreesToRadians(Above); }
	Eye->SetWorldLocationAndRotation(From, FRotator(FMath::RadiansToDegrees(Up + ShakeUp), FMath::RadiansToDegrees(Aside + ShakeAside), FMath::RadiansToDegrees(Roll + ShakeRoll)));
	// FEEL.md gives the angle from top to bottom, as the browser counts it; Unreal wants the one from side to side.
	Eye->SetFieldOfView(FMath::RadiansToDegrees(2.0 * FMath::Atan(FMath::Tan(FMath::DegreesToRadians(Wide * 0.5)) * 16.0 / 9.0)));
	Eye->bConstrainAspectRatio = false;
}
