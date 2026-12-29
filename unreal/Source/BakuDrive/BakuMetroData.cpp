#include "BakuMetroData.h"
#include "Algo/BinarySearch.h"
#include "BakuDrive.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Dom/JsonObject.h"
#include "Misc/FileHelper.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace
{
	using FList = TArray<TSharedPtr<FJsonValue>>;
	/** The lists are x, y left or north, z up in metres; Unreal's y runs the other way. */
	FVector Point(const FList& P, int32 At = 0) { return FVector(P[At]->AsNumber(), -P[At + 1]->AsNumber(), P[At + 2]->AsNumber()) * 100.0; }
	FVector Point(const TSharedPtr<FJsonObject>& O, const TCHAR* Name) { return Point(O->GetArrayField(Name)); }
	double Yaw(double Turn) { return FRotator::NormalizeAxis(-Turn); }
	double Bearing(double Turn) { return FRotator::NormalizeAxis(Turn - 90.0); }
	const FList& Each(const TSharedPtr<FJsonObject>& O, const TCHAR* Name) { static const FList None; const FList* Found = nullptr; return O->TryGetArrayField(Name, Found) ? *Found : None; }

	TArray<FBakuMetroData::FLamp> LampsOf(const TSharedPtr<FJsonObject>& Part)
	{
		TArray<FBakuMetroData::FLamp> All;
		for (const auto& L : Each(Part, TEXT("lights")))
		{
			const auto O = L->AsObject();
			// A lamp shines from in front of its glass, not out of the wall behind it.
			FVector Look = FVector::DownVector;
			const FList* Way = nullptr;
			if (O->TryGetArrayField(TEXT("look"), Way) && Way->Num() == 3) { Look = Point(*Way).GetSafeNormal(); }
			double Warm = 4000.0;
			O->TryGetNumberField(TEXT("warm"), Warm);
			All.Add({ Point(O, TEXT("at")) + Look * 22.0, static_cast<float>(O->GetNumberField(TEXT("lumen"))), static_cast<float>(Warm) });
		}
		return All;
	}
	FBakuMetroData::FCar CarOf(const TSharedPtr<FJsonObject>& O, const TSharedPtr<FJsonObject>& Part)
	{
		FBakuMetroData::FCar Car;
		for (const auto& V : Each(O, TEXT("doors")))
		{
			const auto D = V->AsObject();
			Car.Leaves.Add({ FTransform(FRotator(0.0, Yaw(D->GetNumberField(TEXT("turn"))), 0.0), Point(D, TEXT("at"))), Point(D, TEXT("out")), Point(D, TEXT("slide")), D->GetStringField(TEXT("piece")) == TEXT("DoorRight") });
		}
		for (const auto& V : Each(O, TEXT("bogies"))) { Car.Bogies.Add(FTransform(FRotator(0.0, Yaw(V->AsObject()->GetNumberField(TEXT("turn"))), 0.0), Point(V->AsObject(), TEXT("at")))); }
		for (const auto& V : Each(O, TEXT("wheels"))) { Car.Wheels.Add(FTransform(Point(V->AsObject(), TEXT("at")))); }
		for (const auto& V : Each(O, TEXT("sit"))) { Car.Sit.Add({ Point(V->AsObject(), TEXT("at")), Yaw(V->AsObject()->GetNumberField(TEXT("turn"))) }); }
		for (const auto& V : Each(O, TEXT("stand"))) { Car.Stand.Add({ Point(V->AsObject(), TEXT("at")), Yaw(V->AsObject()->GetNumberField(TEXT("turn"))) }); }
		Car.Lamps = LampsOf(Part);
		Car.Floor = O->GetNumberField(TEXT("floor")) * 100.0;
		return Car;
	}
}

FVector FBakuMetroData::FWay::Spot(double Metres) const
{
	const int32 K = FMath::Clamp(Algo::UpperBound(Far, Metres), 1, Far.Num() - 1);
	return FMath::Lerp(At[K - 1], At[K], (Metres - Far[K - 1]) / FMath::Max(Far[K] - Far[K - 1], 1.0e-6));
}

