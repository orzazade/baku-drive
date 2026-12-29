"""Mixes the sound of the trailer: music cut on the bar, sea and wind, hits, and the car's own voice from every take. Needs numpy (Blender brings it).
   <blender's python> tools/film/sound.py <music.wav> <folder of the takes> <out.wav>. The cut itself is tools/film/cut.json, written by tools/film/cut.py."""
import json, os, subprocess, sys, wave
import numpy as np
SR = 48000
music, takes, out = sys.argv[1:4]
here = os.path.dirname(os.path.abspath(__file__)); cut = json.load(open(here + '/cut.json')); BAR = cut['bar']
total = int(cut['seconds'] * SR); mix = np.zeros((total, 2)); rnd = np.random.default_rng(7)

def read(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
def put(sound, at, gain=1.0, pan=0.0):
    if sound.ndim == 1: sound = np.stack([sound * np.cos((pan + 1) * np.pi / 4) * 1.414, sound * np.sin((pan + 1) * np.pi / 4) * 1.414], 1)
    a = int(at * SR); s = sound[max(0, -a):]; a = max(a, 0); n = min(len(s), total - a)
    if n > 0: mix[a:a + n] += s[:n] * gain
def fade(s, up=0.005, down=0.005):
    s = s.copy(); a, b = int(up * SR), int(down * SR); shape = (lambda v: v[:, None]) if s.ndim == 2 else (lambda v: v)
    if a: s[:a] *= shape(np.sin(np.linspace(0, np.pi / 2, a)))
    if b: s[-b:] *= shape(np.cos(np.linspace(0, np.pi / 2, b)))
    return s
def band(n, low, high, tilt=0.0):
    """Noise between two notes; they may change over time only by mixing several."""
    f = np.fft.rfftfreq(n, 1 / SR); s = np.fft.rfft(rnd.standard_normal(n)); k = 1 / (1 + (low / np.maximum(f, 1e-3)) ** 4) / (1 + (f / high) ** 4); s *= np.sqrt(k) * np.maximum(f, 20) ** tilt
    v = np.fft.irfft(s, n); return v / (np.abs(v).max() + 1e-9)
def sweep(long, a, b, shape):
    """Noise that rises or falls from a to b Hz."""
    n = int(long * SR); t = np.linspace(0, 1, n); v = np.zeros(n); steps = np.geomspace(a, b, 12)
    for i, f in enumerate(steps): v += band(n, f * 0.75, f * 1.35) * np.exp(-((t - i / 11) / 0.11) ** 2)
    return v / np.abs(v).max() * shape(t)
def boom(long=2.6, top=78, low=34):
    t = np.arange(int(long * SR)) / SR; f = low + (top - low) * np.exp(-t * 9); v = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.9)
    v += 0.5 * band(len(t), 60, 900) * np.exp(-t * 16); return np.tanh(v * 1.8) * 0.8

