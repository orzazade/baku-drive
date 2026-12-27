"""What one sees through the doors: 16 dark panes, 16 pieces of the lit hall. Computed. blender -b --factory-startup -P textures.py"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import darkpanes
darkpanes.make(os.path.join(here, 'textures'), seed=77, shops=range(16, 32))
