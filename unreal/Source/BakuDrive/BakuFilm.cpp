#include "BakuFilm.h"
#include "BakuBikeBody.h"
#include "BakuBody.h"
#include "BakuDents.h"
#include "BakuDrive.h"
#include "BakuDrivePawn.h"
#include "BakuDriving.h"
#include "BakuNight.h"
#include "BakuPeople.h"
#include "BakuTraffic.h"
#include "BakuTyres.h"
#include "BakuWalker.h"
#include "Async/ParallelFor.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/DirectionalLight.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/SkyLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/WorldSettings.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformMisc.h"
#include "HAL/PlatformTime.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "UObject/UObjectIterator.h"
#include "UnrealClient.h"

namespace
{
	using FLists = TArray<TSharedPtr<FJsonValue>>;
	double Number(const FLists& List, int32 i, double Else = 0.0) { return List.IsValidIndex(i) ? List[i]->AsNumber() : Else; }
	/** A smooth line through four values that are not evenly apart in time. */
	/** The value at a moment, from a list of [second, value]. */
	double Between(const TArray<FVector2D>& List, double Time)
	{
		int32 i = 0;
		while (i + 2 < List.Num() && List[i + 1].X < Time) { i++; }
		return List.Num() < 2 ? List[0].Y : FMath::GetMappedRangeValueClamped(FVector2D(List[i].X, List[i + 1].X), FVector2D(List[i].Y, List[i + 1].Y), Time);
	}
	template <typename T> T Through(const T& A, const T& B, const T& C, const T& D, float Ta, float Tb, float Tc, float Td, float Time)
	{
		const float Long = FMath::Max(Tc - Tb, 0.001f), S = (Time - Tb) / Long, S2 = S * S, S3 = S2 * S;
		const T In = (C - A) * (Long / FMath::Max(Tc - Ta, 0.001f)), Go = (D - B) * (Long / FMath::Max(Td - Tb, 0.001f));
		return B * (2.0f * S3 - 3.0f * S2 + 1.0f) + In * (S3 - 2.0f * S2 + S) + C * (3.0f * S2 - 2.0f * S3) + Go * (S3 - S2);
	}
}

double UBakuFilm::SpeedOf(const TArray<FVector2D>& List, float Time) { return Between(List, Time); }

UBakuFilm::UBakuFilm()
{
	PrimaryComponentTick.bCanEverTick = true;
	// After the car has moved, before the picture is taken.
	PrimaryComponentTick.TickGroup = TG_PostPhysics;
}

