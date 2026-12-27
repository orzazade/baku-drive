#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuSeat.generated.h"

/**
 *  The play seat: a tester who is a program plays the real game by single moves. tools/seat.zsh starts it with -BakuSeat=<folder>.
 *  It reads <folder>/move.txt, presses the keys a person has for at most ten seconds, writes pictures and <folder>/answer.txt, and then the game stands still.
 */
UCLASS()
class UBakuSeat : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuSeat();

	virtual void BeginPlay() override;
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

	/** Does a tester sit here? Then the game shows and hears everything as for a person, though nobody is at the computer. */
	static bool Taken();

private:

	struct FStep
	{
		TArray<FKey> Keys;
		TArray<TPair<FKey, float>> Sticks;			// as long as it lasts
		FVector2D Mouse = FVector2D::ZeroVector;	// pixels over the whole step
		float Long = 0.12f;
	};

	FString Read(const FString& Words);
	void Send(const FKey& Key, EInputEvent Event, float Much = 1.0f, float Delta = 0.0f);
	void Picture();
	void Answer(const FString& Words);
	void Stop(bool bStop);

	enum class EWhat { Wakes, Waits, Plays, Shows };
	EWhat What = EWhat::Wakes;
	TArray<FStep> Steps;
	int32 Now = 0, Turn = 0;
	float Clock = 0.0f, Whole = 0.0f, Played = 0.0f, Shot = 0.0f, Rests = 0.0f, Total = 0.0f;
	FString Folder;
	TArray<FString> Pictures;
};
