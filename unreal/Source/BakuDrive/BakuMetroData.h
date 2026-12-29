#pragma once

#include "CoreMinimal.h"

/**
 *  All of the metro as tools/metro.zsh wrote it, in Unreal's axes and centimetres: stations with what stands in them, tunnels, the ways of the trains and their timetable.
 *  Read once, away from the picture. Nothing in here changes.
 */
struct FBakuMetroData
{
	struct FLamp { FVector At; float Lumen = 0.0f, Warm = 4000.0f; };
	struct FPiece { FName What; FTransform Where; };
	struct FSpot { FVector At; double Yaw = 0.0; };
	struct FDoor { FString Name; FTransform Where; double Width = 0.0; };
	/** A flight of moving steps: the way one step makes from end to end, in the axes of the station. */
	struct FStairs { FName Step; TArray<FVector> Path; double Every = 40.5, Speed = 75.0, Across = 0.0; int32 Runs = 0; };
	struct FStation
	{
		FString Name, Line;
		FTransform Frame;	// x along the platform, zero at its beginning, on its floor
		double Length = 0.0, Half = 0.0;
		bool bOpen = false, bBuilt = false;
		TArray<FPiece> Pieces;
		TArray<FSpot> Waiting, Benches;
		TArray<FDoor> Doors;
		TArray<FStairs> Stairs;
		FVector Middle() const { return Frame.TransformPosition(FVector(Length / 2.0, 0.0, 0.0)); }
		/** How far a point is from the platform. */
		double Far(const FVector& At) const { const FVector In = Frame.InverseTransformPosition(At); return FVector(FMath::Max3(-In.X, In.X - Length, 0.0), FMath::Max(FMath::Abs(In.Y) - Half - 200.0, 0.0), In.Z).Size(); }
	};
	/** Between the city and the hall of a station: where one stands in the city, the way one looks going in, and the door behind it. */
	struct FGate { int32 Station = 0, Door = 0; FVector At; double Yaw = 0.0; bool bSide = false; /** No street there: the map ends before it. */ bool bShut = false; /** In the street, for a city where the way under the street that leads to the station was not built. */ bool bSpare = false; /** How far its row of doors reaches to each side of the middle, cm. */ double Wide = 0.0; };
	/** Where one finds the way in from the street: the top of a stair, a house with doors, the steps of a station in the open. */
	struct FWayIn { int32 Station = 0; FVector At; enum EKind { Stairs, Doors, Steps } Kind = Stairs; };
	/** A post with the red M that has a better place than the map gave it: a driver sees it from there. */
	struct FSignMove { FVector From, To; };
	struct FWay
	{
		TArray<FVector> At;
		TArray<double> Far;	// metres
		FVector Spot(double Metres) const;
	};
	struct FStop { int32 Station = 0, Way = 0; double Arrive = 0.0, Open = 0.0, Shut = 0.0, Leave = 0.0, Move = 1.0; bool bLeft = true; };
	/** Where a train is: which way, metres to its nose, metres per second. */
	struct FWhen { int32 Way = 0; double Nose = 0.0, Speed = 0.0, Time = 0.0; };
	struct FService
	{
		FString Name;
		double Every = 0.0, First = 0.0, Loop = 0.0, Turn = 0.0, Tick = 0.5;
		int32 Trains = 0;
		FWay Ways[2];
		TArray<double> Places, Speeds;
		TArray<FStop> Stops;
		FWhen When(int32 Train, double Clock) const;
		/** The stop it stands at or goes to next. */
		int32 Next(double Time) const;
	};
	struct FLeaf { FTransform Shut; FVector Out, Slide; bool bRight = false; };
	struct FCar { TArray<FLeaf> Leaves; TArray<FTransform> Bogies, Wheels; TArray<FSpot> Sit, Stand; TArray<FLamp> Lamps; double Floor = 116.0; };

	/** Where car k of a train of five is when its nose is there; the first four look along the way there, the last one against it. */
	FTransform CarPlace(const FService& Of, int32 Way, double Nose, int32 Car) const;
	/** The open wall of car k at a stop, for a train on `Way`: +1 its own left. */
	static double Side(bool bLeft, int32 Way, int32 Car) { return bLeft == ((Car != Cars - 1) == (Way == 0)) ? 1.0 : -1.0; }
	const FCar& CarKind(int32 Car) const { return Car == 0 || Car == Cars - 1 ? Head : Middle; }
	static constexpr int32 Cars = 5;

	TArray<FStation> Stations;
	TArray<FService> Services;
	TArray<FGate> Gates;
	TArray<FWayIn> WaysIn;
	TArray<FSignMove> Signs;
	TMap<FName, TArray<FLamp>> Lamps;
	/** Tunnels and tracks by squares of the map: below the ground, and what one sees from the street. */
	TMap<FIntPoint, TArray<FPiece>> Under, Open;
	FCar Head, Middle;
	double NoseToMiddle = 5063.3;

	static constexpr double Square = 20000.0;
	static FIntPoint SquareOf(const FVector& At) { return FIntPoint(FMath::FloorToInt32(At.X / Square), FMath::FloorToInt32(At.Y / Square)); }
	/** The station and the track in the open air are part of the game. All else is below and only there for who goes in. `-BakuMetroShut` turns them off. */
	static bool OpenAir();
	static TSharedPtr<FBakuMetroData> Read(const FString& File);
};
