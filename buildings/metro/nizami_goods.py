# read by nizami_station.py: what stands and hangs in Nizami. put(name, x, y, z, turn). A front looks to -y: turn 90 makes it look to +x, 180 to +y, 270 to -x.
up = lambda x: TOPX - x                                   # place in NizamiTop -> place in the station (that hall runs towards -x)
# hall of the platforms
put('SignExit', a + 1.6, 0, 3.18, 90); put('InfoScreen', comb + .45, 0, 2.62, 90)
put('Camera', wall, 3.05, 2.55, 270); put('Camera', wall, -3.05, 2.55, 270)
# platforms: names and pictures on the wall behind the track, benches and maps on the stretches without pillars
for s, t in ((1, 0), (-1, 180)):
    for x in (12., 33., 51., 69., 90.): put('NizamiName', x, s*(WALL - .001), .95, t)
    for i, x in enumerate((5.5, 20., 26.5, 40.5, 45., 57.5, 62.5, 76., 82., 96.5)): put(('AdTea', 'AdSea', 'AdBooks')[(i + (s < 0)) % 3], x, s*(WALL - .001), .55, t)
    for x in (4.2, 9.6, 92.4, 97.8): put('Bench', x, s*6.16, 0, 180 if s > 0 else 0)
    for x in (7., 95.): put('LineMap', x, s*6.05, 1.18, 180 if s > 0 else 0)
    for x in (1.2, 17.5, 84.5, 100.8): put('Bin', x, s*6.35)
    put('SosPost', 14.5, s*6.25, 0, 180 if s > 0 else 0)
    for x in (24.2, 48.2, 72.6): put('InfoScreen', x, s*7.9, 2.55, 270 if x > 40 else 90)
    put('TunnelClock', 0., s*TRACK, 3.22, 90); put('TunnelClock', LENGTH, s*TRACK, 3.22, 270); put('StaffDoor', 0., s*7.3, 0, 90); put('StaffDoor', LENGTH, s*7.3, 0, 270)
    put('Camera', 0., s*8.3, 2.4, 90); put('Camera', LENGTH, s*8.3, 2.4, 270)
# foot of the escalators
put('EscalatorBooth', comb + 1.5, -1.05, 0, 90)
for y in (-2.95, 2.95, .95): put('Barrier', comb + 1.05, y, 0, 0)
put('QueuePost', comb + 2.2, .55); put('LineMap', comb + 4.2, 3.35, 1.05, 0); put('AdTea', comb + 4.4, -3.35, .70, 180)
# upstairs: gates across the hall, desk and machines on the side of the street
gate = up(9.4); n = 11
for i in range(n): put('TurnstileBack' if i < 6 else 'Turnstile', gate, -5.27 + .90*i, TOPZ, 90)
put('TurnstileEnd', gate, -5.27 + .90*n, TOPZ, 90)
for y in (6.12, -7.98): put('GlassFence', gate, y, TOPZ, 90)
put('CashDesk', up(14.6), -7.98, TOPZ, 180); [put('TicketMachine', up(x), 7.985, TOPZ, 0) for x in (13.2, 14.2, 15.2)]; put('LineMap', up(17.6), 7.985, TOPZ + 1.05, 0); put('LineMap', up(11.9), -7.985, TOPZ + 1.05, 180); put('AdCity', up(19.8), 7.985, TOPZ + .75, 0); put('AdFruit', up(18.6), -7.985, TOPZ + .7, 180); put('AdSea', up(4.6), 7.985, TOPZ + .9, 0); put('AdBooks', up(4.6), -7.985, TOPZ + .9, 180)
put('InfoScreen', up(1.2), 0, TOPZ + 4.05, 270); put('SignTrains', up(8.6), 0, TOPZ + 3.1, 270); put('SignExit', up(12.4), 0, TOPZ + 3.1, 90)
for y in (-6.9, 6.9): put('Bin', up(20.9), y, TOPZ); put('Camera', up(.03), y, TOPZ + 3.4, 270)
put('StaffDoor', up(1.9), -7.985, TOPZ, 180); put('StaffDoor', up(1.9), 7.985, TOPZ, 0)