FTransform FBakuMetroData::CarPlace(const FService& Of, int32 Way, double Nose, int32 Car) const
{
	// 20.04 m from car to car, 6.3 m from the middle of a car to each bogie: a car lies on its two bogies.
	const double S = Nose - NoseToMiddle / 100.0 + (Cars / 2 - Car) * 20.04 * (Way == 0 ? 1.0 : -1.0);
	const FVector Ahead = Of.Ways[Way].Spot(S + 6.3), Behind = Of.Ways[Way].Spot(S - 6.3);
	const FRotator Look = ((Car != Cars - 1) == (Way == 0) ? Ahead - Behind : Behind - Ahead).Rotation();
	return FTransform(FRotator(Look.Pitch, Look.Yaw, 0.0), (Ahead + Behind) / 2.0);
}

FBakuMetroData::FWhen FBakuMetroData::FService::When(int32 Train, double Clock) const
{
	FWhen Out;
	double T = FMath::Fmod(Clock - First - Train * Every, Loop);
	if (T < 0.0) { T += Loop; }
	const int32 I = FMath::Min(static_cast<int32>(T / Tick), Places.Num() - 1), J = (I + 1) % Places.Num();
	const double U = T / Tick - I, U2 = U * U, U3 = U2 * U;
	Out.Way = T >= Turn ? 1 : 0;
	Out.Time = T;
	Out.Nose = Places[I];
	// Where it turns back the next number belongs to the other way. It stands then.
	if (FMath::Abs(Places[I] - Places[J]) > 20.0) { return Out; }
	Out.Nose = Places[I] * (2.0 * U3 - 3.0 * U2 + 1.0) + Speeds[I] * Tick * (U3 - 2.0 * U2 + U) + Places[J] * (3.0 * U2 - 2.0 * U3) + Speeds[J] * Tick * (U3 - U2);
	Out.Speed = FMath::Lerp(Speeds[I], Speeds[J], U);
	return Out;
}

int32 FBakuMetroData::FService::Next(double Time) const
{
	for (int32 i = 0; i < Stops.Num(); i++) { if (Time < Stops[i].Leave) { return i; } }
	return 0;
}

bool FBakuMetroData::OpenAir() { static const bool bOn = !FParse::Param(FCommandLine::Get(), TEXT("BakuMetroShut")); return bOn; }

