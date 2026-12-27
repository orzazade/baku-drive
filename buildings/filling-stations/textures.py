"""The pictures of this folder: 32 windows, the last 16 of them lit shops, and cast concrete for kerbs and plinths. Everything is computed. blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import darkpanes
shelves = darkpanes.shop
def calm(u, v, r): D = shelves(u, v, r); return .62*(.6*D.mean(2, keepdims=True)*np.array([1.04, 1., .92]) + .4*D)          # behind tinted glass the goods look dim and nearly without colour
darkpanes.shop = calm
darkpanes.make(os.path.join(here, 'textures'), seed=920, shops=range(16, 32))
