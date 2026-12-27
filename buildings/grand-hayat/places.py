"""Where the ten towers of Grand Hayat stand; the numbers are those of the builder's site plan. e, n: metres east and north of tower 1 (40.395901, 49.815350); z: height in the game, estimated from the land.
All ten look the same way: x of a model runs to the north-west along the avenue, y away from it."""
E1, N1, TURN = -2305.8, 2876.1, -145.3
T = {1: (377578060, 0., 0., 78.1), 2: (377578064, 17.3, -58.7, 78.1), 3: (587868517, 51.7, -131.4, 75.1), 4: (1066219493, -4.5, -111.0, 77.1), 5: (587868546, -105.9, -113.8, 86.1), 6: (377578063, -138.6, -163.2, 86.1),
     7: (377578062, -181.5, -117.8, 84.0), 8: (888561767, -157.2, -44.5, 82.0), 9: (888561768, -103.4, -37.7, 82.1), 10: (377578061, -43.3, -59.0, 79.1)}
P = {f'GrandHayat{k}': dict(way=w, at=(round(E1 + e, 1), round(N1 + n, 1), z), turn=TURN, hall=k == 1, seed=k) for k, (w, e, n, z) in T.items()}
