"""Where every piece of Nəriman Nərimanov stands: writes station.json.   python3 metro-nerimanov/nerimanov_station.py
x along the platform (0 to 102), y = 0 its middle, z = 0 its floor. Stairs and a hall at both ends; the end at x = 102 has the names without a number, the one at x = 0 those with 2."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'metro')]
from laying import Shallow

BAY, COLS, END = 5.6, 17, 3.4
s = Shallow('Nəriman Nərimanov', 'red', 102.); put, both, end = s.put, s.both, s.end; W, U, R = s.WALL - .001, s.WELL, s.RISE
s.tracks('NerimanovWall', 6., 'NerimanovMouth'); first = END + BAY/2
for i in range(COLS):
    put('NerimanovBay', END + i*BAY)
    for y in (1.95, -1.95): put('NerimanovColumn', first + i*BAY, y, 0, 18*((i*7 + (y > 0)*3) % 20))
put('NerimanovEnd', END + COLS*BAY); put('NerimanovEnd', END, turn=180); s.ends('NerimanovStairs', 'NerimanovHall', (17.9, 8.5, 2.6, 2.25))
for k, t in ((1, 0), (-1, 180)):
    for x in (17., 51., 85.): put('NerimanovNameEast' if k < 0 else 'NerimanovNameWest', x, k*W, 1.445, t)
    for i, x in enumerate((5., 9.5, 23.5, 28., 33., 39.5, 44., 58., 62.5, 68., 73.5, 92.5, 97.)): put(('AdTea', 'AdSea', 'AdBooks')[(i + (k < 0)) % 3], x, k*W, 1.05, t)
    put('TunnelClock', 0., k*s.TRACK, 3.22, 90); put('TunnelClock', 102., k*s.TRACK, 3.22, 270); put('Camera', 0., k*3.18, 2.75, 90); put('Camera', 102., k*3.18, 2.75, 270)
    for x in (1.2, 100.8): put('Bin', x, k*2.6)
for i in range(1, COLS, 2): put('NerimanovSeat', first + i*BAY - .36, 1.95, 0, 270); put('NerimanovSeat', first + i*BAY + .36, -1.95, 0, 90)
for i in (3, 8, 13): put('NerimanovScreen', END + i*BAY, 0, 3.38, 90)
put('SosPost', 5.6, 0, 0, 90); put('SosPost', 96.4, 0, 0, 270)
for k in (0, 1):
    end(k, 'NerimanovTrains2' if k else 'NerimanovTrains', U - 1.2, .0, R + 2.05, 90); end(k, 'NerimanovExit', 13.6, 0, R + 2.05, 270)
    for i in range(6): end(k, 'Turnstile' if i < 3 else 'TurnstileBack', U + 12.5, -2.55 + i*.9, R, 90)          # gates between the pillars, more in the left aisle
    for i, (x, z) in enumerate(((4.8, 3.5), (9.6, 5.45))): end(k, ('AdSea', 'AdFruit')[i], x, 2.99, z, 0); end(k, ('AdBooks', 'AdCity')[i], x, -2.99, z, 180)
    end(k, 'EscalatorBooth', U + 11.2, -2.7, R, 270)
    for i in range(5): end(k, 'TurnstileBack', U + 12.5, 3.75 + i*.9, R, 90)
    end(k, 'TurnstileEnd', U + 12.5, 3.75 + 5*.9, R, 90); [end(k, 'GlassFence', U + 12.5, y, R, 90) for y in (-8.4, -6.54, -4.68)]
    [end(k, 'TicketMachine', U + x, -8.49, R, 180) for x in (15.2, 16.3)]; end(k, 'LineMap', U + 18.6, -8.49, R + 1.0, 180); end(k, 'Bin', U + 20.8, 5.2, R); end(k, 'Camera', U + .02, 3.6, R + 2.4, 90); end(k, 'AdCity' if k else 'AdFruit', U + 1.7, -8.49, R + .72, 180); end(k, 'AdTea', U + 13.2, 8.49, R + 1.0, 0)
s.save(HERE, 'Nerimanov', R, map=s.by_middle(), spare=['NerimanovPassage'], spare_note='pieces of the file that do not stand in this list: the passage under the street as it looks here, for underpass/')