void UBakuFilm::BeginPlay()
{
	Super::BeginPlay();
	FString File, Text;
	TSharedPtr<FJsonObject> Shot;
	FParse::Value(FCommandLine::Get(), TEXT("BakuFilm="), File);
	if (!FFileHelper::LoadFileToString(Text, *File) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Shot) || !Shot) { Finish(TEXT("cannot read the shot ") + File); return; }
	const auto Read = [](const TSharedPtr<FJsonObject>& From, const TCHAR* Name, float& Value) { double N; if (From->TryGetNumberField(FString(Name), N)) { Value = float(N); } };
	Read(Shot, TEXT("seconds"), Seconds); Read(Shot, TEXT("roll"), Roll); Read(Shot, TEXT("warm"), Warm); Read(Shot, TEXT("rate"), Rate); Read(Shot, TEXT("fast"), Fast);
	float Each = Steps; Read(Shot, TEXT("steps"), Each); Steps = FMath::Max(1, FMath::RoundToInt(Each));
	Wanted = FMath::RoundToInt(Seconds * Rate);

	const TSharedPtr<FJsonObject>* Part = nullptr;
	const FLists* List = nullptr;
	if (!Shot->TryGetObjectField(TEXT("camera"), Part) || !(*Part)->TryGetArrayField(TEXT("keys"), List)) { Finish(TEXT("the shot has no camera")); return; }
	(*Part)->TryGetStringField(TEXT("mode"), Mode);
	Read(*Part, TEXT("lag"), Lag); Read(*Part, TEXT("shake"), Shake); Read(*Part, TEXT("stop"), Stop); Read(*Part, TEXT("focus"), Focus); Read(*Part, TEXT("blur"), Blur);
	{ float Which = -1.0f; FString What; Read(*Part, TEXT("follows"), Which); Follows = int32(Which); if ((*Part)->TryGetStringField(TEXT("follows"), What)) { if (What == TEXT("train")) { Follows = Train_; } else if (What == TEXT("station")) { Follows = Station_; } } }
	for (const TSharedPtr<FJsonValue>& One : *List)
	{
		// [time, eye x y z, looks at x y z, degrees wide, lean]
		const FLists& N = One->AsArray();
		FKey& Key = Keys.AddDefaulted_GetRef();
		Key.Time = Number(N, 0); Key.Eye = FVector(Number(N, 1), Number(N, 2), Number(N, 3)); Key.To = FVector(Number(N, 4), Number(N, 5), Number(N, 6)); Key.Wide = Number(N, 7, 60.0); Key.Lean = Number(N, 8);
	}
	Open = FMath::Clamp(FMath::RoundToInt(Steps * Blur), 1, Steps);
	if (Keys.IsEmpty()) { Finish(TEXT("the camera has no places")); return; }

	if (Shot->TryGetObjectField(TEXT("car"), Part))
	{
		(*Part)->TryGetStringField(TEXT("wears"), Wears); Read(*Part, TEXT("model"), Model);
		Read(*Part, TEXT("begin"), Begin); Read(*Part, TEXT("speed"), Pace); Begin /= 3.6f; Pace /= 3.6f;
		if ((*Part)->TryGetArrayField(TEXT("way"), List)) { for (const TSharedPtr<FJsonValue>& One : *List) { const FLists& N = One->AsArray(); Way.Add(FVector(Number(N, 0) * 100.0, -Number(N, 1) * 100.0, 0.0)); } }
		// [time, steer, gas, brake, handbrake]
		if ((*Part)->TryGetArrayField(TEXT("hands"), List)) { for (const TSharedPtr<FJsonValue>& One : *List) { const FLists& N = One->AsArray(); Hands.Add({ float(Number(N, 0)), float(Number(N, 1)), float(Number(N, 2)), float(Number(N, 3)), Number(N, 4) > 0.5 }); } }
		bool bHide = false;
		if ((*Part)->TryGetBoolField(TEXT("hide"), bHide) && bHide) { GetOwner()->SetActorHiddenInGame(true); }
	}
	if (Shot->TryGetObjectField(TEXT("sun"), Part))
	{
		float Pitch = -33.0f, Yaw = -47.0f, Power = 11.5f, Kelvin = 6500.0f, Sky = 1.45f;
		Read(*Part, TEXT("pitch"), Pitch); Read(*Part, TEXT("yaw"), Yaw); Read(*Part, TEXT("power"), Power); Read(*Part, TEXT("kelvin"), Kelvin); Read(*Part, TEXT("sky"), Sky);
		for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It)
		{
			It->GetLightComponent()->SetWorldRotation(FRotator(Pitch, Yaw, 0.0));
			It->GetLightComponent()->SetIntensity(Power);
			It->GetLightComponent()->SetUseTemperature(Kelvin != 6500.0f);
			It->GetLightComponent()->SetTemperature(Kelvin);
		}
		for (TActorIterator<ASkyLight> It(GetWorld()); It; ++It) { It->GetLightComponent()->SetIntensity(Sky); }
	}
	if (Shot->TryGetObjectField(TEXT("settings"), Part))
	{
		for (const auto& One : (*Part)->Values)
		{
			IConsoleVariable* Setting = IConsoleManager::Get().FindConsoleVariable(*FString(One.Key));
			if (Setting) { Setting->Set(*One.Value->AsString(), ECVF_SetByConsole); } else { UE_LOG(LogBakuDrive, Warning, TEXT("BakuFilm: no setting %s"), *FString(One.Key)); }
		}
	}

	const auto Pairs = [&](const TCHAR* Name, TArray<FVector2D>& Into) { if (Shot->TryGetArrayField(FString(Name), List)) { for (const TSharedPtr<FJsonValue>& One : *List) { const FLists& N = One->AsArray(); Into.Add(FVector2D(Number(N, 0), Number(N, 1))); } } };
	Pairs(TEXT("clock"), Hours); Pairs(TEXT("speeds"), Speeds);
	if (!Speeds.IsEmpty()) { Fast = Speeds[0].Y; }
	// Slow motion takes smaller steps than the engine lets through.
	GetWorld()->GetWorldSettings()->MinUndilatedFrameTime = 0.00005f;
	if (Shot->TryGetObjectField(TEXT("man"), Part))
	{
		Read(*Part, TEXT("door"), Door);
		// [time, x, y, runs]
		if ((*Part)->TryGetArrayField(TEXT("goes"), List)) { for (const TSharedPtr<FJsonValue>& One : *List) { const FLists& N = One->AsArray(); Goes.Add({ float(Number(N, 0)), FVector(Number(N, 1) * 100.0, -Number(N, 2) * 100.0, 0.0), Number(N, 3) > 0.5 }); } }
	}

	ReadCast(*Shot);
	ReadMetro(*Shot);
	ReadGrow(*Shot);
	Shot->TryGetBoolField(TEXT("screen"), bScreen);
	if (Follows <= Train_ && !Metro.bOn) { Finish(TEXT("the camera follows the metro, but the shot has none")); return; }

	Camera = GetWorld()->SpawnActor<ACameraActor>();
	UCameraComponent* Eye = Camera->GetCameraComponent();
	Eye->bConstrainAspectRatio = false;
	FPostProcessSettings& Look = Eye->PostProcessSettings;
	Look.bOverride_MotionBlurAmount = true; Look.MotionBlurAmount = 0.0f;
	Look.bOverride_VignetteIntensity = true; Look.VignetteIntensity = 0.0f;
	FString Where;
	if (Shot->TryGetStringField(TEXT("look"), Where))
	{
		// Any of Unreal's settings for the picture, in its own words: "(bOverride_AutoExposureBias=True,AutoExposureBias=0.5)".
		const FStructProperty* Own = FindFProperty<FStructProperty>(UCameraComponent::StaticClass(), TEXT("PostProcessSettings"));
		if (!Own || !Own->ImportText_InContainer(*Where, Eye, Eye, PPF_None)) { Finish(TEXT("cannot read `look`")); return; }
	}
	if (Stop > 0.0f) { Look.bOverride_DepthOfFieldFstop = true; Look.DepthOfFieldFstop = Stop; Look.bOverride_DepthOfFieldSensorWidth = true; Look.DepthOfFieldSensorWidth = 36.0f; Look.bOverride_DepthOfFieldFocalDistance = true; Look.DepthOfFieldFocalDistance = 1000.0f; }

	if (FParse::Value(FCommandLine::Get(), TEXT("BakuFrames="), Where)) { Out = fopen(TCHAR_TO_UTF8(*Where), "wb"); }
	if (!Out) { Finish(TEXT("no place for the pictures: -BakuFrames=")); return; }
	if (FParse::Value(FCommandLine::Get(), TEXT("BakuVoice="), Where)) { Heard = fopen(TCHAR_TO_UTF8(*Where), "wb"); }
	Listens = UGameViewportClient::OnScreenshotCaptured().AddUObject(this, &UBakuFilm::Took);
	Since = FPlatformTime::Seconds();
	Place(0.0f);
}

void UBakuFilm::EndPlay(const EEndPlayReason::Type Reason)
{
	UGameViewportClient::OnScreenshotCaptured().Remove(Listens);
	if (Out) { fclose(Out); Out = nullptr; }
	if (Heard) { fclose(Heard); Heard = nullptr; }
	Super::EndPlay(Reason);
}

void UBakuFilm::Finish(const FString& Problem)
{
	for (const FActor& One : Actors)
	{
		if (One.Gaps.X < 0.0 || One.Gaps.Y > 0.0) { UE_LOG(LogBakuDrive, Display, TEXT("BakuFilm: the wheels of %s were at most %.0f cm in the street and %.0f cm over it"), *One.Wears, -One.Gaps.X, One.Gaps.Y); }
	}
	if (Problem.IsEmpty()) { UE_LOG(LogBakuDrive, Display, TEXT("BakuFilm OK: %d pictures"), Pictures); }
	else { UE_LOG(LogBakuDrive, Error, TEXT("BakuFilm FAILED: %s"), *Problem); }
	if (Out) { fclose(Out); Out = nullptr; }
	if (Heard) { fclose(Heard); Heard = nullptr; }
	SetComponentTickEnabled(false);
	FPlatformMisc::RequestExit(false);
}

UBakuFilm::FKey UBakuFilm::At(float Time) const
{
	if (Time <= Keys[0].Time || Keys.Num() == 1) { return Keys[0]; }
	if (Time >= Keys.Last().Time) { return Keys.Last(); }
	int32 i = 0;
	while (Keys[i + 1].Time < Time) { i++; }
	const FKey &B = Keys[i], &C = Keys[i + 1];
	// Before the first place and behind the last one the line goes on as it was: no slow start and no slow end, a cut is in the middle of a move.
	const auto On = [](const FKey& From, const FKey& Over) { FKey K; K.Time = 2.0f * From.Time - Over.Time; K.Eye = 2.0 * From.Eye - Over.Eye; K.To = 2.0 * From.To - Over.To; K.Wide = 2.0f * From.Wide - Over.Wide; K.Lean = 2.0f * From.Lean - Over.Lean; return K; };
	const FKey A = i > 0 ? Keys[i - 1] : On(B, C), D = i + 2 < Keys.Num() ? Keys[i + 2] : On(C, B);
	FKey Now;
	Now.Time = Time;
	Now.Eye = Through(A.Eye, B.Eye, C.Eye, D.Eye, A.Time, B.Time, C.Time, D.Time, Time);
	Now.To = Through(A.To, B.To, C.To, D.To, A.Time, B.Time, C.Time, D.Time, Time);
	Now.Wide = Through(A.Wide, B.Wide, C.Wide, D.Wide, A.Time, B.Time, C.Time, D.Time, Time);
	Now.Lean = Through(A.Lean, B.Lean, C.Lean, D.Lean, A.Time, B.Time, C.Time, D.Time, Time);
	return Now;
}

