"""The windows of the railways office: dark by day, a few with blinds or curtains. Computed. blender -b --factory-startup -P textures.py"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import darkpanes
darkpanes.make(os.path.join(here, 'textures'), seed=230)
