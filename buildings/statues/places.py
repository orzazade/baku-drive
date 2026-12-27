"""Where the statues stand and which way they look. python3 places.py writes places.json. Spots from OpenStreetMap (ODbL), in metres of the game's grid."""
import json, os
C = 'https://commons.wikimedia.org/wiki/File:'; Z = 'https://president.az/en/articles/view/'
P = [  # piece, x, y, looks (degrees clockwise from north), sure, photo, why
    ('NizamiStatue', -621.4, -46.9, 73, 'photo', C + 'Nizami_Garden_in_Baku.jpg', 'seen from behind over the round wall, which lies on the west side: he looks down the park'),
    ('FuzuliStatue', -893.7, 605.3, 78, 'likely', 'https://en.wikipedia.org/wiki/Statue_of_Fuzuli_(Baku)', 'back to the theatre, over the square'),
    ('NarimanovStatue', -1532.6, -171.3, 90, 'photo', C + 'N%C9%99riman_N%C9%99rimanov_Heyk%C9%99li.jpg', 'the corner house north-west of him stands behind him on the left'),
    ('KorogluStatue', 1.3, 2417.3, 253, 'likely', 'https://en.wikipedia.org/wiki/Monument_to_Koroghlu', 'the basin on the east side is not in front of him; the side with the name'),
    ('SabirStatue', -682.5, -143.8, 343, 'photo', C + 'Sabir_ba%C4%9F%C4%B1_2020.jpg', 'the wall of the Old City is right behind him'),
    ('NatavanStatue', -444.5, -86.6, 330, 'likely', C + 'Mirror_facade_of_Hard_Rock_Cafe.jpg', 'the glass house behind her'),
    ('LiberatedWoman', -954.5, 985.8, 175, 'likely', C + 'By_The_Nizami_Station_-_panoramio.jpg', 'down the street, to the point of the triangle'),
    ('JabbarliStatue', 460.9, 1035.5, 253, 'photo', C + 'Azerbaijani_flag_in_Baku_during_the_conflict_in_Karabakh_29.jpg', 'station and its tower behind him, seen from the street in the west'),
    ('NasimiStatue', -25.9, 427.1, 253, 'photo', C + 'Samad_Vurgun_Street_in_Baku.jpg', 'back to the house with the arches, face to Samad Vurgun street'),
    ('JavidGroup', -2173.3, 383.1, 83, 'photo', C + 'H%C3%BCseyn_Cavid_park%C4%B1.jpg', 'the basins lie in front of him, on the map east of him'),
    ('TaghiyevStatue', -963.8, -452.0, 95, 'photo', Z + '55273', 'the houses over the street behind him; from the south he looks to the right'),
    ('NiyaziStatue', -1107.3, -559.2, 197, 'photo', C + 'Statue_of_Niyazi.jpg', 'the house with the gable, north of the garden, is behind him'),
    ('MagomayevStatue', -186.5, -359.1, 325, 'photo', C + 'M%C3%BCsl%C3%BCm_Maqomayevin_abid%C9%99si.jpg', 'the sea is behind him'),
    ('AkhundovStatue', -1078.6, -206.7, 187, 'likely', 'https://ru.wikipedia.org/wiki/Памятник_Мирзе_Фатали_Ахундову_(Баку)', 'five-storey house behind him, face to the point of the garden'),
    ('PushkinStatue', 1048.2, 573.3, 157, 'photo', C + 'Pu%C5%9Fkinin_Bak%C4%B1dak%C4%B1_heyk%C9%99li_1_.jpg', 'at the end of the long walk, face to it'),
    ('HuseynzadeStatue', -1347.1, 1915.0, 73, 'likely', C + 'Mehdi_H%C3%BCseynzad%C9%99nin_heyk%C9%99li_(1).jpg', 'evening sun and the house with columns behind him'),
    ('AlasgarStatue', -284.2, 2158.4, 40, 'likely', Z + '66962', 'from behind him one sees the crossing with the lights'),
    ('GirlOnBench', -426.2, 143.8, 245, 'likely', C + 'Fountains_Square,_Baku_1.JPG', 'the bench turns its back to the basin with the spheres'),
    ('GirlWithUmbrella', -392.0, 188.7, 160, 'likely', 'https://jam-news.net/bakus-central-square-shares-its-story/', 'the restaurant is behind her')]


def table(): return [dict(piece=n, lat=round(40.37 + y/111041.76, 7), lon=round(49.8425 + x/84931.25, 7), looks=l, sure=s, photo=u, why=w) for n, x, y, l, s, u, w in P]


if __name__ == '__main__':
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'places.json'), 'w') as f: f.write('[\n' + ',\n'.join(' ' + json.dumps(t, ensure_ascii=False) for t in table()) + '\n]\n')