void UBakuFilm::Clock()
{
	UBakuNight* Night = Hours.IsEmpty() ? nullptr : GetWorld()->GetSubsystem<UBakuNight>();
	if (!Night) { return; }
	const double Time = Ticks < 0 ? Hours[0].X : Ticks / (Rate * Steps) - Roll;
	Night->Set(Between(Hours, Time));
}

void UBakuFilm::Lead()
{
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	if (Goes.IsEmpty()) { return; }
	ABakuWalker* Who = Man.Get();
	if (Ticks < 0)
	{
		// He gets out of the car like a player does, and is put where the shot begins.
		if (Who || FPlatformTime::Seconds() - Since < Warm * 0.4) { return; }
		Man = Who = Car->GetOut() ? Cast<ABakuWalker>(GetWorld()->GetFirstPlayerController()->GetPawn()) : nullptr;
		if (!Who) { Finish(TEXT("the man cannot get out of his car")); return; }
		const FVector To = Goes.Num() > 1 ? Goes[1].To - Goes[0].To : FVector::ForwardVector;
		FHitResult Ground;
		FCollisionQueryParams Rule(NAME_None, false, Who);
		Rule.AddIgnoredActor(Car);
		const FVector Above(Goes[0].To.X, Goes[0].To.Y, Who->GetActorLocation().Z + 250.0);
		if (!GetWorld()->LineTraceSingleByChannel(Ground, Above, Above - FVector(0.0, 0.0, 3000.0), ECC_Visibility, Rule)) { Finish(TEXT("no ground where the man shall stand")); return; }
		Who->SetActorLocationAndRotation(Ground.ImpactPoint + FVector(0.0, 0.0, Who->GetSimpleCollisionHalfHeight() + 3.0), FRotator(0.0, To.Rotation().Yaw, 0.0), false, nullptr, ETeleportType::TeleportPhysics);
		if (Who->GetController()) { Who->GetController()->SetControlRotation(FRotator(0.0, To.Rotation().Yaw, 0.0)); }
		return;
	}
	if (!Who) { return; }
	const float Time = Ticks / (Rate * Steps) - Roll;
	const FStep* Now = nullptr;
	for (int32 i = 1; i < Goes.Num(); i++) { if (Goes[i].Time <= Time) { Now = &Goes[i]; } }
	const FVector Left = Now ? (Now->To - Who->GetActorLocation()) * FVector(1.0, 1.0, 0.0) : FVector::ZeroVector;
	Who->Walk(Left.Size() > 35.0 ? Left.GetSafeNormal() : FVector::ZeroVector, Now && Now->bRuns);
	// Caught on a bench or a post he would walk on the spot through the whole shot.
	const bool bShould = Time > 0.0f && Left.Size() > 150.0;
	Stuck = bShould && Who->GetVelocity().Size2D() < 30.0 ? Stuck + 1.0f / (Rate * Steps) : 0.0f;
	if (Stuck > 1.0f) { Finish(TEXT("the man is stuck")); return; }
	if (Door >= 0.0f && Time >= Door)
	{
		Door = -1.0f;
		Who->Walk(FVector::ZeroVector, false);
		if (!Who->GetIn()) { Finish(TEXT("the man is too far from his car")); }
	}
}

void UBakuFilm::ReadCast(const FJsonObject& Shot)
{
	const FLists* List = nullptr;
	const auto Rows = [](const FJsonObject& From, const TCHAR* Name, TArray<TArray<double>>& Into)
	{
		const FLists* Those = nullptr;
		if (!From.TryGetArrayField(FString(Name), Those)) { return; }
		for (const TSharedPtr<FJsonValue>& One : *Those) { TArray<double>& Row_ = Into.AddDefaulted_GetRef(); for (const TSharedPtr<FJsonValue>& N : One->AsArray()) { Row_.Add(N->AsNumber()); } }
	};
	const auto Pairs = [&](const TCHAR* Name, TArray<FVector2D>& Into) { TArray<TArray<double>> All; Rows(Shot, Name, All); for (const TArray<double>& N : All) { if (N.Num() > 1) { Into.Add(FVector2D(N[0], N[1])); } } };
	Rows(Shot, TEXT("hurts"), Hurts); Pairs(TEXT("lamps"), Lamps); Pairs(TEXT("steam"), Steam);
	if (Shot.TryGetArrayField(TEXT("cast"), List))
	{
		for (const TSharedPtr<FJsonValue>& One : *List)
		{
			const FJsonObject& From = *One->AsObject();
			FActor& Actor = Actors.AddDefaulted_GetRef();
			Actor.Wears = From.GetStringField(TEXT("wears"));
			double N = 0.0; if (From.TryGetNumberField(TEXT("model"), N)) { Actor.Model = int32(N); }
			if (From.TryGetNumberField(TEXT("lean"), N)) { Actor.Lean = float(N); }
			if (From.TryGetNumberField(TEXT("smokes"), N)) { Actor.Smokes = float(N); }
			From.TryGetBoolField(TEXT("parked"), Actor.bParked); From.TryGetBoolField(TEXT("dark"), Actor.bDark);
			FString By; Actor.bByCar = From.TryGetStringField(TEXT("by"), By) && By == TEXT("car");
			TArray<TArray<double>> Line, Goes_;
			Rows(From, TEXT("way"), Line); Rows(From, TEXT("goes"), Goes_); Rows(From, TEXT("hurts"), Actor.Hurts);
			const auto Short = [](const TArray<TArray<double>>& Of, int32 Least) { return Of.ContainsByPredicate([Least](const TArray<double>& Row_) { return Row_.Num() < Least; }); };
			if (Short(Line, 3) || Short(Goes_, 2) || Short(Actor.Hurts, 6)) { Finish(TEXT("a row of numbers is too short in the story of ") + Actor.Wears); return; }
			for (const TArray<double>& P : Line)
			{
				const FVector At_(P[0] * 100.0, -P[1] * 100.0, P[2] * 100.0);
				Actor.Far.Add(Actor.Way.Num() ? Actor.Far.Last() + FVector::Dist2D(Actor.Way.Last(), At_) : 0.0);
				Actor.Way.Add(At_);
			}
			for (const TArray<double>& G : Goes_) { Actor.Goes.Emplace(float(G[0]), FVector(G[1] * 100.0, G.IsValidIndex(2) ? G[2] * 100.0 : 0.0, G.IsValidIndex(3) ? G[3] : 0.0)); }
			TArray<TArray<double>> Thrown; Rows(From, TEXT("fling"), Thrown);
			if (Thrown.Num() && Thrown[0].Num() != 7) { Finish(TEXT("fling wants seven numbers: ") + Actor.Wears); return; }
			if (Thrown.Num()) { Actor.Fling = Thrown[0]; }
			if (Actor.Way.Num() < 2 || Actor.Goes.IsEmpty()) { Finish(TEXT("a car of the story has no way: ") + Actor.Wears); return; }
		}
	}
	if (Shot.TryGetArrayField(TEXT("folk"), List))
	{
		for (const TSharedPtr<FJsonValue>& One : *List)
		{
			const FJsonObject& From = *One->AsObject();
			const FLists& A = From.GetArrayField(TEXT("at")), & B = From.GetArrayField(TEXT("sees"));
			FFolk& Who = Folk.AddDefaulted_GetRef();
			Who.Name = From.GetStringField(TEXT("name")); Who.Does = int32(From.GetNumberField(TEXT("does")));
			// In the metro: metres ahead, right and up from the middle of the wagon or the beginning of the platform.
			const double Right = From.TryGetStringField(TEXT("on"), Who.On) ? 100.0 : -100.0;
			Who.At = FVector(Number(A, 0) * 100.0, Number(A, 1) * Right, Number(A, 2) * 100.0);
			Who.Sees = FVector(Number(B, 0) * 100.0, Number(B, 1) * Right, 0.0);
			From.TryGetNumberField(TEXT("walks"), Who.Walks);
		}
	}
	if (Shot.TryGetArrayField(TEXT("props"), List))
	{
		for (const TSharedPtr<FJsonValue>& One : *List)
		{
			const FJsonObject& From = *One->AsObject();
			const FLists& A = From.GetArrayField(TEXT("at")), & B = From.GetArrayField(TEXT("turn"));
			Props.Add({ From.GetStringField(TEXT("mesh")), FVector(Number(A, 0), Number(A, 1), Number(A, 2)) * 100.0, FRotator(Number(B, 0), Number(B, 1), Number(B, 2)), From.GetNumberField(TEXT("size")) });
		}
	}
}

