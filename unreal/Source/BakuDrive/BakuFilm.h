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
		bool bParked = false, bDark = false;
		TArray<FVector> Way; TArray<double> Far;
		TArray<TPair<float, FVector>> Goes;
		TArray<TArray<double>> Hurts;
		/** From this moment on it is thrown: metres a second ahead, right, up, and degrees a second it rolls, pitches and yaws. */
		TArray<double> Fling;
		/** `Lean`: it lies on its side from the start, by so many degrees. `Smokes`: how much steam comes out of its hood. */
		double S = 0.0, Yaw = 0.0; float Across = 0.0f, Lean = 0.0f, Smokes = 0.0f, V = 0.0f, Roll = 0.0f, Pitch = 0.0f, Stops = 0.0f; bool bStands = false;
		/** `wears: "Voge"`: the motorcycle, with a rider on it unless it is parked. */
		TWeakObjectPtr<class UBakuBikeBody> Bike;
		/** Where it is just now, for a camera that follows it. */
		FTransform Is;
		/** How far its wheels were in the street and over it, cm, at the worst moment of the take. */
		FVector2D Gaps = FVector2D::ZeroVector;
	};
	TArray<FActor> Actors;
	/** Which one of them the camera follows (`follows` in `camera`), instead of the player's car. */
	int32 Follows = INDEX_NONE;
	/** Other numbers for `Follows`: a wagon of the metro, the platform it stops at. */
	static constexpr int32 Train_ = -10, Station_ = -11;
	void Ride(FActor& One, const FVector& Spot, double Yaw, float Delta);
	/** Somebody who stands there and looks at a place. */
	struct FFolk { FString Name; FVector At, Sees; int32 Does = 0; /** `train` or `station`: their places count from there. */ FString On; int32 Is = INDEX_NONE; /** Metres a second, straight on from `At` past `Sees`; at second 0 he is at `At`. */ float Walks = 0.0f; };
	TArray<FFolk> Folk, Walkers;
	/** The metro of the shot (BakuFilmMetro.cpp): the train from one station to another does something at second `At`. */
	struct FMetro
	{
		bool bOn = false, bUnder = true;
		FString From, To, Does = TEXT("stops");
		float At = 0.0f, Room = 0.0f;
		/** 0 is the one in front. `Crowd`: another number, other passengers. */
		int32 Wagon = 2, Crowd = 0, Service = INDEX_NONE, Station = INDEX_NONE;
		TArray<FVector2D> Dark;
		double Event = 0.0, Begins = 0.0, Ran = 0.0;
		TArray<FFolk> Riders;
	} Metro;
	void ReadMetro(const FJsonObject& Shot);
	bool FindTrain(const struct FBakuMetroData& All);
	void RunMetro(float Time);
	bool IsMetroThere() const;
	FTransform Frame(const FString& Of) const;
	double Lasts(float From, float To) const;
	double SpeedAt(float Time) const { return SpeedOf(Speeds, Time); }
	static double SpeedOf(const TArray<FVector2D>& List, float Time);
	/** A thing on the player's car: metres ahead, right and up. */
	struct FProp { FString Mesh; FVector At; FRotator Turn; double Size = 1.0; };
	TArray<FProp> Props;
	/** What the player's car has been through before the shot: metres ahead, right, up, the way in, cm deep, how wide. */
	TArray<TArray<double>> Hurts;
	/** [second, how bright its headlights are], [second, how much steam comes out of its hood]. */
	TArray<FVector2D> Lamps, Steam;
	float Puff = 0.0f, Slip = 0.0f;
	/** `screen`: with what the player reads on it: speed, map, street. */
	bool bScreen = false;
	bool bCast = false;

	/** `grow` in a shot (BakuFilmGrow.cpp): the city comes up out of the ground. When it begins, how long it takes, from how deep (cm). */
	struct FRise { double At = 0.0, Long = 1.0, Deep = 0.0; };
	/** A tile of the map or a famous building: what belongs to it and where that stands. `Down`: how deep it is just now. */
	struct FGrown
	{
		FString Name; FVector At = FVector::ZeroVector; FRise Rise; double Down = 0.0, Low = 0.0, Streets = 0.0;
		TArray<TPair<TWeakObjectPtr<class UStaticMeshComponent>, FVector>> Parts, Flat;
		TArray<TPair<TWeakObjectPtr<class UInstancedStaticMeshComponent>, TArray<int32>>> Many;
	};
	TMap<int32, FGrown> GrowTiles;
	TArray<FGrown> GrowMarks;
	TArray<TWeakObjectPtr<class UStaticMeshComponent>> GrowFars;
	double GrowFar = 0.0;
	TArray<FString> GrowDull;
	bool bGrow = false, bFound = false;
	void ReadGrow(const FJsonObject& Shot);
	void FindGrown();
	void Grow(float Time);
	/** Clouds of dust where something breaks the ground, and how much the camera shakes from it, 0 to 1. */
	struct FDust { FVector At = FVector::ZeroVector, Moves = FVector::ZeroVector; float Age = 1.0f, Life = 0.0f, Size = 1.0f, Turn = 0.0f, Seed = 0.0f, Thick = 0.0f; };
	static constexpr int32 MostDust = 900;
	TArray<FDust> DustPuffs;
	int32 NextDust = 0;
	float Rumble = 0.0f;
	TWeakObjectPtr<class UInstancedStaticMeshComponent> DustCloud;
	void Stir(const FGrown& G, double Speed);
	void Dust(float Delta);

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
