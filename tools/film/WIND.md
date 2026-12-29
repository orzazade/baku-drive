# The teaser "Wrong again"

82 seconds that make somebody want to play. The wind of Baku speaks in short lines of text. It saw every stone go up, so it bets where you will go. Three times it is wrong and a red line goes through its words. In the end it gives up and asks where you would go.

The hill of the Flame Towers is empty in every picture (`BARE` in `wind.py`), until they come up at the end and burn.

| second | picture | words |
| --- | --- | --- |
| 0 | An old white car slides to a stop before the Maiden Tower | |
| 3 | One flight without a cut: 900 years of building in one morning. The tower, the Old City, the palaces of the oil years, the Crescent out of the sea, through its arch and up over the whole city | I am Khazri, the wind of Baku. / An open-world game in the real Baku. / I know every street. |
| 22 | Neighbours in a lane of the Old City | |
| 24 | Silence. The car waits before the day, lamps on, and goes | Then you came. |
| 27 | A red bus goes straight, the car behind it slides round the corner on the big hit of the song | ~~You'll go straight.~~ |
| 31.5 | The player's own view, with gear and speed; then the car squeezes past a bus | Gameplay |
| 36 | He leaves the car in the street of the bus and runs over the grass to the metro | ~~You'll take the bus.~~ |
| 42 | Metro: the doors close before the driver's back, the train leaves | |
| 45 | The wind looks for him: Old City, Heydar Aliyev Center, Crescent, the empty hill | Where are you? |
| 49 | At night an orange sports car sweeps past | |
| 51 | The motorcycle along the promenade, the Crescent behind him, he turns away from the sea and up the hill, the whole bay opens | ~~You'll follow the sea.~~ |
| 62 | He stands on the terrace. The night comes along the shore, from the Crescent to us | I give up. Go where you want. |
| 68 | The three towers come up black, and burn on the last blow | Where would you go first? |
| 76 | The name on the water under them | The real streets of Baku. Free to play. |

Song: "Uprising" by Scott Buckley (CC BY 4.0), shortened by `JOIN` and `SKIP`. A beat is one second.

Shots: `FILM=wind NEWCARS=1 python3 tools/film/shots.py <name>`. `FILM=wind python3 tools/film/wind.py` says where a flight comes too near to something. The cut: `FILM=wind python3 tools/film/cut.py <takes> <song> <out> <height>`.
