"""Makes textures/pane_*.jpg: dark windows, by column 0, 1, 3, 5, 7 empty rooms, 2 and 6 with a blind, 4 with curtains at both sides (hall.py chooses). Nothing from outside.
nice blender -b --factory-startup -P textures.py"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import darkpanes
darkpanes.make(os.path.join(here, 'textures'), 1910, cloths=lambda k: {2: 1, 4: 2, 6: 1}.get(k % 8, 0))
