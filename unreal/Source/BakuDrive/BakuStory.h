#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuStory.generated.h"

/**
 *  The story of STORY.md, mark by mark. Now the first one: his father's map on the hood, Rena at the Maiden Tower, two men of Zaur in the lanes, a tin box in a wall, and out again.
 *  Nothing is forced: whoever drives away finds the mark on the round map later. Whoever is caught loses a minute and nothing else.
 *  It stays off in tests and films; -BakuStory switches it on there, and -BakuStory=<step> begins later in it. How far the player came is kept in Saved/BakuStory.txt.
 */
UCLASS()
class UBakuStory : public UActorComponent
{
	GENERATED_BODY()

public:

	/** Paper: the map lies on the hood. Tower: on the way there. Lanes: she has told where the box is. Out: he has it, and they are after him. Over: the first mark is done. */
	enum EStep { Paper, Tower, Lanes, Out, Over };
	/** Walks: his round. Wonders: he has seen something. Hunts: after the player. Returns: lost him. */
	enum EDoes { Walks, Wonders, Hunts, Returns };

	UBakuStory();

	static bool Wanted();

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

	/** F, on foot: true when it was for the story. */
	bool Use(const FVector& Here);
	/** What F does here for the story. Empty: nothing. */
	FString Offers(const FVector& Here) const;

	/** For tests. */
	int32 Step() const { return Now; }
	int32 Men() const { return Zaurs.Num(); }
	int32 ManDoes(int32 Which) const { return Zaurs[Which].Does; }
	FVector ManAt(int32 Which) const { return Zaurs[Which].At; }
	float ManSees(int32 Which) const { return Zaurs[Which].Sees; }
	FVector RenaAt() const { return Rena; }
	FVector BoxAt() const { return Tin; }
	int32 Caught = 0, Seen = 0, Lost = 0;

private:

	struct FMan
	{
		int32 Body = INDEX_NONE, Next = 1, Way = 1, Crumb = 0, Does = Walks;
		TArray<FVector> Round, Trail;		// his round, and where he ran, to find back
		FVector At = FVector::ZeroVector;
		float Yaw = 0.0f, Sees = 0.0f, Rests = 0.0f, Blind = 0.0f, Ran = 0.0f, Speed = 0.0f, Said = 0.0f;
		TSharedPtr<class STextBlock> Sign;
	};
	struct FLine { FString Who, Words; float Long; };
	/** s until the men miss the box. */
	float Alarm = 0.0f;

	void Go(int32 Step);
	/** Rena and the men, once the people of the street are there. */
	bool Call();
	void Say(const TCHAR* Who, const TCHAR* Words);
	void Show(int32 Sheet, float Long);
	void Think(FMan& Man, const FVector& Here, double Runs, float Delta);
	/** One step towards a place. True when he is there. */
	bool Toward(FMan& Man, const FVector& To, float Speed, float Delta);
	bool Sees(const FMan& Man, const FVector& Here) const;
	void Hunt(FMan& Man);
	void Catch();
	FVector Down(const FVector2D& Metres, double From) const;
	FVector Down(const FVector& At) const;

	int32 Now = Paper, Sheet_ = INDEX_NONE, RenaBody = INDEX_NONE;
	bool bReady = false, bSaid = false;
	float Clock = 0.0f, Dark = 0.0f, SheetLeft = 0.0f, LineLeft = 0.0f, Tries = 0.0f;
	FVector Rena = FVector::ZeroVector, Tin = FVector::ZeroVector, Back = FVector::ZeroVector;
	TArray<FMan> Zaurs;
	TArray<FVector> Steps;			// where the player walked, the last ones
	TArray<FLine> Lines;
	UPROPERTY(Transient) TObjectPtr<AActor> Box;

	TSharedPtr<class SOverlay> Screen;
	TSharedPtr<class SBakuSheet> Sheet;
	TSharedPtr<class SBorder> Words, Night;
	TSharedPtr<class STextBlock> Name, Line;
};
