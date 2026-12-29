#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "BakuPeople.h"
#include "BakuWalker.generated.h"

class ABakuDrivePawn;
class UCameraComponent;
class USpringArmComponent;

/**
 *  The player on foot, out of the car. W A S D walk, Shift runs, Space jumps, the mouse looks, F gets into the nearest car that stands without a driver.
 *  How he walks, runs, turns, stops and lands is Epic's own (the blueprint SandboxCharacter_CMC of the Game Animation Sample, which tools/walking.zsh hangs under this class): then Epic's
 *  blueprint moves him and holds the camera, and what stands here is only the city: the car door, the way back, the water. That pack is not in the open source part. Without it he walks by the
 *  code below, with a body from /Game/People, and without that one he is a shadow with no body, and everything still works.
 */
UCLASS()
class ABakuWalker : public ACharacter
{
	GENERATED_BODY()

public:

	ABakuWalker();

	virtual void BeginPlay() override;
	virtual void Tick(float Delta) override;
	virtual void SetupPlayerInputComponent(class UInputComponent* Keys) override;
	virtual void PawnClientRestart() override;
	virtual void PossessedBy(AController* Hand) override;
	virtual void UnPossessed() override;

	/** The walker to put into the street: Epic's when it is there. */
	static UClass* Best();
	/** Epic's walker knows more than a thousand moves. They are fetched while the player drives, or the first F would stop the picture. Hold on to what comes back. */
	static TSharedPtr<struct FStreamableHandle> Fetch();

	/** The car he came out of, which holds all the parts of the game. */
	TWeakObjectPtr<ABakuDrivePawn> Car;

	/** Gets into the nearest car. False when none is near. */
	bool GetIn();
	bool WantsBike(double ToLast, double ToOther) const;
	/** Back to the door of his car; when he stands there already, out onto the next street. */
	void Back();
	/** For robots: walk that way (1 as fast as he can), and run. */
	void Walk(const FVector& Way, bool bFast) { Told = Way; bRuns = bFast; }

	/** Epic's blueprint moves him, not the code of this file. */
	bool IsEpics() const { return bEpic; }
	/** Is the body he shows really moved? One that gets no moves stands with its arms stretched out like a scarecrow. */
	bool ArmsHang() const;
	/** What his keys do, for the line on the screen. */
	const TCHAR* Keys() const;

	/** How fast the move is played that he makes now: 1 as it was made, 0.5 looks like slow motion. */
	float Pace() const { return Paces; }

private:

	void Ahead(float Value);
	void Aside(float Value);
	void Turn(float Aside, float Up);
	void StickAside(float Value);
	void StickUp(float Value);
	void MouseAside(float Value);
	void MouseUp(float Value);
	void Run() { bRuns = true; }
	void NoRun() { bRuns = false; }
	void Door() { GetIn(); }

	bool bEpic = false;
	/** One of the wishes in Epic's S_PlayerInputState: WantsToSprint, WantsToWalk, WantsToStrafe, WantsToAim. */
	void Wish(const TCHAR* What, bool bOn);
	/** Epic's keys go before those of the car, and leave with him. */
	void EpicsKeys(bool bOn);
	/** What is to be seen of him: his own body, that does what Epic's hidden figure does. */
	UPROPERTY() TObjectPtr<class USkeletalMeshComponent> Shown;

	UPROPERTY() TObjectPtr<USpringArmComponent> Arm;
	UPROPERTY() TObjectPtr<UCameraComponent> Eye;
	/** His figure, one of the people of the street; it reads its steps from a picture. */
	UPROPERTY() TObjectPtr<class UInstancedStaticMeshComponent> Figure;
	UBakuPeople::FGait Gait;
	float Paces = 1.0f;
	FVector Told = FVector::ZeroVector, Dry = FVector::ZeroVector;
	bool bRuns = false;
	float Asked = 0.0f, Trod = 0.0f;
};