void UBakuFilm::Play(float Delta)
{
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	UBakuTraffic* Street = Car->GetTraffic();
	const float Time = Ticks < 0 ? -Roll : Ticks / (Rate * Steps) - Roll;
	if (Lamps.Num()) { if (UBakuNight* Night = GetWorld()->GetSubsystem<UBakuNight>()) { Night->Lamp = float(Between(Lamps, Time)); } }
	if (!bCast)
	{
		if (FPlatformTime::Seconds() - Since < Warm * 0.3) { return; }
		bCast = true;
		const FTransform Own = Car->GetMesh()->GetComponentTransform();
		for (const TArray<double>& H : Hurts)
		{
			Car->GetBody()->Dent(Own.TransformPosition(FVector(H[0], H[1], H[2]) * 100.0), Own.TransformVectorNoScale(FRotator(0.0, H[3], 0.0).Vector()), H[4], BakuDents::EWide(int32(H[5])));
		}
		for (const FProp& One : Props)
		{
			UStaticMesh* Shape = LoadObject<UStaticMesh>(nullptr, *One.Mesh);
			if (!Shape) { Finish(TEXT("no such thing: ") + One.Mesh); return; }
			UStaticMeshComponent* Thing = NewObject<UStaticMeshComponent>(Car);
			Thing->SetStaticMesh(Shape);
			Thing->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Thing->SetupAttachment(Car->GetMesh());
			Thing->SetRelativeTransform(FTransform(One.Turn, One.At, FVector(One.Size)));
			Thing->RegisterComponent();
		}
		for (FActor& One : Actors)
		{
			if (One.Wears == TEXT("Voge"))
			{
				UBakuBikeBody* It = NewObject<UBakuBikeBody>(Car);
				It->SetUsingAbsoluteLocation(true); It->SetUsingAbsoluteRotation(true); It->SetUsingAbsoluteScale(true);
				It->RegisterComponent();
				if (!It->Make()) { Finish(TEXT("the motorcycle is not in this game")); return; }
				One.Bike = It; One.Who = MAX_uint32;
				continue;
			}
			TArray<UBakuTraffic::FHurt> Marks;
			for (const TArray<double>& H : One.Hurts) { Marks.Add({ FVector(H[0], H[1], H[2]), float(H[3]), float(H[4]), int32(H[5]) }); }
			One.Who = Street ? Street->Cast(One.Wears, One.Model, Marks, !One.bParked, !One.bDark) : 0;
			if (!One.Who) { Finish(TEXT("no such car: ") + One.Wears); return; }
		}
	}
	// The figures may come a moment later than the city.
	for (int32 i = Folk.Num() - 1; i >= 0; i--)
	{
		if (!Folk[i].On.IsEmpty())
		{
			if (Metro.Service == INDEX_NONE || !Car->GetPeople()) { continue; }
			const FTransform On = Frame(Folk[i].On);
			const FVector Looks = On.TransformVector(Folk[i].Sees - Folk[i].At);
			Folk[i].Is = Car->GetPeople()->Cast(Folk[i].Name, On.TransformPosition(Folk[i].At), FMath::RadiansToDegrees(FMath::Atan2(Looks.Y, Looks.X)));
			if (Folk[i].Is != INDEX_NONE) { Metro.Riders.Add(Folk[i]); Folk.RemoveAt(i); }
			continue;
		}
		const FVector To = Folk[i].Sees - Folk[i].At;
		if (Folk[i].Walks > 0.0f)
		{
			if (!Car->GetPeople()) { continue; }
			Folk[i].Is = Car->GetPeople()->Cast(Folk[i].Name, Folk[i].At, FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X)));
			if (Folk[i].Is != INDEX_NONE) { Walkers.Add(Folk[i]); Folk.RemoveAt(i); }
			continue;
		}
		if (Car->GetPeople() && Car->GetPeople()->Pose(Folk[i].Name, Folk[i].At, FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X)), Folk[i].Does)) { Folk.RemoveAt(i); }
	}
	for (FFolk& One : Walkers)
	{
		const FVector Along = (One.Sees - One.At).GetSafeNormal2D();
		FVector Foot = One.At + Along * (One.Walks * 100.0 * Time);
		FHitResult Ground;
		FCollisionQueryParams Rule(NAME_None, false, GetOwner());
		// `At` keeps the height of the last step, so a long way up or down a hill does not lose the ground.
		if (GetWorld()->LineTraceSingleByChannel(Ground, Foot + FVector(0.0, 0.0, 150.0), Foot - FVector(0.0, 0.0, 600.0), ECC_Visibility, Rule)) { Foot.Z = One.At.Z = Ground.ImpactPoint.Z; }
		Car->GetPeople()->Direct(One.Is, Foot, FMath::RadiansToDegrees(FMath::Atan2(Along.Y, Along.X)), One.Walks > 1.9f ? UBakuPeople::Hurries : UBakuPeople::WalksOn, Ticks < 0 ? 0.0f : One.Walks * 100.0f);
	}
	if (Ticks >= 0 && Folk.Num()) { Finish(TEXT("nobody of this name, or all of them are walking about: ") + Folk[0].Name); return; }
	for (FActor& One : Actors)
	{
		if (!One.Who) { continue; }
		// Where the player's car is on this line.
		double Mine = 0.0;
		if (One.bByCar)
		{
			double Near = 1e18;
			const FVector Here = Car->GetActorLocation();
			for (int32 i = 0; i + 1 < One.Way.Num(); i++)
			{
				const FVector A(One.Way[i].X, One.Way[i].Y, 0.0), Leg(One.Way[i + 1].X - A.X, One.Way[i + 1].Y - A.Y, 0.0);
				const double Share = FMath::Clamp(FVector::DotProduct(FVector(Here.X, Here.Y, 0.0) - A, Leg) / FMath::Max(Leg.SizeSquared(), 1.0), 0.0, 1.0), Off = FVector::DistSquared2D(A + Leg * Share, Here);
				if (Off < Near) { Near = Off; Mine = One.Far[i] + Share * (One.Far[i + 1] - One.Far[i]); }
			}
		}
		int32 k = 0;
		while (k + 2 < One.Goes.Num() && One.Goes[k + 1].Key < Time) { k++; }
		const auto Knot = [&](int32 i) { return One.Goes[FMath::Clamp(i, 0, One.Goes.Num() - 1)]; };
		const FVector G = One.Goes.Num() < 2 ? One.Goes[0].Value
			: Through(Knot(k - 1).Value, Knot(k).Value, Knot(k + 1).Value, Knot(k + 2).Value, k ? Knot(k - 1).Key : Knot(k).Key - 1.0f, Knot(k).Key, Knot(k + 1).Key, k + 2 < One.Goes.Num() ? Knot(k + 2).Key : Knot(k + 1).Key + 1.0f, FMath::Clamp(Time, One.Goes[0].Key, One.Goes.Last().Key));
		const auto Spot = [&](double S)
		{
			int32 i = 0;
			while (i + 2 < One.Way.Num() && One.Far[i + 1] < S) { i++; }
			return FMath::Lerp(One.Way[i], One.Way[i + 1], (S - One.Far[i]) / FMath::Max(One.Far[i + 1] - One.Far[i], 1.0));
		};
		const double S = Mine + G.X;
		const FVector Leg = Spot(S + 250.0) - Spot(S - 250.0);
		const double Along = FMath::RadiansToDegrees(FMath::Atan2(Leg.Y, Leg.X)), Yaw = Along + G.Z;
		const FVector At_ = Spot(S) + FRotator(0.0, Along + 90.0, 0.0).Vector() * G.Y;
		float Steers = 0.0f;
		if (One.bStands && Delta > 0.0f)
		{
			const float V = float((S - One.S) / Delta) / 100.0f, Turns = float(FMath::FindDeltaAngleDegrees(One.Yaw, Yaw)) / Delta, Pulls = (V - One.V) / Delta;
			// A car's body rolls out of the bend, a few degrees. A bike leans into it, and Ride() says how far (in radians).
			if (!One.Bike.IsValid()) { One.Roll = FMath::FInterpTo(One.Roll, FMath::Clamp(-V * FMath::DegreesToRadians(Turns) * 0.45f, -5.0f, 5.0f), Delta, 5.0f); }
			One.Pitch = FMath::FInterpTo(One.Pitch, FMath::Clamp(Pulls * 0.28f, -3.5f, 2.5f), Delta, 5.0f);
			One.Stops = FMath::FInterpConstantTo(One.Stops, !One.bParked && (Pulls < -1.5f || FMath::Abs(V) < 0.2f) ? 1.0f : 0.0f, Delta, 9.0f);
			Steers = FMath::Clamp(FMath::Atan(2.8f * FMath::DegreesToRadians(Turns) / FMath::Max(FMath::Abs(V), 3.0f)) - FMath::DegreesToRadians(float(G.Z)) * 0.8f, -0.55f, 0.55f);
			One.V = V;
		}
		if (One.Bike.IsValid()) { Ride(One, At_, Yaw, Delta); One.S = S; One.Yaw = Yaw; One.bStands = true; continue; }
		One.S = S; One.Yaw = Yaw; One.bStands = true; One.Across = float(G.Z);
		One.Is = FTransform(FRotator(0.0, Yaw, 0.0), At_);
		if (One.Fling.Num() && Ticks >= 0 && Time >= One.Fling[0])
		{
			const FRotator Nose(0.0, Yaw, 0.0);
			// Degrees about its own axes: it rolls about the one ahead, pitches about the one to the right, yaws about the one that points up.
			Street->Fling(One.Who, Nose.RotateVector(FVector(One.Fling[1], One.Fling[2], One.Fling[3]) * 100.0), Nose.RotateVector(FVector(One.Fling[4], One.Fling[5], One.Fling[6])));
			One.Who = 0;
			continue;
		}
		// Hit by the player it belongs to the crash.
		FVector Foot = At_;
		if (!Street->Act(One.Who, At_, Yaw, One.Roll + One.Lean, One.Pitch, One.V, One.Stops, Steers, Ticks < 0 ? 0.0f : Delta, &Foot)) { One.Who = 0; UE_LOG(LogTemp, Display, TEXT("BakuFilm: %s was hit at %.2f s, its way ends there"), *One.Wears, Time); }
		if (!One.Who) { continue; }
		// A camera that follows it goes over the street too, not along the line of the map.
		One.Is.SetLocation(Foot);
		if (Ticks >= 0 && FMath::Abs(One.Roll + One.Lean) < 6.0f) { const FVector2D Now = Street->Over(One.Who); One.Gaps = FVector2D(FMath::Min(One.Gaps.X, Now.X), FMath::Max(One.Gaps.Y, Now.Y)); }
	}
	// A car that goes across its own way leaves smoke behind its rear wheels.
	if (Ticks >= 0 && (Slip -= Delta) <= 0.0f)
	{
		Slip = 0.03f;
		for (const FActor& One : Actors)
		{
			const float Hard = FMath::Clamp((FMath::Abs(One.Across) - 7.0f) / 20.0f, 0.0f, 1.0f) * FMath::Clamp(FMath::Abs(One.V) / 8.0f, 0.0f, 1.0f);
			if (Hard <= 0.0f || !One.Who) { continue; }
			for (const double Side : { -68.0, 68.0 }) { if (FMath::FRand() < 0.35f + 0.65f * Hard) { Car->GetTyres()->Burst(One.Is.TransformPosition(FVector(-125.0, Side, 8.0)), One.Is.GetRotation().RotateVector(FVector(-120.0, One.Across * -6.0, 40.0)), 1); } }
		}
	}
	if (Ticks >= 0 && (Puff -= Delta) <= 0.0f)
	{
		const double Much = Steam.Num() ? Between(Steam, Time) : 0.0;
		Puff = 0.09f;
		for (const FActor& One : Actors)
		{
			if (One.Smokes <= 0.0f || !One.Who) { continue; }
			const FVector Nose = Street->Where(One.Who, FVector(FMath::FRandRange(130.0, 200.0), FMath::FRandRange(-50.0, 50.0), 0.0));
			Car->GetTyres()->Burst(Nose + FVector(0.0, 0.0, 40.0), FVector(FMath::FRandRange(-30.0, 30.0), FMath::FRandRange(-30.0, 30.0), 150.0) * One.Smokes, 1);
		}
		if (Much > 0.0) { Car->GetTyres()->Burst(Car->GetMesh()->GetComponentTransform().TransformPosition(FVector(FMath::FRandRange(120.0, 175.0), FMath::FRandRange(-45.0, 45.0), 72.0)), FVector(FMath::FRandRange(-30.0, 30.0), FMath::FRandRange(-30.0, 30.0), 130.0) * Much, 1); }
	}
}

