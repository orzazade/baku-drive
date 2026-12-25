"""ring.py and curtain.py speak in the axes of the model, mason.py and carve.py in those of the wall at hand. While stones are laid on a wall (`mason.at`, `mason.warp`), pipes and lofts
given in the axes of the model must not be moved a second time: `lay` steps out of the wall for a moment. Imported first by build.py."""
import mason, ring
import curtain as cw
_lay = cw.lay


def lay(*a, **k):
    warp, here = mason.warp, mason.here[:]; mason.warp = None; mason.here[:] = here[:1]
    try: return _lay(*a, **k)
    finally: mason.warp = warp; mason.here[:] = here


cw.lay = ring.lay = lay
