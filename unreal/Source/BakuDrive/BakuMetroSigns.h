#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "BakuMetroSigns.generated.h"

class ACharacter;

/**
 *  For tests: does one find the way into the metro from the street? For every way in, the red M must be there; from the lanes 75 to 105 m away that have a view of the stairs or doors
 *  nothing may hide it; and somebody who heads straight for it, and then for the way in beside it, must come to a gate that opens (what lies behind the gates is what `BakuMetroWays` looks at).
 *  -BakuMetroSigns -BakuReport=<file> [-BakuMetroFrom=<station>,<station>]
 */
UCLASS()
class UBakuMetroSigns : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:

	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float Delta) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UBakuMetroSigns, STATGROUP_Tickables); }

private:

	/** What was counted at one station. */
	struct FCount { int32 Ways = 0, Signs = 0, Views = 0, Clear = 0, Arrived = 0, Led = 0; TMap<FString, int32> Hides, Stops; /** The signs too few drivers see, a line each. */ TArray<FString> Dim; };
	bool FindSign(const FVector& Near, FVector& Middle) const;
	void Look(const FVector& Way, const FVector& Sign, FCount& Of);
	/** A place 18 m from the post from where the way to it is free of walls. */
	/** `Tries`: how many places to leave out, for one that led against something. */
	bool Begin(const FVector& Sign, FVector& Feet, int32 Tries) const;
	/** From here everywhere on foot, till he stands at a gate of this station that opens. */
	bool Leads(int32 Station, const FVector& Feet, FString& Stop) const;
	bool AtGate(int32 Station, const FVector& Feet) const;
	void Check(bool bFine, const FString& What);
	void Finish();
	FVector Feet() const;

	enum EStep { Begins, Goes, Looks, Walks };
	EStep Step = Begins;
	int32 Way = -1, Bad = 0;
	int32 Try = 0;
	float Clock = 0.0f, Whole = 0.0f;
	bool bDone = false;
	FVector Post = FVector::ZeroVector;
	TMap<int32, FCount> Counts;
	TArray<FString> Notes;
	TWeakObjectPtr<ACharacter> He;
};
