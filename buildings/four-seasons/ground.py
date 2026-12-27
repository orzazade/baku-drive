"""Writes ground.json: what lies flat round the hotel and what grows there. The model brings the terrace before the south arches with its wall, hedge and fence. python3 four-seasons/ground.py"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import surround
k = json.load(open(os.path.join(os.path.dirname(here), 'first-outlines.json')))['FourSeasons']; AT, TURN = k['at'], k['turn']; (x0, y0, _), (x1, y1, _) = k['box']
GREY, PALE = dict(paving='slab', rgb=[150, 147, 141]), dict(paving='granite', rgb=[158, 152, 142])
areas = [('plaza', 'pavement along Neftçilər avenue', GREY, [(-54.9, -20.7), (-54.9, -23.4), (-46., -25.6), (-20., -26.4), (57.2, -28.4), (57.2, -21.), (49., -21.), (49., 14.), (27., 14.), (19.5, 14.), (19.5, -12.), (-37., -12.), (-46., -20.6)]),
         ('plaza', 'paving before the south terrace', PALE, [(-69.3, -19.9), (-54.9, -23.4), (-54.9, 19.3), (-47.5, 19.3), (-47.5, 23.4), (-56.8, 23.4), (-56.8, 3.), (-68.6, 2.2)]),
         ('lawn', 'garden at the corner to the Old City', {}, [(-68., 3.4), (-57.4, 3.4), (-57.4, 24.), (-48.4, 24.), (-46., 38.), (-51.2, 50.), (-56.6, 45.), (-64., 39.), (-66.4, 37.4), (-67.2, 28.), (-69.4, 15.8)])]
# rows and kinds from Commons photographs of 2017 (from the garden) and 2019 (from the avenue); the exact places are read off to about 2 m
trees = [('plane', -63.4, 7.), ('plane', -64., 14.), ('plane', -65., 21.), ('palm', -60.4, 28.), ('palm', -57.2, 33.5), ('palm', -62.6, 34.), ('olive', -53., 30.), ('cone', -58.6, 19.5), ('bush', -61., 9.8), ('bush', -61.8, 24.6),
         ('plane', 30.8, -26.8), ('plane', 38.6, -27.), ('cone', 46.4, -27.2), ('cone', 53.4, -26.9)]
if __name__ == '__main__': surround.write(here, AT, TURN, (x0, y0, x1, y1), areas, trees)
