#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "BakuPhotographer.generated.h"

/**
 *  Takes a picture from every spot in a list and closes the game: start it with -BakuViews=<file> -BakuShots=<folder>.
 *  Each line of the file: name, eye x y z, point looked at x y z, in the map's metres (y is north).
 *  With -BakuTry=<file> it takes no pictures: it measures the speed at every spot, once as the game is and once for each line of that file ("name: setting value; setting value").
 */
UCLASS()
class UBakuPhotographer : public UActorComponent
{
	GENERATED_BODY()

public:

	UBakuPhotographer();

	virtual void BeginPlay() override;
	virtual void TickComponent(float Delta, ELevelTick TickType, FActorComponentTickFunction* Tick) override;

private:

	void Aim();
	int32 Hide(const FString& Names, bool bHide);
	void Measure(float Delta);

	struct FView { FString Name; FVector Eye; FVector To; float Wide = 80.0f; };
	TArray<FView> Views;

	UPROPERTY()
	TObjectPtr<class ACameraActor> Camera;

	FString Folder;
	int32 Now = 0;
	float Clock = 0.0f;
	bool bShot = false;

	struct FTry { FString Name; TArray<TPair<FString, FString>> Settings; };
	TArray<FTry> Tries;
	TArray<TPair<FString, FString>> Undo;
	FString Table;
	int32 Trying = 0;
	int32 Pictures = 0;
	double Chip = 0.0;
};
