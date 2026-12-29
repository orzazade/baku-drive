#include "BakuEpicDrive.h"
#include "BakuArcade.h"
#include "BakuDrive.h"
#include "BakuDrivePawn.h"
#include "BakuHelp.h"
#include "ChaosVehicleWheel.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "UObject/UnrealType.h"

namespace
{
	int32 Drives = 0;
	// Epic's cars are set for a stick, which says itself how far it is pushed. A key is all or nothing, and with their slow start it was half a second before the car turned.
	// So these few things are ours, for all the cars. `-BakuTune="Rise=5 Lock=0.7"` tries others (`tools/handling-test.zsh`).
	constexpr float Rise = 5.0f, Fall = 9.0f;		// from no turn to all of it, so many times a second
	constexpr float Soft = 1.0f;					// 1: a short tap turns less than its share, 0: just its share
	constexpr float Lock = 0.7f;					// how much of the turn is left at speed: 1 as in Epic's cars, 0 all of it
	constexpr float FrontGrip = 1.35f, RearGrip = 1.35f;	// times the grip of Epic's tyres
	constexpr float Power = 1.25f;					// times the pull of Epic's engines: the small ones hardly got away
	constexpr float Tail = 0.8f;					// what a rear tyre still holds once it slides
	constexpr float Space = 0.55f;					// what is left of the grip at the back while Space is held
	float Of(const TCHAR* Name, float Value)
	{
		static const FString Tune = [] { FString Says; FParse::Value(FCommandLine::Get(), TEXT("BakuTune="), Says); return Says; }();
		FParse::Value(*Tune, *(FString(Name) + TEXT("=")), Value);
		return Value;
	}
	constexpr int32 Sports = 6;
	constexpr float Front = 39.0f, Rear = 40.0f;	// cm, our wheels: the body of every car sits on them (`UBakuBody::Measure`)

	/** Epic's wheel with our size. Gives back how big Epic's own is. */
	UClass* Wheel(const FString& Path, float Size, float& Epics, float More, bool bRear)
	{
		static TMap<FString, float> Were;
		UClass* Kind = LoadClass<UChaosVehicleWheel>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!Kind) { return nullptr; }
		UChaosVehicleWheel* One = Kind->GetDefaultObject<UChaosVehicleWheel>();
		if (!Were.Contains(Path)) { Were.Add(Path, One->WheelRadius); }
		Epics = Were[Path];
		One->WheelRadius = Size;
		static TMap<FString, FVector4f> Epics_;
		if (!Epics_.Contains(Path)) { Epics_.Add(Path, FVector4f(One->FrictionForceMultiplier, One->CorneringStiffness, One->SideSlipModifier, 0.0f)); }
		const FVector4f& Its = Epics_[Path];
		One->FrictionForceMultiplier = Its.X * More; One->CorneringStiffness = Its.Y * More;
		One->SideSlipModifier = bRear ? Of(TEXT("Tail"), Tail) : Its.Z;
		return Kind;
	}
}

int32 BakuEpicDrive::Now() { return Drives; }
float BakuEpicDrive::Loose() { static const float Left = Of(TEXT("Space"), Space); return Left; }

bool BakuEpicDrive::Put(UChaosWheeledVehicleMovementComponent* Drive, int32 Which)
{
	static const bool bOld = FParse::Param(FCommandLine::Get(), TEXT("BakuOwnDrive")) || FParse::Param(FCommandLine::Get(), TEXT("BakuPlain"));
	TArray<FString> Lines;
	if (bOld || !FFileHelper::LoadFileToStringArray(Lines, *(FPaths::ProjectContentDir() / FString::Printf(TEXT("Driving/epic%02d.txt"), Which)))) { return false; }
	TMap<FString, FString> Says;
	for (const FString& Line : Lines) { if (FString Name, Value; Line.Split(TEXT("="), &Name, &Value)) { Says.Add(Name, Value); } }
	float Before = 0.0f, Behind = 0.0f;
	UClass* First = Wheel(Says.FindRef(TEXT("Front")), Front, Before, Of(TEXT("FrontGrip"), FrontGrip), false);
	UClass* Last = Wheel(Says.FindRef(TEXT("Rear")), Rear, Behind, Of(TEXT("RearGrip"), RearGrip), true);
	if (!First || !Last) { return false; }
	int32 Set = 0;
	for (const auto& [Name, Value] : Says)
	{
		if (const FProperty* What = FindFProperty<FProperty>(Drive->GetClass(), *Name); What && What->ImportText_InContainer(*Value, Drive, Drive, PPF_None)) { Set++; }
	}
	for (int32 i = 0; i < Drive->WheelSetups.Num(); i++) { Drive->WheelSetups[i].WheelClass = i < 2 ? First : Last; }
	Drive->SteeringInputRate.InputCurveFunction = Of(TEXT("Soft"), Soft) > 0.5f ? EInputFunctionType::SquaredFunction : EInputFunctionType::LinearFunction;
	Drive->SteeringInputRate.RiseRate = Of(TEXT("Rise"), Rise); Drive->SteeringInputRate.FallRate = Of(TEXT("Fall"), Fall);
	Drive->HandbrakeInputRate.RiseRate = 8.0f;
	Drive->EngineSetup.MaxTorque *= Of(TEXT("Power"), Power);
	for (FRichCurveKey& Key : Drive->SteeringSetup.SteeringCurve.GetRichCurve()->Keys) { Key.Value = FMath::Pow(Key.Value, Of(TEXT("Lock"), Lock)); }
	// A bigger wheel would make every gear longer: the last one evens it out.
	Drive->TransmissionSetup.FinalRatio *= (Front + Rear) / (Before + Behind);
	if (!Drives) { BakuArcade::Set(!FParse::Param(FCommandLine::Get(), TEXT("BakuEpicOnly"))); }
	Drives = Which;
	// The small ones pull less and end sooner than the sports car.
	static const TMap<int32, FVector2f> Strong = { { 3, { 0.85f, 0.95f } }, { 7, { 0.65f, 0.9f } }, { 5, { 0.65f, 0.85f } }, { 2, { 0.5f, 0.8f } }, { 1, { 0.45f, 0.75f } } };
	const FVector2f* Its = Strong.Find(Which);
	BakuArcade::Temper(Its ? Its->X : 1.0f, Its ? Its->Y : 1.0f);
	UE_LOG(LogBakuDrive, Log, TEXT("Driving: like Epic's car %d, %d settings, %.0f kg, %.0f Nm, %d gears"), Which, Set, Drive->Mass, Drive->EngineSetup.MaxTorque, Drive->TransmissionSetup.ForwardGearRatios.Num());
	return true;
}