void UBakuFilm::Ride(FActor& One, const FVector& Spot, double Yaw, float Delta)
{
	// On the street as it is under each wheel. It leans as much as the bend asks at this speed, and the bars turn a little.
	const FVector Ahead = FRotator(0.0, Yaw, 0.0).Vector();
	FCollisionQueryParams Rule(NAME_None, false, GetOwner());
	double Low[2] = { Spot.Z, Spot.Z };
	for (int32 k = 0; k < 2; k++)
	{
		FHitResult Road;
		const FVector At_ = Spot + Ahead * (k ? 73.0 : -73.0);
		if (GetWorld()->LineTraceSingleByChannel(Road, At_ + FVector(0.0, 0.0, 150.0), At_ - FVector(0.0, 0.0, 250.0), ECC_WorldStatic, Rule) && Road.ImpactNormal.Z > 0.7) { Low[k] = Road.ImpactPoint.Z; }
	}
	const double Turned = One.bStands && Delta > 0.0f ? FMath::DegreesToRadians(FMath::FindDeltaAngleDegrees(One.Yaw, Yaw)) / Delta : 0.0;
	const float Asks = One.bParked ? FMath::DegreesToRadians(-8.0f) : float(FMath::Clamp(FMath::Atan(One.V * Turned / 9.81), -0.75, 0.75));
	One.Roll = One.bStands ? FMath::FInterpTo(One.Roll, Asks, Delta, 5.0f) : Asks;
	const FQuat Looks = FRotator(FMath::RadiansToDegrees(FMath::Atan2(Low[1] - Low[0], 146.0)), Yaw, FMath::RadiansToDegrees(One.Roll)).Quaternion();
	constexpr double Edge = 6.0;	// cm: it rolls over the round edge of the tyre
	const FVector Foot = FVector(Spot.X, Spot.Y, (Low[0] + Low[1]) * 0.5) + FRotator(0.0, Yaw, 0.0).RotateVector(FVector(0.0, -Edge * FMath::Sin(One.Roll), Edge * (1.0 - FMath::Cos(One.Roll))));
	One.Bike->SetWorldLocationAndRotation(Foot, Looks * FRotator(0.0, -90.0, 0.0).Quaternion());
	One.Is = FTransform(FRotator(FMath::RadiansToDegrees(FMath::Atan2(Low[1] - Low[0], 146.0)), Yaw, 0.0), FVector(Spot.X, Spot.Y, (Low[0] + Low[1]) * 0.5));
	UBakuBikeBody::FLook Look;
	Look.Speed = One.V; Look.Rolls = One.V * Delta; Look.Lean = One.Roll; Look.Steer = FMath::Clamp(1.46 * Turned / FMath::Max(double(FMath::Abs(One.V)), 3.0), -0.4, 0.4);
	Look.Gas = One.bParked ? 0.0 : 0.35; Look.Brake = One.Stops; Look.Gear = FMath::Clamp(1 + int32(One.V / 6.0f), 1, 6);
	Look.Side = FMath::Clamp(One.Roll * 0.1f, -0.06f, 0.06f); Look.Tuck = FMath::Clamp((One.V - 18.0f) / 20.0f, 0.0f, 0.6f);
	Look.bRider = !One.bParked; Look.bStand = One.bParked; Look.Dark = UBakuNight::In(GetWorld());
	One.Bike->Show(Look, Delta);
}

