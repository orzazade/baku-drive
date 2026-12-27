"""Makes textures/pane_*.jpg: dark windows, 16 to 23 with white curtains at the sides, 24 to 31 pale blinds. Nothing from outside.
nice blender -b --factory-startup -P textures.py"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import darkpanes
darkpanes.make(os.path.join(here, 'textures'), 1912, cloths=lambda k: 0 if k < 16 else 2 if k < 24 else 3)
