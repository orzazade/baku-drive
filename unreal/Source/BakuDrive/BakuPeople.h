#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuPeople.generated.h"

class UInstancedStaticMeshComponent;

/**
 *  People on the pavements. Each of some dozen figures is one plain shape; how it walks and stands is written in a picture that its paint reads (tools/unreal_people.py), so
 *  a street full of them costs next to nothing. They follow the lines that tools/citygen laid along the pavements, over squares and through parks, stop now and then, stand together and talk, telephone,
 *  cross the street on its stripes when the light or the cars let them, and jump aside when a car comes at them: nobody is ever run over. Whoever had to jump shouts after it, and a crash makes everybody look.
 *  The figures come from Epic's City Sample and are not in the open source part. Without them the streets are empty and everything else works.
 */
UCLASS()
class UBakuPeople : public UActorComponent
{
	GENERATED_BODY()

public:

	/** What a figure can do. */
	enum EClip { Stands, WalksOn, Hurries, Waits, Runs, Chats, Tells, Calls, Sips, Scolds, ClipCount };	// Waits: looks at his telephone; Chats: stands and looks about; Tells: talks with his hands
	struct FClip { float First = 0.0f, Frames = 0.0f, Fps = 30.0f, Speed = 0.0f; };	// row of the picture, how many, how many a second, cm/s it covers
	/** `Hand`: for clips in which something can be held, three for each row: where it is, which way the fingers look, and from the little finger to the first. */
	struct FFigure { TObjectPtr<UStaticMesh> Shape; FClip Clips[ClipCount]; TArray<FVector3f> Hand[ClipCount]; bool bPlayer = false; };

	/** How a figure moves just now: goes softly from one clip into the next. */
	struct FGait
	{
		int32 Now = Stands, Was = Stands;
		float At = 0.0f, WasAt = 0.0f, Mix = 1.0f;	// seconds into both clips, and how much of the new one is there
		void Go(int32 Clip) { if (Clip != Now) { Was = Now; WasAt = At; Now = Clip; At = 0.0f; Mix = 0.0f; } }
		/** `Speed`: how fast it moves over the ground, cm/s; the feet keep up with it. */
		void Tick(const FFigure& Who, float Speed, float Delta);
		/** The four numbers its paint wants. */
		void Write(const FFigure& Who, float Pick, float (&Out)[4]) const;
	};

	UBakuPeople();

	virtual void BeginPlay() override;
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

	/** The player's own figure; none when there are no people in this copy of the game. */
	const FFigure* Player() const;
	const TArray<FFigure>& All() const { return Figures; }
	/** One figure, not yet attached or registered. */
	static UInstancedStaticMeshComponent* Draw(AActor* Of, const FFigure& Who, int32 Count);

	/** For tests: how many are there, how many jumped aside, the least gap between anybody and the car in cm, ms of the slowest picture. */
	int32 Count() const { return People.Num(); }
	int32 Dodged = 0;
	float Least = 1.0e6f, Slowest = 0.0f;
	FVector Place(int32 Which) const { return People[Which].At; }
	/** Everybody goes, and the street round the player is full again at once. */
	void Fill();
	/** One of the busiest walks, and where it leads. */
	bool Busy(int32 Which, FVector& At, FVector& Way) const;
	/** Somebody on the stripes of a crossing, for the cars: where he is, and which way he goes; nothing while he lets a car pass. */
	struct FOver { FVector At, Way; int32 Walk = INDEX_NONE; };
	const TArray<FOver>& OnTheStreet() const { return Street_; }
	/** For tests: how often somebody went over a street, how many stand together and talk, how many shouted after the car, how many looked at a crash. */
	int32 Crossed = 0, Shouted = 0, Looked = 0, Bangs = 0, InEarshot = 0, Outs = 0;
	int32 Talking() const { int32 Num = 0; for (const FPerson& One : People) { Num += One.bTalks; } return Num; }
	/** A crossing over a street with many people near it: its middle, the way along the street, and its number. */
	bool Stripes(int32 Which, FVector& At, FVector& Way, int32& Number) const;
	/** Something banged here: everybody near turns to it. */
	void Bang(const FVector& At);
	/** Somebody was put out of his car at `At`: he steps back towards `Away`, shouts after it and walks to the next pavement. Nobody, when there is no pavement near. */
	/** How many put out of their cars are still on the street. */
	int32 StillOut() const { return People.FilterByPredicate([](const FPerson& One) { return One.bOut; }).Num(); }
	bool PutOut(const FVector& At, const FVector& Away, bool bRoom);
	/** For a film: the one with this name stands here, on the ground below `At`, and does `Does`. Nobody of that name, or not here yet: false. */
	bool Pose(const FString& Name, const FVector& At, float Yaw, int32 Does);
	/** Somebody of the story, who goes and does what he is told from now on: his number, or none without the figures. */
	int32 Cast(const FString& Name, const FVector& At, float Yaw) { return Pose(Name, At, Yaw, Stands) ? Posed.Num() - 1 : INDEX_NONE; }
	/** `Speed`: how fast he moves over the ground, cm/s, for his feet. He turns softly when he stands. */
	void Direct(int32 Who, const FVector& At, float Yaw, int32 Does, float Speed);
	const TArray<TObjectPtr<UInstancedStaticMeshComponent>>& Shapes() const { return Drawn; }
	/** Somebody between two distances. */
	bool Near(const FVector& From, double Least, double Most, FVector& At) const;