TSharedPtr<FBakuMetroData> FBakuMetroData::Read(const FString& File)
{
	FString Text;
	TSharedPtr<FJsonObject> All;
	if (!FFileHelper::LoadFileToString(Text, *File) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), All) || !All.IsValid()) { return nullptr; }
	TSharedPtr<FBakuMetroData> Out = MakeShared<FBakuMetroData>();
	const double Rail = All->GetNumberField(TEXT("rail_under_platform")) * 100.0;
	const auto Parts = All->GetObjectField(TEXT("parts"));
	for (const auto& P : Parts->Values) { TArray<FLamp> L = LampsOf(P.Value->AsObject()); if (L.Num()) { Out->Lamps.Add(FName(*FString(P.Key)), MoveTemp(L)); } }
	for (const auto& V : Each(All, TEXT("stations")))
	{
		const auto O = V->AsObject();
		FStation S;
		S.Name = O->GetStringField(TEXT("name"));
		S.Line = O->GetStringField(TEXT("line"));
		S.Frame = FTransform(FRotator(0.0, Bearing(O->GetNumberField(TEXT("turn"))), 0.0), Point(O, TEXT("at")));
		S.Length = O->GetNumberField(TEXT("length")) * 100.0;
		S.Half = O->GetNumberField(TEXT("half")) * 100.0;
		S.bOpen = O->GetBoolField(TEXT("open"));
		S.bBuilt = O->HasTypedField<EJson::String>(TEXT("built"));
		const auto In = O->GetObjectField(TEXT("inside"));
		for (const auto& P : Each(In, TEXT("pieces"))) { const FList& L = P->AsArray(); S.Pieces.Add({ FName(*L[0]->AsString()), FTransform(FRotator(0.0, Yaw(L[4]->AsNumber()), 0.0), Point(L, 1)) }); }
		for (const auto& P : Each(In, TEXT("waiting"))) { S.Waiting.Add({ Point(P->AsObject(), TEXT("at")), Yaw(P->AsObject()->GetNumberField(TEXT("turn"))) }); }
		for (const auto& P : Each(In, TEXT("benches"))) { S.Benches.Add({ Point(P->AsObject(), TEXT("at")), Yaw(P->AsObject()->GetNumberField(TEXT("turn"))) }); }
		for (const auto& P : Each(In, TEXT("doors")))
		{
			const auto D = P->AsObject();
			S.Doors.Add({ D->GetStringField(TEXT("name")), FTransform(FRotator(0.0, Yaw(D->GetNumberField(TEXT("turn"))), 0.0), FVector(D->GetNumberField(TEXT("x")), -D->GetNumberField(TEXT("y")), D->GetNumberField(TEXT("z"))) * 100.0), D->GetNumberField(TEXT("width")) * 100.0 });
		}
		for (const auto& P : Each(In, TEXT("escalators")))
		{
			// The way of a step goes through all pieces of its flight, each begins where the one before ended.
			const auto E = P->AsObject();
			const FTransform From(FRotator(0.0, Yaw(E->GetNumberField(TEXT("turn"))), 0.0), Point(E, TEXT("start")));
			const FString Runs = E->GetStringField(TEXT("runs"));
			const double Across = -E->GetNumberField(TEXT("y")) * 100.0;
			FStairs Flight{ FName(*E->GetStringField(TEXT("step"))), {}, E->GetNumberField(TEXT("every")) * 100.0, E->GetNumberField(TEXT("speed")) * 100.0, Across, Runs == TEXT("up") ? 1 : Runs == TEXT("down") ? -1 : 0 };
			FVector2D At = FVector2D::ZeroVector;
			for (const auto& Piece : Each(E, TEXT("pieces")))
			{
				const TSharedPtr<FJsonObject>* Part = nullptr;
				if (!Parts->TryGetObjectField(Piece->AsString(), Part)) { continue; }
				FVector2D Last = FVector2D::ZeroVector;
				for (const auto& Q : Each(*Part, TEXT("path")))
				{
					Last = FVector2D(Q->AsArray()[0]->AsNumber(), Q->AsArray()[1]->AsNumber()) * 100.0;
					const FVector Here = From.TransformPosition(FVector(At.X + Last.X, Across, At.Y + Last.Y));
					if (!Flight.Path.Num() || FVector::Dist(Flight.Path.Last(), Here) > 0.5) { Flight.Path.Add(Here); }
				}
				At += Last;
			}
			if (Flight.Path.Num() > 1) { S.Stairs.Add(MoveTemp(Flight)); }
		}
		Out->Stations.Add(MoveTemp(S));
	}
	for (const auto& V : Each(All, TEXT("gates")))
	{
		const auto O = V->AsObject();
		double Turn = 0.0;
		const bool bSide = O->TryGetNumberField(TEXT("turn"), Turn);
		Out->Gates.Add({ static_cast<int32>(O->GetNumberField(TEXT("station"))), static_cast<int32>(O->GetNumberField(TEXT("door"))), Point(O, TEXT("at")), Bearing(Turn), bSide, O->GetBoolField(TEXT("shut")), O->HasField(TEXT("spare")) && O->GetBoolField(TEXT("spare")), O->HasField(TEXT("wide")) ? O->GetNumberField(TEXT("wide")) * 100.0 : 0.0 });
	}
	if (All->HasField(TEXT("ways_in")))
	{
		for (const auto& V : Each(All, TEXT("ways_in")))
		{
			const auto O = V->AsObject();
			const FString Kind = O->GetStringField(TEXT("kind"));
			Out->WaysIn.Add({ static_cast<int32>(O->GetNumberField(TEXT("station"))), Point(O, TEXT("at")), Kind == TEXT("doors") ? FWayIn::Doors : Kind == TEXT("steps") ? FWayIn::Steps : FWayIn::Stairs });
		}
	}
	for (const auto& V : Each(All, TEXT("signs"))) { const auto O = V->AsObject(); Out->Signs.Add({ Point(O, TEXT("from")), Point(O, TEXT("to")) }); }
	for (const auto& V : Each(All, TEXT("pieces")))
	{
		// Tunnel, track, place on the rail, turn, climb, length.
		const FList& L = V->AsArray();
		const FVector At = Point(L, 2) + FVector(0.0, 0.0, Rail);
		const FTransform Where(FRotator(L[6]->AsNumber(), Bearing(L[5]->AsNumber()), 0.0), At, FVector(L[7]->AsNumber(), 1.0, 1.0));
		const FString Tunnel = L[0]->AsString();
		TArray<FPiece>& To = (Tunnel.IsEmpty() ? Out->Open : Out->Under).FindOrAdd(SquareOf(At));
		if (!Tunnel.IsEmpty()) { To.Add({ FName(*Tunnel), Where }); }
		To.Add({ FName(*L[1]->AsString()), Where });
	}
	for (const auto& V : Each(All, TEXT("own"))) { const FList& L = V->AsArray(); const FVector At = Point(L[1]->AsArray()); const FString Name = L[0]->AsString(); (Name == TEXT("Bank") ? Out->Open : Out->Under).FindOrAdd(SquareOf(At)).Add({ FName(*Name), FTransform(FRotator(0.0, Bearing(L[2]->AsNumber()), 0.0), At) }); }
	for (const auto& V : Each(All, TEXT("plates"))) { const auto O = V->AsObject(); const FVector At = Point(O, TEXT("at")); Out->Under.FindOrAdd(SquareOf(At)).Add({ FName(*O->GetStringField(TEXT("piece"))), FTransform(FRotator(0.0, Bearing(O->GetNumberField(TEXT("turn"))), 0.0), At) }); }
	for (const auto& V : Each(All, TEXT("fronts"))) { const auto O = V->AsObject(); const FVector At = Point(O, TEXT("at")) + FVector(0.0, 0.0, Rail); Out->Open.FindOrAdd(SquareOf(At)).Add({ FName(*O->GetStringField(TEXT("piece"))), FTransform(FRotator(0.0, Bearing(O->GetNumberField(TEXT("turn"))), 0.0), At) }); }
	const FList& Lines = Each(All, TEXT("lines"));
	for (const auto& V : Each(All, TEXT("services")))
	{
		const auto O = V->AsObject();
		FService S;
		S.Name = O->GetStringField(TEXT("name"));
		S.Every = O->GetNumberField(TEXT("every"));
		S.First = O->GetNumberField(TEXT("first"));
		S.Loop = O->GetNumberField(TEXT("loop"));
		S.Turn = O->GetNumberField(TEXT("turn"));
		S.Tick = O->GetNumberField(TEXT("tick"));
		S.Trains = static_cast<int32>(O->GetNumberField(TEXT("trains")));
		for (const auto& P : Each(O, TEXT("places"))) { S.Places.Add(P->AsNumber()); }
		for (const auto& P : Each(O, TEXT("speeds"))) { S.Speeds.Add(P->AsNumber()); }
		for (const auto& P : Each(O, TEXT("stops")))
		{
			const auto D = P->AsObject();
			S.Stops.Add({ static_cast<int32>(D->GetNumberField(TEXT("station"))), static_cast<int32>(D->GetNumberField(TEXT("way"))), D->GetNumberField(TEXT("arrive")), D->GetNumberField(TEXT("open")), D->GetNumberField(TEXT("shut")), D->GetNumberField(TEXT("leave")), D->GetNumberField(TEXT("move")), D->GetStringField(TEXT("doors")) == TEXT("left") });
		}
		for (const auto& L : Lines) { if (L->AsObject()->GetStringField(TEXT("name")) == S.Name) { for (int32 k = 0; k < 2; k++)
		{
			for (const auto& P : Each(L->AsObject()->GetObjectField(k ? TEXT("back") : TEXT("there")), TEXT("points"))) { S.Ways[k].At.Add(Point(P->AsArray())); S.Ways[k].Far.Add(P->AsArray()[3]->AsNumber()); }
		} } }
		if (!S.Trains || S.Places.Num() != S.Speeds.Num() || S.Ways[0].At.Num() < 2 || S.Ways[1].At.Num() < 2) { return nullptr; }
		if (!OpenAir() && S.Stops.ContainsByPredicate([&](const FStop& One) { return Out->Stations[One.Station].bOpen; })) { continue; }
		Out->Services.Add(MoveTemp(S));
	}
	const auto Wagons = All->GetObjectField(TEXT("train"))->GetObjectField(TEXT("cars"));
	Out->Head = CarOf(Wagons->GetObjectField(TEXT("HeadCar")), Parts->GetObjectField(TEXT("HeadCar")));
	Out->Middle = CarOf(Wagons->GetObjectField(TEXT("MiddleCar")), Parts->GetObjectField(TEXT("MiddleCar")));
	return Out->Stations.Num() && Out->Services.Num() ? Out : nullptr;
}