void UBakuFilm::Drive(float Delta)
{
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	if (Man.IsValid()) { return; }
	const float Time = Ticks / (Rate * Steps) - Roll;
	const FHand* Hand = nullptr;
	for (const FHand& One : Hands) { if (One.Time <= Time) { Hand = &One; } }
	if (Hand)
	{
		Car->DoSteering(Hand->Steer);
		if (Hand->Brake > 0.0f) { Car->DoBrake(Hand->Brake); } else { Car->DoThrottle(Hand->Gas); }
		Hand->bHand ? Car->DoHandbrakeStart() : Car->DoHandbrakeStop();
		return;
	}
	if (Way.Num() < 2) { return; }
	const FVector Here = Car->GetActorLocation(), Moves = Car->GetVelocity();
	const float Speed = Moves.Size2D() / 100.0f;
	// The nearest place on the line, and from there as far ahead as it drives in half a second and a bit.
	int32 Best = 0;
	double Near = 1e12, Share = 0.0;
	for (int32 i = 0; i + 1 < Way.Num(); i++)
	{
		const FVector A = Way[i], Leg = Way[i + 1] - A;
		const double S = FMath::Clamp(FVector::DotProduct(FVector(Here.X, Here.Y, 0.0) - A, Leg) / FMath::Max(Leg.SizeSquared(), 1.0), 0.0, 1.0), Off = FVector::DistSquared2D(A + Leg * S, Here);
		if (Off < Near) { Near = Off; Best = i; Share = S; }
	}
	const double Look = FMath::Clamp(Speed * 0.75f, 7.0f, 30.0f);
	double Left = Look * 100.0;
	FVector Goal = Way.Last();
	for (int32 i = Best; i + 1 < Way.Num(); i++)
	{
		const FVector A = i == Best ? FMath::Lerp(Way[i], Way[i + 1], Share) : Way[i];
		const double Long = FVector::Dist2D(A, Way[i + 1]);
		if (Long >= Left) { Goal = FMath::Lerp(A, Way[i + 1], Left / FMath::Max(Long, 1.0)); break; }
		Left -= Long;
	}
	const float Bend = FMath::DegreesToRadians(FMath::FindDeltaAngleDegrees(Car->GetActorRotation().Yaw, FMath::RadiansToDegrees(FMath::Atan2(Goal.Y - Here.Y, Goal.X - Here.X))));
	// The round bend that leads there, and the part of the car's own turn that makes it.
	Car->DoSteering(FMath::Clamp(2.0f * FMath::Sin(Bend) * FMath::Max(Speed, 1.0f) / float(Look) * 1.15f / FMath::Max(UBakuDriving::MostTurn(FMath::Max(Speed, 1.0f)), 0.1f), -1.0f, 1.0f));
	if (Speed > Pace + 1.5f) { Car->DoBrake(FMath::Clamp((Speed - Pace) / 8.0f, 0.0f, 1.0f)); } else { Car->DoThrottle(FMath::Clamp((Pace - Speed) / 3.0f + 0.35f, 0.0f, 1.0f)); }
}