void BakuEpicDrive::Change(ABakuDrivePawn* Car, int32 Which)
{
	if (!Drives || Which == Drives) { return; }
	USkeletalMeshComponent* Body = Car->GetMesh();
	const FVector Goes = Body->GetPhysicsLinearVelocity(), Turns = Body->GetPhysicsAngularVelocityInRadians();
	UChaosWheeledVehicleMovementComponent* Drive = Car->GetChaosVehicleMovement();
	if (!Put(Drive, Which)) { return; }
	// Not only the body anew: the gear box has to forget its gear as well, or the next car stands in neutral for ever (`tools/walk-test.zsh`).
	Drive->ResetVehicle();
	Body->SetPhysicsLinearVelocity(Goes); Body->SetPhysicsAngularVelocityInRadians(Turns);
}

int32 BakuEpicDrive::For(const FString& Kind)
{
	static const TMap<FString, int32> Like = {
		{ TEXT("SovietSaloon"), 2 }, { TEXT("SovietSaloonOld"), 2 }, { TEXT("SovietEstate"), 2 }, { TEXT("SmallSaloon"), 2 }, { TEXT("BudgetSaloon"), 2 }, { TEXT("WhiteTaxi"), 2 },
		{ TEXT("CityHatch"), 2 }, { TEXT("Hatchback"), 7 }, { TEXT("LondonTaxi"), 7 }, { TEXT("SmallCrossover"), 7 }, { TEXT("ModernSaloon"), 7 }, { TEXT("BigSaloon"), 3 }, { TEXT("ExecutiveSaloon"), 3 },
		{ TEXT("PoliceSaloon"), 3 }, { TEXT("Crossover"), 5 }, { TEXT("PoliceCrossover"), 5 }, { TEXT("SovietOffroader"), 5 }, { TEXT("Offroader"), 5 }, { TEXT("BigOffroader"), 5 }, { TEXT("Pickup"), 5 },
		{ TEXT("FamilyVan"), 1 }, { TEXT("Van"), 1 },
		{ TEXT("FirstSaloon"), 2 }, { TEXT("NarrowSaloon"), 2 }, { TEXT("BroadSaloon"), 2 }, { TEXT("CrownSaloon"), 2 }, { TEXT("RearMini"), 2 }, { TEXT("CanvasFour"), 5 }, { TEXT("ForwardVan"), 1 },
		{ TEXT("MidWedge"), Sports }, { TEXT("RearCoupe"), Sports }, { TEXT("GrandTourer"), Sports }, { TEXT("WingHyper"), Sports },
		{ TEXT("Roadster"), 3 }, { TEXT("SportSaloon"), 3 }, { TEXT("HotHatch"), 7 }, { TEXT("SportUtility"), 5 } };
	const int32* Found = Like.Find(Kind);
	// `-BakuEpic=3` and the like: another one for the own car, for the robots.
	static const int32 Own = [] { int32 Which = Sports; FParse::Value(FCommandLine::Get(), TEXT("BakuEpic="), Which); return Which; }();
	return Found ? *Found : Own;
}

void BakuEpicDrive::Next(ABakuDrivePawn* Car)
{
	if (!Drives) { Car->GetHelp()->Tell(TEXT("Only one way to drive in this copy of the game")); return; }
	BakuArcade::Set(!BakuArcade::On());
	Car->GetHelp()->Tell(BakuArcade::On() ? TEXT("Driving 1: the new one") : TEXT("Driving 2: the one before"));
}
