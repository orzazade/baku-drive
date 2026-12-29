#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Subsystems/WorldSubsystem.h"
#include "BakuMetroData.h"
#include "BakuMetro.generated.h"

class ABakuMetroTrain;
class UInstancedStaticMeshComponent;
class UPointLightComponent;
class UPostProcessComponent;
class UStaticMesh;
struct FStreamableHandle;

/** A station, or one square of the map with its tunnels: comes when somebody is near and goes again. */
UCLASS()
class ABakuMetroPlace : public AActor
{
	GENERATED_BODY()

public:

	ABakuMetroPlace();
	/** Fetches the shapes in the background and then stands there. */
	void Come(const TArray<FBakuMetroData::FPiece>& What, const FTransform& Where, const FBakuMetroData& All);
	bool IsThere() const { return bThere; }
	/** Puts up some more of it, until that moment: all at once would stop the picture. */
	void Grow(double Until);

	/** Its lamps, in the world. */
	TArray<FBakuMetroData::FLamp> Lamps;
	/** Lamps close together, as one light for whoever sees them from afar. */
	struct FBunch { FBakuMetroData::FLamp As; TArray<int32> Of; };
	TArray<FBunch> Bunches;
	void Bunch();
	int32 Station = -1;

	/** Steps that move. */
	void Stairs(const FBakuMetroData::FStation& Of, double Clock);
	/** The ticket gates near `Feet` open their leaf, the others shut it. */
	void Gates(const FVector& Feet, float Delta);

private:

	void Build();
	void Put(FName What, const TArray<FTransform>& Where);

	TArray<FBakuMetroData::FPiece> Pieces;
	TSharedPtr<FStreamableHandle> Fetched;
	/** What is fetched and has no place yet. */
	TArray<TPair<FName, TArray<FTransform>>> Coming;
	bool bFetched = false, bThere = false;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Steps;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Leaves;
	struct FLane { TArray<FTransform> Shut; TArray<float> Open; double Hinge = 0.0; };
	/** For each of `Leaves`. */
	TArray<FLane> Lanes;
};

/**
 *  The metro of the city: stations, tunnels and trains around whoever is near, everything else is only numbers. What is where: BakuMetroData. How a train looks and moves: BakuMetroTrain.
 */
UCLASS()
class UBakuMetro : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:

	static UBakuMetro* Of(const UObject* Who);
	/** A piece by its name, null when there is none. */
	static UStaticMesh* Shape(FName Name);
	/** Everything a list of pieces needs, to fetch it before. */
	static TArray<FSoftObjectPath> Paths(const TSet<FName>& Names);

	virtual void OnWorldBeginPlay(UWorld& World) override;
	virtual void Tick(float Delta) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UBakuMetro, STATGROUP_Tickables); }

	const TSharedPtr<const FBakuMetroData>& Data() const { return All; }
	/** The one clock of all trains, in seconds. */
	double Clock() const;
	/** For pictures and robots: make it this late. */
	void Set(double Clock);
	FVector Eye() const { return Sees; }
	/** How strong every lamp below burns, 0 to 1: for the film, when the current goes. */
	void Dim(float Now);
	float Dimmed() const { return Dims; }
	/** Is all there that belongs round the eye just now? */
	bool IsSettled() const;

	/** Is the player below the street, in a station or a train? */
	bool IsUnder() const { return bUnder; }
	void Under(bool bNow);
	/** Is this place inside the metro, so nobody takes it for the bottom of the sea? */
	static bool Holds(const UObject* Who, const FVector& At);
	ABakuMetroPlace* Station(int32 Which) const { const TObjectPtr<ABakuMetroPlace>* Found = Halls.Find(Which); return Found ? Found->Get() : nullptr; }
	ABakuMetroTrain* TrainAt(const FVector& At, int32* Car = nullptr) const;
	const TArray<TObjectPtr<ABakuMetroTrain>>& GetTrains() const { return Trains; }

protected:

	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override { return WorldType == EWorldType::Game || WorldType == EWorldType::PIE; }

private:

	void Around();
	/** From the city, as long as he is below. */
	void Apart();
	/** The posts with the red M that a house hides go to their better places; the map keeps them where they were. */
	void StepAside();
	void Drive();
	void Shine();
	void Look(float Delta);

	TSharedPtr<const FBakuMetroData> All;
	double Shift = 0.0;
	FVector Sees = FVector::ZeroVector;
	bool bUnder = false;
	float Wait = 0.0f;
	TSharedPtr<FStreamableHandle> Shared;
	UPROPERTY() TMap<int32, TObjectPtr<ABakuMetroPlace>> Halls;
	UPROPERTY() TMap<FIntPoint, TObjectPtr<ABakuMetroPlace>> Tunnels;
	UPROPERTY() TMap<FIntPoint, TObjectPtr<ABakuMetroPlace>> Outside;
	UPROPERTY() TArray<TObjectPtr<ABakuMetroTrain>> Trains;
	UPROPERTY() TObjectPtr<AActor> Lights;
	UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> Lamps;
	TArray<FVector> Held;
	float Burns = 1.0f, Dims = 1.0f;
	/** Turns down whatever has a glow of its own: lamps, screens, prints. */
	void Dull();
	UPROPERTY() TMap<TObjectPtr<class UMaterialInstanceDynamic>, float> Glows;

	// Pictures for the maker: -BakuMetroViews=<file> -BakuShots=<folder>
	TArray<FString> Views;
	int32 View = -1;
	float ViewTime = 0.0f;
	UPROPERTY() TObjectPtr<class ACameraActor> Camera;
};
