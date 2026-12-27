"""Makes textures/pane_*.jpg: dark windows, lit shops for the ground floor, the gallery behind the long glass front. Nothing from outside. The stone is that of railway-station/textures.py.
blender -b --factory-startup -P textures.py"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import darkpanes
darkpanes.make(os.path.join(here, 'textures'), 77, shops=range(24, 32), gallery=(18, 19, 20, 21))
