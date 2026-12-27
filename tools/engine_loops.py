# Cuts the loops of a car engine out of a recording that holds many steady speeds, for `BakuCarSound.cpp`. Reads the recording straight out of the zip it came in.
#   <python with numpy> tools/engine_loops.py ZIP PART-OF-NAME CYLINDERS          shows the steady parts: seconds, turns a minute, how sure
#   ... OUT-FOLDER NAME LEVEL second:rpm[:length] ...                             cuts a loop at each of these places, NAME_<turns>.wav, 48 kHz, one channel
import sys, os, wave, zipfile, struct, numpy as np
def read(zip, part):
    z = zipfile.ZipFile(zip); n = [i for i in z.namelist() if part in i][0]; b = z.open(n).read(); at = 12
    while at < len(b) - 8:
        k, s = b[at:at + 4], struct.unpack('<I', b[at + 4:at + 8])[0]
        if k == b'fmt ': _, ch, rate, _, _, bits = struct.unpack('<HHIIHH', b[at + 8:at + 24])
        if k == b'data': d = b[at + 8:at + 8 + s]; break
        at += 8 + s + (s & 1)
    if bits == 24: a = np.frombuffer(d[:len(d)//(3*ch)*3*ch], np.uint8).reshape(-1, 3).astype(np.int32); v = (a[:, 0] << 8 | a[:, 1] << 16 | a[:, 2] << 24).astype(np.float32)/2**31
    else: v = np.frombuffer(d, np.int16).astype(np.float32)/32768
    return n.split('/')[-1], v.reshape(-1, ch), rate
def speed(w, r, cyl, near=None, wide=.06):
    """Turns a minute of a short piece `w`: the comb of the firing and its halves that fits best. With `near` only close to it."""
    f = np.abs(np.fft.rfft(w*np.hanning(len(w)), 8*len(w))); hz = r/(8*len(w)); f = np.sqrt(f); f = f - np.convolve(f, np.ones(401)/401, 'same')
    turns = np.arange(700, 6600, 5.) if near is None else np.arange(near*(1 - wide), near*(1 + wide), 2.)
    fire = turns/60*cyl/2; s = 0
    for h, g in ((1, 1.), (2, .8), (3, .6), (4, .5), (.5, .45), (1.5, .3), (2.5, .25)): s = s + g*f[np.minimum((fire*h/hz + .5).astype(int), len(f) - 1)]
    # A comb of half the speed fits as well: its own firing has to be there too, between the teeth nothing.
    for h in (.75, 1.25, 1.75): s = s - .35*np.maximum(f[(fire*h/hz + .5).astype(int)], 0)
    i = int(np.argmax(s)); return turns[i], s[i]/(np.abs(s).mean() + 1e-9)
def main():
    name, v, rate = read(sys.argv[1], sys.argv[2]); cyl = float(sys.argv[3]); mono = v.mean(1); step = rate//4000; m = len(mono)//step; q = mono[:m*step].reshape(m, step).mean(1); r = rate/step
    if len(sys.argv) == 4:
        W = int(r*.7); H = int(r*.25); o = np.array([(i/r, *speed(q[i:i + W], r, cyl), 20*np.log10(np.sqrt((q[i:i + W]**2).mean()) + 1e-9)) for i in range(0, len(q) - W, H)]); s = 0; out = []
        for i in range(1, len(o) + 1):
            if i == len(o) or abs(o[i, 1]/np.median(o[s:i, 1]) - 1) > .025:
                if i - s >= 7: out.append(f'{o[s,0]:.0f}-{o[i-1,0]+.7:.0f}s {np.median(o[s:i,1]):.0f} ({o[s:i,2].mean():.1f}) {o[s:i,3].mean():.0f}dB')
                s = i
        print(name[:70], f'{len(mono)/rate:.0f} s'); print('  '.join(out)[:2300]); return
    to, kind, level = sys.argv[4], sys.argv[5], float(sys.argv[6]); os.makedirs(to, exist_ok=True)
    for spot in sys.argv[7:]:
        at, near, *long = (float(x) for x in spot.split(':')); long = long[0] if long else 3.
        # How the speed wanders inside the piece, then the piece is bent to one even speed: a loop that breathes in and out is heard at once.
        H = .1; T = np.arange(at, at + long + .5, H); W = .4
        s = np.array([speed(q[int(t*r):int((t + W)*r)], r, cyl, near, .04)[0] for t in T]); s = np.convolve(np.pad(s, 2, 'edge'), np.ones(5)/5, 'valid'); mean = float(np.median(s))
        fine = np.arange(int(at*rate), int((at + long + .5)*rate)); pace = np.interp(fine/rate, T + W/2, s)/mean; phase = np.concatenate([[0], np.cumsum(pace)[:-1]])
        x = np.interp(np.arange(0, phase[-1], rate/48000.), phase, mono[fine[0]:fine[0] + len(fine)])
        # Whole turns of all cylinders, and the end grows into the beginning.
        cycle = 48000*120/mean; fade = int(round(cycle*max(2, round(.25*48000/cycle)))); body = int(round(cycle*int((len(x) - fade)/cycle)))
        best = max(range(-int(cycle/2), int(cycle/2)), key=lambda d: float(np.dot(x[body - int(cycle) + d:body - int(cycle) + d + fade], x[:fade])) if body - int(cycle) + d + fade < len(x) else -1e9); end = body - int(cycle) + best
        g = np.linspace(0, 1, fade); loop = x[:end].copy(); a, b = x[end:end + fade], x[:fade]; like = max(0., float(np.dot(a, b)/np.sqrt(np.dot(a, a)*np.dot(b, b)))); loop[:fade] = (a*(1 - g) + b*g)/np.sqrt((1 - g)**2 + g**2 + 2*like*g*(1 - g))
        # A microphone at the exhaust hears nearly only the deep hum, which no laptop can play. The notes above it are the engine as well (its comb stands 5 to 14 dB out of the wind up to
        # 4,000 Hz, measured) and come forward. Done to the whole circle at once, so the seam stays closed.
        F = np.fft.rfft(loop); hz = np.maximum(np.arange(len(F))*48000/len(loop), 1); F *= 10**(np.interp(np.log2(hz), np.log2([20, 40, 80, 150, 250, 400, 800, 1600, 3000, 6000, 10000, 24000]), [-30, -14, -6, 0, 8, 12, 14, 13, 10, 2, -8, -30])/20); loop = np.fft.irfft(F, len(loop))
        loop -= loop.mean(); loop *= 10**(level/20)/np.sqrt((loop**2).mean()); top = abs(loop).max(); loop = np.where(abs(loop) > .8, np.sign(loop)*(.8 + .19*np.tanh((abs(loop) - .8)/.19)), loop)
        file = f'{to}/{kind}_{mean:.0f}.wav'; w = wave.open(file, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes((loop*32767).astype('<i2').tobytes()); w.close()
        print(f'{os.path.basename(file)}: {len(loop)/48000:.2f} s, speed {s.min():.0f} to {s.max():.0f}, seam alike {like:.2f}, top {top:.2f}')
main()