def median(m, wide):
    return np.median(np.lib.stride_tricks.sliding_window_view(np.pad(m, ((wide // 2, wide // 2), (0, 0)), 'reflect'), wide, 0), axis=-1)
def calm(s):
    """The same music without its drums: strings and piano stay, a little darker and with a hall around them. No note may be louder than it mostly is in the 0.7 s around it, so a hit is gone and the rest holds still (a mask that follows the hits would bubble like water)."""
    n, h = 4096, 1024; win = np.hanning(n + 1)[:-1]; out = np.zeros((len(s) + 2 * n, 2)); f = np.fft.rfftfreq(n, 1 / SR); dark = 1 / (1 + (f / 2000) ** 4)
    for c in (0, 1):
        x = np.pad(s[:, c], n); S = np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x, n)[::h] * win, axis=1); M = np.abs(S)
        y = np.fft.irfft(S * np.minimum(1, median(M, 31) / (M + 1e-9)) * dark, n, axis=1) * win / 1.5
        for i, v in enumerate(y): out[i * h:i * h + n, c] += v
        hall = rnd.standard_normal(int(2.4 * SR)) * np.exp(-np.arange(int(2.4 * SR)) / SR * 2.6); hall /= np.sqrt((hall ** 2).sum()); k = 1 << (len(out) + len(hall)).bit_length()
        out[:, c] += 0.45 * np.fft.irfft(np.fft.rfft(out[:, c], k) * np.fft.rfft(hall, k), k)[:len(out)]
    return out[n:-n]

song = read(music)
# Music: [where in the film, where in the song, how long, louder, soft start, soft end, parts without drums], all in seconds.
# A part without drums: [from, to (in the film), how long the drums take to go, to come back, how loud it is]. The song runs on under it, so there is no cut to hear.
for at, start, long, gain, up, down, *quiet in cut['music']:
    a = int(start * SR); s = song[a:a + int(long * SR)].copy(); t = np.arange(len(s)) / SR + at
    for begin, end, go, back, loud in (quiet[0] if quiet else []):
        i, j = max(0, int((begin - at) * SR)), min(len(s), int((end - at) * SR)); q = t[i:j]; soft = calm(song[max(0, a + i - SR):a + j + SR])[min(SR, a + i):][:j - i]
        m = np.clip((q - begin) / max(go, 1e-3), 0, 1); m = m * m * (3 - 2 * m); m = np.minimum(m, 1 - np.clip(1 - (end - q) / back, 0, 1) ** 3); s[i:j] = s[i:j] * (1 - m)[:, None] + soft * (m * loud)[:, None]
    put(fade(s, up, down), at, gain)

# Sea and wind of the quiet part
for at, long, gain in cut['sea']:
    n = int(long * SR); t = np.arange(n) / SR
    for side in (-0.6, 0.6):
        swell = sum(np.clip(np.sin(2 * np.pi * (t / p) + q), 0, 1) ** 3 for p, q in ((5.3, rnd.uniform(0, 6)), (7.1, rnd.uniform(0, 6)), (3.7, rnd.uniform(0, 6)))) / 1.6
        put(fade(band(n, 250, 3800, -0.35) * (0.25 + swell) + 0.5 * band(n, 60, 420) * (0.5 + 0.4 * np.sin(2 * np.pi * t / 9.0 + side)), 1.5, 1.2), at, gain, side)

for kind, at, gain in cut['hits']:
    if kind == 'boom': put(boom(), at, gain)
    if kind == 'whoosh': put(fade(sweep(0.75, 350, 4200, lambda t: np.exp(-((t - 0.62) / 0.2) ** 2)), 0.02, 0.05), at - 0.46, gain, rnd.uniform(-0.4, 0.4))
    if kind == 'rise': put(fade(sweep(3.4, 200, 7000, lambda t: t ** 2.4), 0.05, 0.02), at - 3.4, gain)
    if kind == 'strike': put(fade(sweep(0.2, 600, 5200, lambda t: t ** .5 * (1 - t) ** .3), 0.004, 0.05), at, gain, 0.1); put(boom(0.5, 160, 90), at + .13, gain * .5)      # a pen goes through a word
    if kind == 'down': put(fade(sweep(1.6, 3000, 90, lambda t: (1 - t) ** 1.5), 0.01, 0.1), at, gain)

# The car. A take that is seen from the side of the road gets louder and higher as it comes, and the other way round as it goes.
for shot in cut['shots']:
    file = '%s/%s.wav' % (takes, shot['take'])
    if not shot.get('car') or not os.path.exists(file): continue
    v = read(file)[:, 0]
    if shot.get('pass'):
        speed, meet, side = shot['pass']; t = np.arange(len(v)) / SR; x = speed / 3.6 * (t - meet); d = np.hypot(x, side)
        pitch = 1 / (1 + (speed / 3.6 * x / d) / 343); v = np.interp(np.cumsum(pitch), np.arange(len(v)), v) * (1 / (1 + (d / 9) ** 1.3)) * 1.6
    a = int(shot['from'] * SR); long = shot['long'] + shot.get('tail', 0.12); put(fade(v[a:a + int(long * SR)], 0.03, 0.14), shot['at'], shot['car'], shot.get('pan', 0.0))

for file, at, gain in cut.get('extra', []): put(read(here + '/../../' + file), at, gain)
mix = np.tanh(mix * 0.9) / np.tanh(0.9)
peak = np.abs(mix).max(); mix = mix / max(peak, 1e-9) * 0.89
with wave.open(out, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes())
print('SOUND OK: %.1f s, peak before %.2f' % (total / SR, peak))
