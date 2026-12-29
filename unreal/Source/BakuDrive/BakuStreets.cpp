#include "BakuStreets.h"
#include "Algo/BinarySearch.h"

namespace
{
	constexpr double Cell = 2500.0;		// cm
	uint64 KeyOf(int32 X, int32 Y) { return (uint64(uint32(X)) << 32) | uint32(Y); }
	double Apart(double A, double B) { return FMath::FindDeltaAngleDegrees(A, B); }
}

void FBakuStreets::Add(const TArray<FVector>& Line, double Width)
{
	if (Line.Num() < 2) { return; }
	const int32 First = Points.Num();
	for (const FVector& P : Line) { if (Points.Num() == First || FVector3f::DistSquared2D(Points.Last(), FVector3f(P)) > 100.0f) { Points.Add(FVector3f(P)); Of.Add(Streets.Num()); } }
	if (Points.Num() - First < 2) { Points.SetNum(First); Of.SetNum(First); return; }
	Streets.Add({ First, Points.Num() - First, float(Width * 0.5) });
}

void FBakuStreets::Ready()
{
	Cells.Reserve(Points.Num());
	for (const FStreet& S : Streets)
	{
		for (int32 i = S.First; i < S.First + S.Num - 1; i++) { Cells.Emplace(KeyOf(FMath::FloorToInt32(Points[i].X / Cell), FMath::FloorToInt32(Points[i].Y / Cell)), i); }
	}
	Cells.Sort([](const TPair<uint64, int32>& A, const TPair<uint64, int32>& B) { return A.Key != B.Key ? A.Key < B.Key : A.Value < B.Value; });
}

double FBakuStreets::YawAt(int32 Point) const
{
	const FStreet& S = Streets[Of[Point]];
	const FVector3f A = Points[FMath::Max(Point - 1, S.First)], B = Points[FMath::Min(Point + 1, S.First + S.Num - 1)];
	return FMath::RadiansToDegrees(FMath::Atan2(double(B.Y - A.Y), double(B.X - A.X)));
}

template <class T> void FBakuStreets::Near(const FVector& At, int32 Round, T&& Each) const
{
	const int32 X = FMath::FloorToInt32(At.X / Cell), Y = FMath::FloorToInt32(At.Y / Cell);
	for (int32 x = X - Round; x <= X + Round; x++)
	{
		for (int32 y = Y - Round; y <= Y + Round; y++)
		{
			const uint64 Key = KeyOf(x, y);
			for (int32 i = Algo::LowerBoundBy(Cells, Key, [](const TPair<uint64, int32>& One) { return One.Key; }); i < Cells.Num() && Cells[i].Key == Key; i++) { Each(Cells[i].Value); }
		}
	}
}

bool FBakuStreets::On(const FVector& At, double Yaw, int32 Was, FSpot& Spot) const
{
	double Best = 1.0e9;
	int32 Piece = INDEX_NONE;
	double Way = 0.0;
	Near(At, 1, [&](int32 i)
	{
		const FVector A(Points[i]), B(Points[i + 1]);
		if (FMath::Abs(A.Z - At.Z) > 500.0) { return; }		// a bridge over it, a road under it
		const FVector2D AB(B - A), AP(At - A);
		const double Share = FMath::Clamp((AP | AB) / FMath::Max(AB.SizeSquared(), 1.0), 0.0, 1.0), Off = (AP - AB * Share).Size();
		const FStreet& S = Streets[Of[i]];
		if (Off > S.Half + 400.0) { return; }
		double Turned = FMath::Abs(Apart(FMath::RadiansToDegrees(FMath::Atan2(AB.Y, AB.X)), Yaw));
		Turned = FMath::Min(Turned, 180.0 - Turned);
		// A metre off its middle counts as much as four degrees. In its width one is on it, wherever one rides.
		const double Costs = Off * 0.002 + FMath::Max(Off - S.Half, 0.0) * 0.01 + Turned * 0.25 - (Of[i] == Was ? 3.0 : 0.0);
		if (Costs < Best) { Best = Costs; Piece = i; Way = Share; }
	});
	if (Piece == INDEX_NONE) { return false; }
	const FStreet& S = Streets[Of[Piece]];
	const double From = YawAt(Piece), Turns = Apart(From, YawAt(Piece + 1));
	// How it bends: over the pieces before and behind, or every little corner of the line would count.
	const int32 Back = FMath::Max(Piece - 1, S.First), Fore = FMath::Min(Piece + 2, S.First + S.Num - 1);
	const double Long = FVector3f::Dist2D(Points[Back], Points[Fore]) / 100.0;
	Spot.Street = Of[Piece];
	Spot.Yaw = From + Turns * Way;
	Spot.Bend = Long > 6.0 ? FMath::DegreesToRadians(Apart(YawAt(Back), YawAt(Fore))) / Long : 0.0;
	Spot.Half = S.Half;
	const FVector2D Off(At - FMath::Lerp(FVector(Points[Piece]), FVector(Points[Piece + 1]), Way)), Looks(FMath::Cos(FMath::DegreesToRadians(Spot.Yaw)), FMath::Sin(FMath::DegreesToRadians(Spot.Yaw)));
	Spot.Aside = Looks.X * Off.Y - Looks.Y * Off.X;
	if (FMath::Abs(Apart(Spot.Yaw, Yaw)) > 90.0) { Spot.Yaw += 180.0; Spot.Bend = -Spot.Bend; Spot.Aside = -Spot.Aside; }
	Spot.Yaw = FRotator::NormalizeAxis(Spot.Yaw);
	return true;
}

bool FBakuStreets::Leaves(const FVector& At, double Along, double Side, double Ahead) const
{
	bool bFound = false;
	const FVector2D Looks(FMath::Cos(FMath::DegreesToRadians(Along)), FMath::Sin(FMath::DegreesToRadians(Along))), Right(-Looks.Y, Looks.X);
	Near(At, FMath::CeilToInt32(Ahead / Cell), [&](int32 i)
	{
		if (bFound || FMath::Abs(Points[i].Z - At.Z) > 500.0) { return; }
		// The middle of a piece that lies to that side and goes there.
		const FVector2D A(Points[i].X, Points[i].Y), B(Points[i + 1].X, Points[i + 1].Y), To = (A + B) * 0.5 - FVector2D(At);
		const double Far = To | Looks, Off = (To | Right) * Side;
		if (Far < -400.0 || Far > Ahead || Off < 150.0 || Off > 1400.0) { return; }
		const double Turned = FMath::Abs(Apart(FMath::RadiansToDegrees(FMath::Atan2(B.Y - A.Y, B.X - A.X)), Along));
		bFound = Turned > 38.0 && Turned < 142.0;
	});
	return bFound;
}
