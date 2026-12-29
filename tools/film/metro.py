"""Shots below the street, to copy from. FILM=metro QUICK=1 python3 tools/film/shots.py [names]
`metro`: the train from one station to another does something at second `at` of the shot: stops, opens, shuts or leaves. The log of the take says when it does the rest, and where the platform lies.
`follows='train'` with mode 'car': metres ahead, right and up from the middle of the wagon, on its floor (20 m long, 2.6 wide). `follows='station'`: along the platform from its beginning, right, up from its floor."""
from shots import shot

def below(at, does='stops', start='28 May', to='Gənclik', folk=(), **more):
    return dict(metro=dict({'from': start, 'to': to, 'at': at, 'does': does}, **more), folk=list(folk))

def who(name, at, sees, does=0, on='train'): return dict(name=name, at=at, sees=sees, does=does, on=on)

# It runs in and stops at the third second.
shot('comes', 4, [[0, 62, -1.5, 1.6, 20, -5, 1.4, 60]], mode='car', follows='station', story=below(3.0), warm=20)
# The doors open in front of the eye.
shot('opens', 4, [[0, 51, 0, 1.6, 51, -9, 1.4, 62]], mode='car', follows='station', story=below(1.0, 'opens', folk=[who('Leyla', [50.2, -3.6, 0], [51, -9, 0], on='station')]), warm=20)
# Inside, between people, a while after it has left.
shot('inside', 3, [[0, -8.5, .1, 1.55, 6, 0, 1.25, 66], [3, -7.5, .1, 1.55, 6, 0, 1.25, 66]], mode='car', follows='train', shake=.4, warm=20,
     story=below(-18.0, 'leaves', room=.7, folk=[who('Leyla', [-5.6, .55, 0], [-5.6, 5, 0]), who('Elnur', [-5.2, -.6, 0], [-9, 0, 0], 3)]))
# Through the front window into the tunnel.
shot('ahead', 3, [[0, 8.2, 0, 1.75, 40, 0, .4, 72]], mode='car', follows='train', shake=.3, story=below(-20.0, 'leaves', wagon=0), warm=20)
# Beside it in the tunnel.
shot('beside', 3, [[0, 14, 1.9, 1.6, -4, 1.0, 1.4, 70]], mode='car', follows='train', story=below(-20.0, 'leaves', wagon=0), warm=20)
# The current goes at the first second and comes again at the second one.
shot('dark', 3, [[0, -8.5, .1, 1.55, 6, 0, 1.25, 66]], mode='car', follows='train', shake=.4, warm=20,
     story=below(-18.0, 'leaves', room=.7, dark=[[0, 1], [.95, 1], [1, 0], [2, 0], [2.05, 1]]))
