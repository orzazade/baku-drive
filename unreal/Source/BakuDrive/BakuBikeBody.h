#pragma once

#include "CoreMinimal.h"
#include "Components/SceneComponent.h"
#include "BakuBikeBody.generated.h"

class UPoseableMeshComponent;
class USkeletalMeshComponent;
class USpotLightComponent;
class UStaticMesh;
class UStaticMeshComponent;

/**
 *  What one sees of the motorcycle: the Voge with its moving parts (tools/bike-model.zsh brings it to /Game/Bike) and the rider on it. The places, hinges and ways of the parts are those of its
 *  parts.json. The rider is the player as he walks (/Game/Walking/Player), sat down by two-bone reaching: hands to the grips, feet to the pegs. When he falls Unreal's own physics takes him.
 *  Inside this component x is to the left, y to the front, z up, zero on the road between the wheels: so the model and the figure both come in.
 */
UCLASS()
class UBakuBikeBody : public USceneComponent
{
	GENERATED_BODY()

public:

	/** Everything that moves, as it is in this picture. Angles in radians, ways in metres. */
	struct FLook
	{
		double Steer = 0.0;					// bars, plus to the right
		double ForkIn = 0.0, ArmUp = 0.0;	// springs pressed: the fork along its own way, the arm by its angle
		double Rolls = 0.0;					// m it went since the last picture
		double Slips = 0.0;					// m more that the rear wheel turned
		double Gas = 0.0, Brake = 0.0, Clutch = 0.0;
		double Speed = 0.0, Lean = 0.0, Side = 0.0, Back = 0.0, Tuck = 0.0;
		bool bRider = false, bStand = false, bEyes = false;
		float Dark = 0.0f;
		int32 Gear = 1;
	};

	/** False: there is no model in this game, only a rider if there is one. */
	bool Make();
	bool HasModel() const { return !Parts.IsEmpty(); }
	bool HasRider() const { return Man != nullptr; }
	void Show(const FLook& Look, float Delta);
	/** Off he goes. False: this game has no bones for falling. */
	bool Throw(const FVector& Speed);
	/** Where he lies, on the ground or near it. */
	bool Lies(FVector& Where) const;
	/** He is on his feet again, or it stands again. */
	void Gather();

	/** For tests: how far hands and feet are from where they belong, cm. */
	double Off = 0.0;

private:

	UStaticMeshComponent* Part(const TCHAR* Name, USceneComponent* On, const FVector& Hinge, const FVector& OnsHinge);
	void Sit(const FLook& Look, float Delta);
	/** Turns a bone of the pose, and all that hangs on it, around itself. */
	void Turn(int32 Bone, const FQuat& By);
	void Spread(int32 From);
	int32 Bone(const TCHAR* Name) const;
	/** Upper bone and lower bone so that the end gets to `To`, the joint between them towards `Bulge`. */
	void Stretch(int32 Upper, int32 Lower, int32 End, const FVector& To, const FVector& Bulge);

	UPROPERTY() TMap<FName, TObjectPtr<UStaticMeshComponent>> Parts;
	UPROPERTY() TObjectPtr<UPoseableMeshComponent> Man;
	UPROPERTY() TObjectPtr<USkeletalMeshComponent> Doll;
	UPROPERTY() TArray<TObjectPtr<USpotLightComponent>> Beams;

	/** The numbers on its own screen, speed and gear, over those of the picture. */
	UPROPERTY() TObjectPtr<class UTextRenderComponent> Digits[2];
	int32 Shown[2] = { -1, -1 };

	TArray<FTransform> Own, All;	// the pose: every bone against its parent, and against the figure
	TArray<int32> Up;
	double FrontRound = 0.0, RearRound = 0.0, Stand = 1.0, Foot = 0.0, Squeezed = 0.0;
};