	/** How many of them are within `Room` centimetres. */
	int32 Within(const FVector& At, double Room) const { int32 Num = 0; for (const FPerson& One : People) { Num += FVector::DistSquared(One.At, At) < Room * Room; } return Num; }

	friend class UBakuMetroCrowd;	// reads the figures where there is no car

private:

	struct FWalk { int32 First, Num; float Busy; int32 On[2]; };
	struct FPerson
	{
		int32 Figure = 0, Slot = 0;		// which shape, and which copy of it
		int32 Walk = 0;
		float S = 0.0f, Long = 0.0f;	// cm along its line, and how long that is
		int32 Way = 1;					// 1 towards the end of the line, -1 back
		float Speed = 130.0f, Rests = 0.0f, Next = 10.0f;	// cm/s; s it still stands; s until it stops again
		FVector2D Aside = FVector2D::ZeroVector, Leaps = FVector2D::ZeroVector;	// how far it is off its line, cm, and how fast it gets away, cm/s
		float Looks = 0.0f, Round = 0.0f;	// s until he looks ahead again, and s he still steps aside for a post: right +, left -
		float Fright = 0.0f, Yaw = 0.0f, Pick = 0.0f;
		int32 Does = Stands;			// what he does while he stands
		float Until = 0.0f;				// s until he does something else, or asks again whether he may cross
		float Faces = 0.0f;				// where he looks while he stands with others
		bool bTalks = false, bPair = false, bBag = false;	// stands with others; walks beside somebody; carries a bag
		float Scolds_ = 0.0f, Stares = 0.0f;	// s he still shouts after the car, and s he still looks at it
		int32 From = INDEX_NONE;		// he goes over a street: the end he came to it, 0 or 1
		bool bGoes = false;				// and is on his way, or still waits at the kerb
		bool bOut = false;				// put out of his car, still on the road
		int32 Over_ = INDEX_NONE;		// the crossing he came over last: he does not go back at once
		FVector At = FVector::ZeroVector;
		FGait Gait;
	};

	bool Read();
	FVector On(const FWalk& Walk, float S, FVector2D& Way) const;
	bool Add(bool bFirst);
	/** How many people belong round this spot: a street of shops is full, beside an empty road hardly anybody walks. */
	int32 Belong(const FVector& Here) const;
	/** Who stands for a film. */
	TArray<FPerson> Posed;
	int32 Wanted = 0;
	float Counts = 0.0f;			// s until it counts again
	/** Some of them round a middle beside the line, if there is room. */
	bool Talk(int32 Walk, float S, float Long, const FVector& At, const FVector2D& Way);
	/** Another figure and a free copy of it, not `But`. */
	bool Pick(int32& Figure, int32& Slot, int32 But = INDEX_NONE);
	float LongOf(int32 Walk, int32 To = MAX_int32) const;
	/** May he go over the street now? */
	bool May(const FPerson& One) const;
	void Hold(const FPerson& One, const FTransform& Stands_, int32 (&Used)[3]);
	void Remove(int32 Which);
	void Scare(FPerson& One, const FVector& Car, const FVector& Moves, const FTransform& Box, float Delta);

	TArray<FFigure> Figures;
	UPROPERTY() TArray<TObjectPtr<UStaticMesh>> Kept;
	UPROPERTY() TObjectPtr<AActor> Street;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Drawn;
	TArray<TArray<int32>> Spare;	// copies nobody uses, for each figure
	TArray<FWalk> Walks;
	TArray<FVector3f> Spots;
	TMap<FIntPoint, TArray<TPair<int32, int32>>> Squares;	// in squares of 50 m: walk, spot
	struct FDoor { int32 Walk = INDEX_NONE; float S = 0.0f; int32 Over = INDEX_NONE, End = 0; };	// where a walk passes the end of a crossing
	TMultiMap<int32, FDoor> Doors;	// by walk
	TArray<TPair<int32, float>> Ends;	// for each walk twice: where one steps back onto a pavement at the ends of a crossing
	TArray<FOver> Street_;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Things;	// telephones, cups, bags
	int32 Shown[3] = {};
	FVector Before = FVector::ZeroVector, Noise = FVector::ZeroVector;
	TArray<FPerson> People;
	bool bOn = false;
	uint32 Pictures = 0;
	FRandomStream Dice;
};
