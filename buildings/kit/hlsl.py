"""Runs the body of a material's function (HLSL) here, with g++ in the place of the graphics card, to see what it gives and that it has no slip.
run(body, inputs, values, pictures={}, define=''): inputs as [('UV1', 2), ('T', 1)], values (n, sum of the widths), pictures name -> (height, width, 3). Gives (n, 3).
Doubles are an error (-Wdouble-promotion): Metal has none."""
import os, subprocess, tempfile
import numpy as np


def run(body, inputs, values, pictures={}, define=''):
    d = tempfile.mkdtemp(); here = os.path.dirname(os.path.abspath(__file__)); values = np.asarray(values, np.float32); wide = sum(w for _, w in inputs); assert values.shape[1] == wide; at = 0; arg = []
    for n, w in inputs: arg.append(f'v[{at}]' if w == 1 else f'float{w}(' + ', '.join(f'v[{at + i}]' for i in range(w)) + ')'); at += w
    sig = [f'float{w if w > 1 else ""} {n}' for n, w in inputs] + [f'const Texture2D &{n}, SamplerState {n}Sampler' for n in pictures]; read = ''.join(f'Texture2D {n}; {n}.h = {p.shape[0]}; {n}.w = {p.shape[1]}; {n}.d.resize({p.size}); f = fopen("{d}/{n}", "rb"); if (fread({n}.d.data(), 4, {p.size}, f) != {p.size}) return 2; fclose(f);\n' for n, p in pictures.items())
    for n, p in pictures.items(): np.asarray(p, '<f4').tofile(f'{d}/{n}')
    open(f'{d}/a.cpp', 'w').write(f'#include "{here}/hlsl.h"\n{define}\nstatic float3 f_({", ".join(sig)})\n{{\n{body}\n}}\nint main() {{ FILE *f; {read} std::vector<float> a({values.size}); f = fopen("{d}/in", "rb"); if (fread(a.data(), 4, a.size(), f) != a.size()) return 3; fclose(f); f = fopen("{d}/out", "wb"); for (size_t i = 0; i < a.size(); i += {wide}) {{ const float *v = &a[i]; float3 r = f_({", ".join(arg + [x for n in pictures for x in (n, "SamplerState()")])}); fwrite(&r, 4, 3, f); }} fclose(f); return 0; }}\n')
    values.tofile(f'{d}/in'); subprocess.run(['g++', '-O2', '-Wall', '-Werror=double-promotion', '-o', f'{d}/a', f'{d}/a.cpp'], check=True); subprocess.run([f'{d}/a'], check=True); return np.fromfile(f'{d}/out', '<f4').reshape(-1, 3)
