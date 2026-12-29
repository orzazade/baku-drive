"""The city comes up out of the ground (`grow` of a shot, BakuFilmGrow.cpp): when each tile of the map and each famous building rises, worked out from where the camera looks.
   python3 tools/film/grow.py prints the choreography of the film's great shot."""
import math, os
import clear, roads
TILE, WEST, SOUTH = 500.0, -6000.0, -4250.0
OLD = (-670, -420)                                            # the middle of the Old City
# When a famous building was built, as the film counts: 1 walls, 2 oil and palaces, 3 wide streets, 4 glass.
OLDEST = set('MaidenTower ShirvanshahPalace MuhammadMosque JumaMosque KhidirMosque MurtuzaMosque IbrahimMosque Caravanserai BukharaInn SmallInn GasimbeyInn GasimbeyBath OldBazaar CornerHouse MadrasaMosque CourtRow KhansPalace KhansHouse UndergroundBath TowerGarages TowerGarden DoubleGates LoggiaCorner'.split())
PALACES = set('Ismailiyya CityHall Philharmonic OperaTheatre SabunchuStation HappinessPalace TaghiyevPalace HajinskiHouse NizamiMuseum MyrrhbearersCathedral LutheranChurch CatholicChurch TazaPirMosque AjdarbeyMosque Manuscripts EconomicUniversity ArtMuseum1 ArtMuseum2 MuseumCentre GuliyevHouse GranitePalace MensGymnasium MaritimeAcademy PuppetTheatre TurretHouse DomeHouse MayHouse ShellHouse TwinGates SisterArcades'.split())
WIDE = set('GovernmentHouse RailwayStation StationHall Univermaq DramaTheatre NationalLibrary MusicAcademy PressHouse CabinetMinisters PresidentOffice TradeUnions Landmark ScienceAcademy ScienceLibrary BakuStateUniversity BakuStateUniversity2 BakuStateUniversity3 BakuCircus GreenTheatre LittleVenice FunicularLower FunicularUpper FunicularLine BahramovStadium SportsHall SeaPort SeaPalace MirvariCafe ADNSU RailwaysOffice YoungSpectators ArchRow SquareRow AvenueArcades SahilHouse MayMetro XetaiMetro NizamiMetro MayPorch CentralBank ArchitectureUniversity SlavicUniversity ParachuteTower ReliefWall'.split())
def era(name):
    if name in OLDEST or name.startswith('CityWall'): return 1
    if name in PALACES: return 2
    return 3 if name in WIDE or name.startswith('ReliefWall') else 4
def chance(*k): return (math.sin(k[0] * 127.1 + k[1] * 311.7) * 43758.5453) % 1.0
def plan(keys, eras, near, set_=None, late=None, tall=1.0, quick=1.0):
    """keys: the camera's. eras: {1: second, ...}, the earliest time for what is that old. near: [[second, metres]]: from how far away one sees it rise. set_: {name: (second, long)} by hand.
    Whatever is never seen stands from the start of its age plus a little; late: the second when the very last must be there."""
    T = [i / 5 for i in range(int(keys[-1][0] * 5) + 1)]; cam = [clear.spline(keys, t) for t in T]; set_ = set_ or {}; late = late or keys[-1][0]
    def far(t):
        for a, b in zip(near, near[1:]):
            if a[0] <= t <= b[0]: return a[1] + (b[1] - a[1]) * (t - a[0]) / (b[0] - a[0])
        return near[-1][1]
    def seen(p, since, more=1.0, wide=.8):
        for t, c in zip(T, cam):
            if t < since: continue
            d = math.dist(p, c[:2]); a = (math.atan2(p[0] - c[0], p[1] - c[1]) - math.atan2(c[3] - c[0], c[4] - c[1]) + math.pi) % (2 * math.pi) - math.pi
            if d < far(t) * more and abs(math.degrees(a)) < c[6] / 2 * wide: return t
        return None
    def shows(p): return any(abs(math.degrees((math.atan2(p[0] - c[0], p[1] - c[1]) - math.atan2(c[3] - c[0], c[4] - c[1]) + math.pi) % (2 * math.pi) - math.pi)) < c[6] / 2 + math.degrees(math.atan2(360, max(math.dist(p, c[:2]), 1))) + 3 for c in cam)
    def close(p, since): return next((t for t, c in zip(T, cam) if t >= since and math.dist(p, c[:2]) < 900), None)
    high = clear.HIGH; tiles, marks = [], []
    for col in range(30):
        for row in range(24):
            p = (WEST + (col + .5) * TILE, SOUTH + (row + .5) * TILE); r = math.dist(p, OLD); since = eras[1] if r < 420 else eras[2] if r < 1000 else eras[3]
            t = seen(p, since)
            if t is None and not shows(p) and not close(p, 0): continue                   # nobody ever looks there: it stands
            t = min(late - 2.5, t) + 1.1 * chance(col, row) if t is not None else close(p, since) or 999.0      # too far away when one could see it: it never comes
            deep = high.get((col, row), 22); long = 1.8 + min(deep, 90) / 60
            if r < 420: t, long = eras[1] + (1.6 + 1.2 * chance(col, row)) * quick, 4.6                       # the houses of the Old City take their time
            tiles.append([col, row, round(t, 2), round(long * quick, 2), round(deep, 1), round(max(t, eras[2] + 1.5 * quick), 2)])
    ring = sorted((m for m in clear.MARKS if m[0].startswith('CityWall')), key=lambda m: m[1][0]); mt = clear.BOX['MaidenTower'][1]; start = math.atan2(mt[1] - OLD[1], mt[0] - OLD[0])
    for name, at, turn, X, Y, high_ in clear.MARKS:
        deep = high_ + 6
        if name in set_: t, long = set_[name]
        elif name.startswith('CityWall'):
            off = abs((math.atan2(at[1] - OLD[1], at[0] - OLD[0]) - start + math.pi) % (2 * math.pi) - math.pi) / math.pi; t, long = eras['wall'][0] + off * (eras['wall'][1] - eras['wall'][0]), 1.1 * quick
        else:
            e = era(name); late_ = (2.4 if e == 1 else .8) * quick; t = seen(at[:2], eras[e], 1.5 if high_ > 60 else 1.0); t = min(late - 2, t + late_ * chance(at[0], at[1])) if t is not None else close(at[:2], eras[e] + late_ * chance(at[0], at[1])) or (999.0 if shows(at[:2]) or close(at[:2], 0) else -9.0); long = (1.4 + min(high_, 200) / 80 * tall) * quick
        marks.append([name, round(at[0], 1), round(at[1], 1), round(t, 2), round(long, 2), round(deep, 1)])
    return dict(tiles=tiles, marks=marks)
