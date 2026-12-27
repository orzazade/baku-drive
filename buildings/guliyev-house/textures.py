"""Makes textures/pane_*.jpg: 0 to 7 the cream blinds of the ground floor, 8 to 15 the white curtains above, the rest dark rooms. Nothing from outside.
nice blender -b --factory-startup -P textures.py"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import darkpanes
darkpanes.make(os.path.join(here, 'textures'), 1899, cloths=lambda k: 3 if k < 8 else 4 if k < 16 else 0)
