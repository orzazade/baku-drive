"""Roads, crossings, gardens and trees before the terminal, and the aprons round it, for the map: blender -b -P ground.py writes ground.json (ROUND2.md). Metres of the model, see forecourt.py.
Roads, gardens and aprons from OpenStreetMap (ODbL), the rest from photographs. Islands, kerbs, hedges and planters stand in the model."""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); top = os.path.dirname(here); sys.path[:0] = [here, os.path.join(top, 'kit')]
import surround
FIRST = json.load(open(os.path.join(top, 'first-outlines.json')))['AirportTerminal']; AT, TURN = FIRST['at'], FIRST['turn']; BOX = (-142.3, -83.2, 147.4, 154.6)

if __name__ == '__main__':
    import forecourt as f
    W, E, w, e = f.GARDENS['west'], f.GARDENS['east'], f.STRIPS['west'], f.STRIPS['east']
    PAVE = [(-61.6, -101.4), (79.2, -99.2), (79.6, -96.5), (81.8, -81.3), (83.6, -77.6), (86.6, -74.6), (95., -73.5), (118.6, -74.8), (118.6, -62.), (84., -56.), (-63., -56.), (-103., -66.), (-103., -81.4), (-96.8, -79.6), (-71.5, -76.3), (-66.4, -77.4), (-62.6, -81.4), (-61.6, -85.5)]          # as in front.py
    lawn = lambda n, q: ('lawn', n, {}, q)
    areas = [('plaza', 'before the doors (the model brings the paving, 4 cm up)', {'paving': 'granite', 'rgb': [86, 90, 98]}, PAVE),
             ('asphalt', 'three roads and the car park', {}, [PAVE[0], PAVE[1], *E[14:], E[0], *e[3:6], (138.3, f.END), (-117.1, f.END), *w[6:4:-1], *W[2:10]]),
             ('asphalt', 'road under the west wing', {}, [*w[4::-1], PAVE[13], PAVE[14], PAVE[15], PAVE[16], PAVE[17], PAVE[0], *W[9:], W[0], W[1], W[2]]),
             ('asphalt', 'road under the east wing', {}, [*PAVE[1:8], *e[:4], *E[:15]]),
             ('asphalt', 'aprons for the aircraft', {}, [(-150, -70), (-136, -82.8), (-117.8, -83.4), (-102.9, -80.7), (-100, -66), (-60, -56), (84, -56), (118.6, -62), (120.6, -73.5), (150.2, -76.7), (175, -73), (225, -40), (225, 185), (-150, 185), (-220, 150), (-220, -70)]),
             lawn('garden, west', W), lawn('garden, east', E), lawn('under the high hedge, west', w), lawn('under the high hedge, east', e)]
    areas += [('plaza', 'white stripe of a crossing', {'paving': 'tar', 'rgb': [205, 205, 200]}, q) for q in f.crossings()]
    surround.write(here, AT, TURN, BOX, areas, f.planting())
