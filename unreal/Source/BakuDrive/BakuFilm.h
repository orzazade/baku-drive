#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuCarSound.h"
#include "BakuFilm.generated.h"

class ABakuDrivePawn;
class FJsonObject;
class UStaticMesh;
class ABakuWalker;
class ACameraActor;

/**
 *  Films one shot, picture by picture, as slowly as good pictures need: -BakuFilm=<shot.json> -BakuFrames=<file or pipe>.
 *  Every picture goes there as plain numbers (red, green, blue, 16 bits each), for ffmpeg. It is the mean of many taken while the shutter is open:
 *  Unreal's own smear took the car for a thing that stands, and blurred it as much as the houses. -BakuVoice=<file> takes what the car sounds like in the same time, 16 bits, one channel.
 *  Time runs in even steps, so a shot looks the same however long the computer works on it. How a shot is written: tools/film/README.md.
 */
UCLASS()
class UBakuFilm : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuFilm();

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

private:

	/** Where the camera is at a moment, in seconds from the first picture. Places are metres; in the car's own frame forward, right, up. */
	struct FKey { float Time = 0.0f; FVector Eye = FVector::ZeroVector, To = FVector::ZeroVector; float Wide = 60.0f, Lean = 0.0f; };
	/** What the driver does from a moment on. */
	struct FHand { float Time = 0.0f, Steer = 0.0f, Gas = 0.0f, Brake = 0.0f; bool bHand = false; };

	void Finish(const FString& Problem);
	FKey At(float Time) const;
	void Drive(float Delta);
	/** The player on foot goes where the shot sends him. */
	void Lead();
	/** The hour of the day, for a shot that has one. */
	void Clock();
	void Place(float Delta);
	/** The other cars of the story, who stands about, what lies on the car, its lamps and its steam. */
	void ReadCast(const FJsonObject& Shot);
	void Play(float Delta);
	void Took(int32 Width, int32 Height, const TArray<FColor>& Pixels);

	TArray<FKey> Keys;
	TArray<FHand> Hands;
	/** A line on the ground the car follows, and how fast, in m/s. */
	TArray<FVector> Way;
	float Pace = 0.0f, Begin = 0.0f;
	/** [second, hour of the day] */
	TArray<FVector2D> Hours;
	/** Where the man on foot goes from a moment on; the first is where he stands when the shot begins. At `Door` he gets into the car. */
	struct FStep { float Time = 0.0f; FVector To = FVector::ZeroVector; bool bRuns = false; };
	TArray<FStep> Goes;
	float Door = -1.0f;
	/** Which car of the street he drives, by the name of its mesh, and which one of them; empty: his own. */
	FString Wears;
	float Model = 0.0f;
	/** Seconds he has stood where he should walk. */
	float Stuck = 0.0f;
	TWeakObjectPtr<ABakuWalker> Man;
	/** How much faster than life the city runs, [second, times]: 8 turns the lamps of the cars into lines of light, 0.25 lets a lamp post fall slowly. */
	TArray<FVector2D> Speeds;
	float Fast = 1.0f;
	FString Mode = TEXT("fly");
	float Seconds = 4.0f, Roll = 0.0f, Warm = 8.0f, Rate = 30.0f, Lag = 0.12f, Shake = 0.0f, Stop = 0.0f, Focus = 0.0f, Blur = 0.5f;
	/** Steps of time in one picture of the film, and in how many of them the shutter is open. */
	int32 Steps = 32, Open = 16, Seen = 0;
	TArray<uint32> Light;
	TArray<uint16> Row;
	double Owed = 0.0;
	/** Another car of the story. It drives along its own line: `Goes` says for a moment how many metres on (of the line, or of where the player's car is on it), how far to the right, and how many degrees across. */
	struct FActor
	{
		FString Wears; int32 Model = 0; bool bByCar = false; uint32 Who = 0;
		/** It stands there and nobody sits in it: no driver, no lamps of the brake. */
		bool bParked = false;
		TArray<FVector> Way; TArray<double> Far;
		TArray<TPair<float, FVector>> Goes;
		TArray<TArray<double>> Hurts;
		/** From this moment on it is thrown: metres a second ahead, right, up, and degrees a second it rolls, pitches and yaws. */
		TArray<double> Fling;
		/** `Lean`: it lies on its side from the start, by so many degrees. `Smokes`: how much steam comes out of its hood. */
		double S = 0.0, Yaw = 0.0; float Lean = 0.0f, Smokes = 0.0f, V = 0.0f, Roll = 0.0f, Pitch = 0.0f, Stops = 0.0f; bool bStands = false;
	};
	TArray<FActor> Actors;
	/** Somebody who stands there and looks at a place. */
	struct FFolk { FString Name; FVector At, Sees; int32 Does = 0; };
	TArray<FFolk> Folk;
	/** A thing on the player's car: metres ahead, right and up. */
	struct FProp { FString Mesh; FVector At; FRotator Turn; double Size = 1.0; };
	TArray<FProp> Props;
	/** What the player's car has been through before the shot: metres ahead, right, up, the way in, cm deep, how wide. */
	TArray<TArray<double>> Hurts;
	/** [second, how bright its headlights are], [second, how much steam comes out of its hood]. */
	TArray<FVector2D> Lamps, Steam;
	float Puff = 0.0f;
	bool bCast = false;

	UPROPERTY()
	TObjectPtr<ACameraActor> Camera;
	double Since = 0.0;
	bool bFlat = false;
	int32 Lines = 0;
	int32 Ticks = -1, Pictures = 0, Wanted = 0;
	FVector Body = FVector::ZeroVector;
	FQuat Stands = FQuat::Identity;
	bool bPlaced = false;
	FILE* Out = nullptr;
	FILE* Heard = nullptr;
	FBakuCarVoice Voice;
	FDelegateHandle Listens;
};
