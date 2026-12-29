#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuRuns.generated.h"

/**
 *  His father's ways through the city, and his times on them. At the start of each his white old car stands and waits; whoever drives past it is on the way, without a menu. The car drives ahead
 *  as it did then, touches nobody, and shows how the bends go. Once the father is beaten, the player's own best drive goes ahead instead.
 *  The ways come from City/Data/runs.json (tools/runs.py). Times and own drives are kept in Saved/Runs. Off in tests and films; -BakuRuns switches it on there, -BakuRuns=<file> reads other ways.
 */
UCLASS()
class UBakuRuns : public UActorComponent
{
	GENERATED_BODY()

public:

	enum EState { Free, Waits, Drives, Ended };

	struct FRun
	{
		FString Id, Name, By;		// by: car, bike, foot or any
		bool bFree = false;			// against the metro: any way from the first point to the last
		TArray<FVector> Line;		// the way, cm, a point every few metres
		TArray<double> Along;		// how far along it each point is, cm
		TArray<float> When;			// when the father was there, s
		TArray<float> Most;			// how fast one may be there and still get through what comes, m/s
		float Dad = 0.0f, Best = 0.0f;	// their times; 0: none yet
		TArray<FTransform> Mine;	// the player's best drive, ten a second
		TArray<float> MyWhen;		// when the player was there on it
	};

	UBakuRuns();

	static bool Wanted();
	/** Where the best drive of a way is kept. */
	static FString Kept(const FString& Id);

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

	/** R after the end of a way, for some seconds: back to its start. True when it was for that. */
	bool Again();

	EState State() const { return Does; }
	const TArray<FRun>& All() const { return Runs; }
	float Clock() const { return Time; }
	/** s before (minus) or behind the one ahead. */
	float Behind() const { return Gap; }
	/** Metres of the way that are done. */
	double Done() const { return Reached / 100.0; }

private:

	bool Read();
	void Load(FRun& Run) const;
	void Save(const FRun& Run) const;
	/** The father's times: as fast as the bends allow, then made longer or shorter until the whole is his time. */
	static void Pace(FRun& Run);
	FTransform DadAt(const FRun& Run, float When) const;
	/** How far along the way this place is, looked for near where the player was before. `Off`: how far beside it, cm. */
	double Find(const FRun& Run, const FVector& At, double Near, double& Off, bool bAll) const;
	/** The same, and anywhere on the way once he is further beside it than `Wide`; `Near` while he is. */
	double Follow(const FRun& Run, const FVector& At, double Near, double& Off) const;
	/** Further beside the way than this is off it, cm. */
	static double Wide(const FRun& Run);
	static float TimeAt(const FRun& Run, const TArray<float>& When, double Where);
	/** On what the player has to be for it. */
	bool Fits(const FRun& Run) const;
	void Begin(int32 Which);
	/** The line on the round map. */
	void Draw(int32 Which);
	void End(bool bThere);
	/** The marks on the road ahead: arrows along the way, and red bars across it where he is too fast for what comes. */
	void Marks(int32 Which, double From, float Speed);
	/** The two flags at the end of the way. */
	void Flags(bool bShow);
	void Put(const FTransform& Place, const FVector& Eye, const FVector& Player);
	/** Where the father's car is: beside the street, ahead of the start, and from there into the way. */
	FTransform Leads(const FRun& Run, float When) const;
	void Say(const FString& Big, const FString& Small, const FLinearColor& Paint, float Long);
	static FString Said(float Seconds);

	TArray<FRun> Runs;
	int32 On = INDEX_NONE, Drawn = INDEX_NONE;
	EState Does = Free;
	float Time = 0.0f, Gap = 0.0f, Lost = 0.0f, Shown = 0.0f, Since = 0.0f;
	double Reached = 0.0, Before = 0.0, Closest = 0.0;
	TArray<FTransform> Now;		// this drive
	TArray<float> Passed;		// when the player was at each point of the line, this drive

	bool bFlags = false;

	/** One mark: which one of the way it is, where, and what it shows. */
	struct FMark { int32 Way = INDEX_NONE, Number = INDEX_NONE, Shows = 0; FVector At = FVector::ZeroVector; FQuat Looks = FQuat::Identity; };
	TArray<FMark> Marked;
	UPROPERTY(Transient) TObjectPtr<class UInstancedStaticMeshComponent> Strokes;

	UPROPERTY(Transient) TObjectPtr<class UStaticMeshComponent> Ghost;
	/** Pole and cloth on the left, pole and cloth on the right. */
	UPROPERTY(Transient) TArray<TObjectPtr<class UStaticMeshComponent>> Finish;
	TSharedPtr<class SWidget> Box;
	TSharedPtr<class STextBlock> Large, Small_;
};