void UBakuFilm::Place(float Delta)
{
	const ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	const float Time = Ticks < 0 ? -Roll : Ticks / (Rate * Steps) - Roll;
	const FKey Now = At(Time);
	const auto World = [](const FVector& M) { return FVector(M.X, -M.Y, M.Z) * 100.0; };
	// The car as a calm camera car sees it: it follows a moment late, and leans only a little.
	// The one it follows: the man while he is on foot, else the car.
	const ABakuWalker* Who = Man.Get();
	const bool bRails = Follows <= Train_;
	const FTransform Real = bRails ? Frame(Follows == Train_ ? TEXT("train") : TEXT("station")) : Actors.IsValidIndex(Follows) ? Actors[Follows].Is : Who ? FTransform(Who->GetActorRotation(), Who->GetActorLocation() - FVector(0.0, 0.0, Who->GetSimpleCollisionHalfHeight())) : Car->GetMesh()->GetComponentTransform();
	const FRotator R = Real.Rotator();
	// On rails it is held as fast as the wagon.
	const FQuat Level = bRails ? Real.GetRotation() : FRotator(FMath::Clamp(R.Pitch, -20.0, 20.0) * 0.7, R.Yaw, 0.0).Quaternion();
	const float Keep = bPlaced && Lag > 0.0f && !bRails ? FMath::Exp(-Delta / Lag) : 0.0f;
	Stands = FQuat::Slerp(Level, Stands, Keep);
	const FVector Rides = Real.GetLocation();
	// Up and down it follows late, along the road at once: a camera that falls behind and catches up looks like a fault.
	Body = FVector(Rides.X, Rides.Y, bPlaced ? FMath::Lerp(Rides.Z, Body.Z, Keep) : Rides.Z);
	bPlaced = true;
	const auto Own = [this](const FVector& M) { return Body + Stands.RotateVector(M * 100.0); };

	FVector Eye = Mode == TEXT("car") ? Own(Now.Eye) : World(Now.Eye);
	const FVector To = Mode == TEXT("fly") ? World(Now.To) : Own(Now.To);
	FRotator Looks = (To - Eye).Rotation();
	if (Shake > 0.0f)
	{
		// A hand that holds it, and the road in it when it rides along.
		const float T = Time + 100.0f, Hurry = Mode == TEXT("car") ? FMath::Clamp((Actors.IsValidIndex(Follows) ? FMath::Abs(Actors[Follows].V) / 30.0f : float(Car->GetVelocity().Size()) / 3000.0f), 0.0f, 1.3f) : 0.0f;
		const auto Hum = [T](float Pitch, float Off) { return FMath::PerlinNoise1D(T * Pitch + Off); };
		Looks += FRotator(Hum(0.9f, 3.1f) + 0.45f * Hum(2.7f, 9.7f) + 0.5f * Hurry * Hum(9.0f, 1.3f), Hum(0.8f, 17.7f) + 0.4f * Hum(2.3f, 27.1f) + 0.35f * Hurry * Hum(8.0f, 5.9f), 0.7f * Hum(0.6f, 41.3f)) * Shake;
		Eye += FVector(Hum(1.1f, 51.0f), Hum(1.0f, 61.0f), Hum(1.2f, 71.0f) + 0.6f * Hurry * Hum(10.0f, 81.0f)) * Shake * 3.0f;
	}
	if (Rumble > 0.005f)
	{
		// The ground shakes under what comes out of it.
		const float T = Time + 40.0f; const auto Hum = [T](float Pitch, float Off) { return FMath::PerlinNoise1D(T * Pitch + Off); };
		Looks += FRotator(Hum(13.0f, 2.0f), Hum(11.0f, 7.0f) * 0.7f, Hum(8.0f, 23.0f) * 0.5f) * Rumble * 0.8f;
	}
	Looks.Roll += Now.Lean;
	Camera->SetActorLocationAndRotation(Eye, Looks);
	UCameraComponent* Lens = Camera->GetCameraComponent();
	Lens->SetFieldOfView(Now.Wide);
	if (Stop > 0.0f) { Lens->PostProcessSettings.DepthOfFieldFocalDistance = Focus > 0.0f ? Focus * 100.0f : FVector::Dist(Eye, To); }
}

void UBakuFilm::TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta, TickType, Tick);
	ABakuDrivePawn* Car = CastChecked<ABakuDrivePawn>(GetOwner());
	APlayerController* Player = GetWorld()->GetFirstPlayerController();
	if (Player && Player->GetViewTarget() != Camera) { Player->SetViewTarget(Camera); }
	if (Ticks < 0)
	{
		Clock();
		if (bGrow && !bFound && FPlatformTime::Seconds() - Since > 2.0) { bFound = true; FindGrown(); Grow(-Roll); Since = FPlatformTime::Seconds() - 2.0; }
		if (!Wears.IsEmpty() && FPlatformTime::Seconds() - Since > Warm * 0.2)
		{
			const UBakuTraffic::FLook Look = Car->GetTraffic() ? Car->GetTraffic()->LookNamed(Wears, FMath::RoundToInt(Model)) : UBakuTraffic::FLook();
			if (Look.Kind == INDEX_NONE) { Finish(TEXT("no such car: ") + Wears); return; }
			Car->GetBody()->Wear(Look);
			Wears.Empty();
		}
		Lead();
		RunMetro(-Roll);
		Play(Delta);
		Place(Delta);
		// Streets, walls and shadows come in while nothing moves.
		if (!bFlat && FPlatformTime::Seconds() - Since > Warm * 0.5)
		{
			// The painted lines lie 3 cm above the road. Under a low sun that is a black edge next to each of them.
			bFlat = true;
			for (TObjectIterator<UStaticMeshComponent> One; One; ++One)
			{
				if (One->GetWorld() == GetWorld() && One->GetStaticMesh() && One->GetStaticMesh()->GetName().StartsWith(TEXT("lines_"))) { One->SetCastShadow(false); Lines++; }
			}
			UE_LOG(LogBakuDrive, Display, TEXT("BakuFilm: %d sheets of painted lines throw no shadow"), Lines);
		}
		if (FPlatformTime::Seconds() - Since < Warm) { return; }
		if (!IsMetroThere()) { if (FPlatformTime::Seconds() - Since > Warm + 60.0) { Finish(TEXT("the metro of the shot does not come")); } return; }
		// FApp's own fixed step is left out of a packed game. This one is in it, only not in the players' version.
		IConsoleVariable* Even = IConsoleManager::Get().FindConsoleVariable(TEXT("t.OverrideFPS"));
		if (!Even) { Finish(TEXT("this program cannot make time run evenly")); return; }
		Even->Set(Rate * Steps / Fast, ECVF_SetByConsole);
		if (Begin > 0.0f) { Car->GetMesh()->SetAllPhysicsLinearVelocity(Car->GetActorForwardVector() * Begin * 100.0); }
		Ticks = 0;
		return;
	}
	Ticks++;
	if (Ticks > 3 && FMath::Abs(Delta * Rate * Steps / Fast - 1.0f) > 0.01f) { Finish(FString::Printf(TEXT("time does not run evenly: %f s"), Delta)); return; }
	if (Speeds.Num() > 1)
	{
		Fast = Between(Speeds, Ticks / (Rate * Steps) - Roll);
		IConsoleManager::Get().FindConsoleVariable(TEXT("t.OverrideFPS"))->Set(Rate * Steps / Fast, ECVF_SetByConsole);
	}
	Clock();
	Lead();
	Drive(Delta);
	RunMetro(Ticks / (Rate * Steps) - Roll);
	Play(Delta);
	Place(Delta);
	if (Ticks % (Steps * 5) == 1 && Car->GetVelocity().Size() > 100.0)
	{
		const FVector Here = Car->GetActorLocation() / 100.0;
		UE_LOG(LogBakuDrive, Display, TEXT("BakuFilm: %.2f s at %.1f %.1f %.1f, looks %.0f, %.0f km/h, slide %.0f, wheel %.2f, gas %.1f"), Ticks / (Rate * Steps) - Roll, Here.X, -Here.Y, Here.Z, Car->GetActorRotation().Yaw, Car->GetVelocity().Size() * 0.036, Car->GetDriving()->Slide, Car->GetDriving()->SteerPressed(), Car->GetDriving()->GasPressed());
	}
	const int32 First = FMath::RoundToInt(Roll * Rate) * Steps;
	if (Ticks < First) { return; }
	if (Heard)
	{
		const UBakuDriving* Hand = Car->GetDriving();
		const float Speed = Car->GetVelocity().Size() / 100.0f, Across = Speed > 4.0f ? FMath::Clamp((FMath::Abs(Hand->Slide) - 7.0f) / 22.0f, 0.0f, 1.0f) : 0.0f;
		TArray<int16> Bit;
		Owed += double(FBakuCarVoice::Rate) / (Rate * Steps);
		const int32 Count = int32(Owed);
		Owed -= Count;
		Voice.Fill(Bit, Count, FMath::Clamp(Car->GetChaosVehicleMovement()->GetEngineRotationSpeed(), 900.0f, 7400.0f), Hand->GasPressed(), FMath::Max(Across, Hand->Drifting * 0.5f) * FMath::Clamp(Speed / 9.0f, 0.0f, 1.0f), Speed);
		fwrite(Bit.GetData(), sizeof(int16), Bit.Num(), Heard);
	}
	if (Pictures >= Wanted) { Finish(FString()); return; }
	// While the shutter is closed nothing is drawn, but for the last three steps: they give the first picture its sharpness.
	const int32 Phase = (Ticks - First) % Steps;
	// The city grows while the shutter is closed: nothing of it moves within a picture.
	if (bGrow && Phase == Steps - 3) { Grow((Pictures + 1) / Rate); }
	if (GEngine->GameViewport) { GEngine->GameViewport->bDisableWorldRendering = Phase >= Open && Phase < Steps - 3; }
	if (Phase < Open) { FScreenshotRequest::RequestScreenshot(bScreen); }
}

void UBakuFilm::Took(int32 Width, int32 Height, const TArray<FColor>& Pixels)
{
	if (!Out || Pictures >= Wanted) { return; }
	// Light is added up as light, not as the numbers of a screen.
	static TArray<uint32> Bright;
	static TArray<uint16> Shown;
	if (Bright.IsEmpty())
	{
		for (int32 i = 0; i < 256; i++) { const double V = i / 255.0; Bright.Add(uint32((V <= 0.04045 ? V / 12.92 : FMath::Pow((V + 0.055) / 1.055, 2.4)) * 65535.0 * 64.0 + 0.5)); }
		for (int32 i = 0; i < 65536; i++) { const double V = i / 65535.0; Shown.Add(uint16((V <= 0.0031308 ? V * 12.92 : 1.055 * FMath::Pow(V, 1.0 / 2.4) - 0.055) * 65535.0 + 0.5)); }
		UE_LOG(LogBakuDrive, Display, TEXT("BakuFilm: %d by %d, from %.1f s on"), Width, Height, FPlatformTime::Seconds() - Since);
	}
	if (Seen == 0) { Light.Init(0, Pixels.Num() * 3); }
	if (Light.Num() != Pixels.Num() * 3) { Finish(TEXT("the window changed its size")); return; }
	ParallelFor(Height, [&](int32 y)
	{
		const FColor* From = &Pixels[y * Width];
		uint32* To = &Light[y * Width * 3];
		for (int32 x = 0; x < Width; x++, To += 3) { To[0] += Bright[From[x].R]; To[1] += Bright[From[x].G]; To[2] += Bright[From[x].B]; }
	});
	if (++Seen < Open) { return; }
	Seen = 0;
	Row.SetNumUninitialized(Light.Num());
	const uint32 Share = uint32(Open) * 64;
	ParallelFor(Height, [&](int32 y)
	{
		const int32 From = y * Width * 3;
		for (int32 i = From; i < From + Width * 3; i++) { Row[i] = Shown[FMath::Min(Light[i] / Share, 65535u)]; }
	});
	if (fwrite(Row.GetData(), sizeof(uint16), Row.Num(), Out) != size_t(Row.Num())) { Finish(TEXT("nobody takes the pictures")); return; }
	Pictures++;
}
