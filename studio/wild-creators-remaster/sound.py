"""Soundtrack for the "Wild Creators" remaster -> sound.wav (48 kHz stereo).
New documentary score, jungle ambience and effects, cut to the shots of the source reel, with the narration
(isolated from the source audio, input/voice_isolated.mp3) cleaned up and mixed on top. Word times come from words.json.
Usage: python3 sound.py"""
import os, json, wave, subprocess, numpy as np
from scipy import signal
HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000
BEAT = 60 / 100; END = 53.625 + 4.0
CUTS = [0, 4, 8, 11, 16, 23, 27, 30, 36, 40, 45, 49, 53.625]
WD = [[w['text'], w['start'], w['end']] for w in json.load(open(os.path.join(HERE, 'words.json')))['words'] if w['type'] == 'word']
N = int((END + .05) * SR); rng = np.random.default_rng(9)
music = np.zeros((N, 2)); sfx = np.zeros((N, 2)); wet = np.zeros((N, 2))
# ---------- building blocks ----------
tt = lambda d: np.arange(int(d * SR)) / SR
mf = lambda m: 440 * 2 ** ((m - 69) / 12)
def filt(x, kind, fc, order=2):
    return signal.sosfilt(signal.butter(order, fc, kind, fs=SR, output='sos'), x)
def noise(d): return rng.standard_normal(int(d * SR))
def fade(x, a=.004, r=.01):
    n = len(x); e = np.ones(n); na, nr = min(n, int(a * SR)), min(n, int(r * SR))
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return x * e
def put(bus, x, t, gain=1., pan=0., send=0.):
    i = int(round(t * SR))
    if i >= N or i + len(x) <= 0: return
    if i < 0: x = x[-i:]; i = 0
    x = x[:N - i]; l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    st = np.stack([x * l, x * r], 1) * gain * 1.41
    bus[i:i + len(x)] += st
    if send: wet[i:i + len(x)] += st * send
def sweep(f0, f1, d, curve=1.):
    t = tt(d); f = f0 + (f1 - f0) * (t / d) ** curve; return np.sin(2 * np.pi * np.cumsum(f) / SR)
xpan = lambda x: float(np.clip((x - 540) / 540, -1, 1)) * .6

# ---------- drums / instruments ----------
def kick(v=1.):
    t = tt(.34); f = 46 + 95 * np.exp(-t * 34); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9.5)
    return fade((x + .25 * filt(noise(.34), 'high', 3000) * np.exp(-t * 320)) * v, .001, .04)
def clap(v=1.):
    t = tt(.2); e = sum(np.exp(-np.maximum(t - d, 0) * 85) * (t >= d) for d in (0, .011, .023)) * .5 + np.exp(-t * 26) * .5
    return fade(filt(filt(noise(.2), 'high', 900), 'low', 5200) * e * v * .6 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 60) * .15 * v, .001, .03)
def rim(v=1.):
    t = tt(.06); return fade((np.sin(2 * np.pi * 1650 * t) * .5 + np.sin(2 * np.pi * 830 * t) * .4) * np.exp(-t * 110) * v + filt(noise(.06), 'high', 4000) * np.exp(-t * 300) * .2 * v, .0005, .01)
def hat(v=1., d=.045):
    t = tt(d + .02); return fade(filt(noise(d + .02), 'high', 7200, 4) * np.exp(-t / d * 3.2) * v * .5, .0005, .01)
def shaker(v=1.):
    t = tt(.09); return fade(filt(filt(noise(.09), 'high', 4500), 'low', 9500) * np.sin(np.pi * np.minimum(t / .09, 1)) ** 2 * v * .32, .002, .01)
def bass(m, d, v=1.):
    t = tt(d + .08); f = mf(m); x = np.sin(2 * np.pi * f * t) + .35 * np.tanh(3 * np.sin(2 * np.pi * f * t)) + .12 * np.sin(4 * np.pi * f * t)
    e = np.minimum(t / .008, 1) * np.exp(-t * 1.6) * (1 - np.clip((t - d) / .08, 0, 1))
    return filt(x * e, 'low', 420) * v * .55
def rhodes(m, d, v=1.):
    t = tt(d + .5); f = mf(m)
    x = np.sin(2 * np.pi * f * t + 1.5 * np.exp(-t * 5) * np.sin(2 * np.pi * f * t)) + .16 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 13) + .3 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 4)
    e = np.minimum(t / .006, 1) * np.exp(-t * 2.0) * (1 - np.clip((t - d) / .5, 0, 1)) * (1 + .12 * np.sin(2 * np.pi * 4.6 * t))
    return filt(x * e, 'low', 3200) * v * .2
def pad(ms, d, v=1., att=.6, rel=1.2, cut=1100):
    t = tt(d + rel); x = np.zeros(len(t))
    for m in ms:
        for det in (-.07, 0, .08):
            f = mf(m + det); x += signal.sawtooth(2 * np.pi * f * t + rng.uniform(0, 6)) * .33
    e = np.clip(t / att, 0, 1) ** 1.5 * (1 - np.clip((t - d) / rel, 0, 1)) ** 1.6
    return filt(x, 'low', cut, 3) * e * v * .055 / max(1, len(ms) / 4)
def bell(f, d=1.2, v=1.):
    t = tt(d); x = np.sin(2 * np.pi * f * t) * np.exp(-t * 5 / d * 1.4) + .4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 11 / d * 1.4) + .2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 20 / d * 1.4)
    return fade(x * v * .3, .002, .05)
def pluck(m, v=1.):
    t = tt(.5); f = mf(m); x = (np.sin(2 * np.pi * f * t) + .5 * np.sin(4 * np.pi * f * t) * np.exp(-t * 9)) * np.exp(-t * 7.5)
    return fade(x * v * .2, .003, .05)

F9 = [53, 57, 60, 64, 67]; CE = [52, 55, 60, 62, 67]; DM9 = [50, 53, 57, 60, 64]; BB7 = [46, 58, 62, 65, 69]; CADD = [48, 55, 60, 64, 67]
def groove(t0, t1, bars, full=False, vol=1.):
    """bars: list of (chord, bass midi), one per 4 beats, looping; 16th-step sequencer between t0 and t1."""
    st = BEAT / 4; n = 0
    while True:
        t = t0 + n * st
        if t >= t1 - .01: break
        s = n % 16; ch, bm = bars[(n // 16) % len(bars)]; sw = .014 if s % 2 else 0   # light swing on off 16ths
        if s in ((0, 7, 10) if full else (0, 10)): put(music, kick(1 if s == 0 else .8), t, .95 * vol)
        if s in (4, 12): put(music, clap(1) if full else rim(1), t, (.6 if full else .5) * vol, .08, .12)
        if full:
            put(music, hat(.9 if s % 4 == 2 else .5 if s % 2 == 0 else .28), t + sw, .5 * vol, .25)
            if s == 14: put(music, hat(.8, .16), t, .4 * vol, .25)
            if s % 4 == 3: put(music, shaker(.8), t + sw, .5 * vol, -.3)
        elif s % 2 == 0: put(music, hat(.75 if s % 4 == 2 else .4), t, .42 * vol, .25)
        if s in (0, 6, 11): put(music, bass(bm if s != 11 else bm + (12 if full else 0), st * (5 if s == 0 else 3), 1 if s == 0 else .75), t, .95 * vol)
        if s == 0:
            for i, m in enumerate(ch): put(music, rhodes(m, BEAT * 2.2, .95), t + i * .012, vol, (i - 2) * .16, .2)
        if s == 10:
            for i, m in enumerate(ch[1:]): put(music, rhodes(m, BEAT * .8, .6), t + i * .008, vol, (i - 1.5) * .2, .2)
        if full and s in (2, 5, 8, 13):
            mel = {2: ch[-1] + 12, 5: ch[-2] + 12, 8: ch[-1] + 12, 13: ch[2] + 12}[s]; put(music, pluck(mel, .8), t, .6 * vol, .3 if s % 2 else -.3, .35)
        n += 1


# ---------- SFX helpers (Ep. 5) ----------

def buzz(d=.26, f=158):
    t = tt(d); x = np.tanh(4 * np.sin(2 * np.pi * f * t)) * (.5 + .5 * signal.square(2 * np.pi * 29 * t))
    return fade(filt(x, 'band', [90, 900]) * .5 + filt(noise(d), 'high', 2500) * .03, .01, .04)
def ping(f, v=1.):
    return np.concatenate([bell(f, .22, v), np.zeros(1)])
def pop(f0, f1, d=.12, v=1.):
    t = tt(d); return fade(sweep(f0, f1, d, .5) * np.exp(-t * 26) * v * .5, .002, .02)
def whoosh(d, f0, f1, f2, v=1.):
    n = noise(d); t = tt(d); out = np.zeros(len(t)); seg = 12
    for i in range(seg):                                   # crude time-varying band-pass
        a, b_ = int(i * len(t) / seg), int((i + 1) * len(t) / seg); k = (i + .5) / seg
        fc = f0 + (f1 - f0) * k * 2 if k < .5 else f1 + (f2 - f1) * (k - .5) * 2
        w = np.zeros(len(t)); w[a:b_] = 1; w = np.convolve(w, np.hanning(int(len(t) / seg) | 1) / (len(t) / seg / 2), 'same')
        out += filt(n, 'band', [fc * .6, fc * 1.6]) * np.clip(w, 0, 1)
    return out * np.sin(np.pi * t / d) ** 2 * v * .35
def thud(f0=95, f1=44, d=.3, v=1., body=.5):
    t = tt(d); return fade((sweep(f0, f1, d, .5) * np.exp(-t * 11) + filt(noise(d), 'low', 500) * np.exp(-t * 40) * body) * v, .001, .05)
def breath(d, lo, hi, v=1.):
    t = tt(d); return filt(noise(d), 'band', [lo, hi]) * (np.minimum(t / (.3 * d), 1) ** 1.5) * np.exp(-np.maximum(t - .3 * d, 0) * 5.5) * v * .22
def step(v=1., f=105): return thud(f, f * .6, .09, v * .5, .9)
def tick(f=2100, v=1.):
    t = tt(.05); return fade((np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.5 * t)) * np.exp(-t * 120) * v * .3, .0005, .01)


# ---------- night / horror sounds ----------
def payal(v=1., n=9):
    out = np.zeros(int(.5 * SR))
    for k in range(n):
        f = rng.uniform(3200, 7600); d0 = rng.uniform(0, .07); x = bell(f, rng.uniform(.18, .34), rng.uniform(.4, 1.))
        i = int(d0 * SR); out[i:i + len(x)] += x[:len(out) - i]
    return out * v * .8
def creak(d=.7, f0=300, v=1.):
    t = tt(d); f = f0 + 170 * np.sin(np.pi * t / d * .9) + 26 * np.sin(2 * np.pi * 6.5 * t)
    cr = signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(34 + 16 * np.sin(2 * np.pi * 3 * t)) / SR)) ** 2
    return fade((filt(cr, 'band', [600, 1100]) + .6 * filt(cr, 'band', [1700, 2600])) * np.sin(np.pi * t / d) ** .8 * .09 * v, .03, .1)
def howl(d=2.4, f=560, v=1.):
    t = tt(d); fr = f * (.78 + .26 * np.sin(np.pi * np.minimum(t / (d * .45), 1) / 2) - .14 * np.clip((t - d * .6) / (d * .4), 0, 1)) * (1 + .012 * np.sin(2 * np.pi * 5.2 * t))
    ph = 2 * np.pi * np.cumsum(fr) / SR; x = np.sin(ph) + .35 * np.sin(2 * ph) + .12 * np.sin(3 * ph)
    e = np.minimum(t / .35, 1) * (1 - np.clip((t - d * .7) / (d * .3), 0, 1)) ** 1.5
    return filt(x * e, 'band', [300, 2600]) * v * .12
def cricket_bed(t0, t1, v=1.):
    for j in range(int((t1 - t0) * 3.2)):
        st = t0 + rng.uniform(0, t1 - t0); f = rng.choice([4300, 4650, 5100]); pan = rng.uniform(-.8, .8)
        for k in range(3):
            tc = tt(.045); x = np.sin(2 * np.pi * f * tc) * np.sin(np.pi * tc / .045) ** 2 * (.5 + .5 * np.sin(2 * np.pi * 280 * tc))
            if st + k * .065 < t1: put(sfx, x * .05 * v, st + k * .065, 1, pan, .2)
def wind(d, v=1.):
    t = tt(d); x = filt(noise(d), 'low', 420) * (.55 + .45 * np.sin(2 * np.pi * .13 * t + 1) * np.sin(2 * np.pi * .31 * t))
    return x * v * .1
def drone(d, f=55, v=1., att=2.):
    t = tt(d); x = np.zeros(len(t))
    for ff in (f, f * 1.06, f * 1.5, f * 2.02): x += signal.sawtooth(2 * np.pi * ff * t + rng.uniform(0, 6)) * .25
    x = filt(x, 'low', 260, 3) + .5 * np.sin(2 * np.pi * f / 2 * t)
    return x * np.clip(t / att, 0, 1) ** 2 * v * .12
def heart(v=1.):
    return np.concatenate([thud(62, 38, .16, v, .2), np.zeros(int(.12 * SR)), thud(54, 34, .16, v * .7, .2)])
def screech(d, v=1.):
    t = tt(d); x = np.zeros(len(t))
    for ff in (1830, 1902, 1991, 2120): x += signal.sawtooth(2 * np.pi * ff * (1 + .02 * t / d) * t + rng.uniform(0, 6))
    x = filt(x, 'band', [1200, 5200]) * (.6 + .4 * np.sin(2 * np.pi * 9 * t)) * (t / d) ** 2.2
    return x * v * .035
def lamp_hum(d, v=1.):
    t = tt(d); return (np.tanh(3 * np.sin(2 * np.pi * 100 * t)) * .5 + .2 * np.sin(2 * np.pi * 300 * t)) * v * .012

# ---------- this reel ----------
def W(txt, n=0):
    c = 0
    for w in WD:
        if w[0].lower().rstrip('.,?!"') == txt.lower():
            if c == n: return w[1]
            c += 1
    raise KeyError(txt)
def bird(f0=3200, v=1.):
    out = []
    for k in range(int(rng.integers(2, 5))):
        d = rng.uniform(.06, .14); t = tt(d); f = f0 * rng.uniform(.85, 1.2) * (1 + .35 * np.sin(np.pi * t / d)) 
        out.append(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 2); out.append(np.zeros(int(rng.uniform(.04, .12) * SR)))
    return np.concatenate(out) * v * .06
def birds(t0, t1, density=1.):
    for k in range(int((t1 - t0) * 1.4 * density)):
        put(sfx, bird(rng.choice([2600, 3300, 4100, 5200])), rng.uniform(t0, t1 - .5), 1., rng.uniform(-.8, .8), .3)
def tom(f=90, v=1.): return thud(f * 1.6, f, .35, v, .35)
def rumble(d, v=1.):
    t = tt(d); return filt(noise(d), 'low', 160) * (.6 + .4 * np.sin(2 * np.pi * 7 * t) ** 2) * np.minimum(t / .6, 1) * v * .5
def leaves(d, v=1.):
    t = tt(d); return filt(noise(d), 'band', [1500, 7000]) * (np.abs(np.sin(2 * np.pi * 11 * t)) ** 3) * np.sin(np.pi * t / d) * v * .14
def deflate(v=1.):
    d = 1.1; t = tt(d); f = 520 * (1 - .75 * (t / d) ** .8) * (1 + .06 * np.sin(2 * np.pi * 17 * t))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * .5 + filt(noise(d), 'band', [600, 3000]) * .25
    return fade(x * (1 - t / d) ** .6 * v * .5, .01, .08)
MOTIF = [72, 76, 79, 81, 79, 76]
def motif(t0, n, step, root=0, v=1., pan=.2):
    for k in range(n): put(music, pluck(MOTIF[k % 6] + root, .9), t0 + k * step, .55 * v, pan * (1 if k % 2 else -1), .35)
F9 = [53, 57, 60, 64, 67]; DM9 = [50, 53, 57, 60, 64]; BB7 = [46, 58, 62, 65, 69]; CE = [52, 55, 60, 62, 67]; AM = [45, 52, 57, 60, 64]

# ambience: wind, birds, insects through the "wild" parts
put(sfx, wind(END, .6), 0, 1., -.2)
birds(0, 8, 1.4); birds(30, 36, 1.); birds(40, 53, 1.6)
cricket_bed(27, 30.5, 1.2)
# 0-8: warm documentary opening
put(music, pad(F9, 8.4, .9, att=1.5, rel=.8, cut=1200), 0, 1, 0, .3)
motif(.4, 12, BEAT / 2); motif(4.2, 12, BEAT / 2, 0, .9)
put(sfx, bell(mf(91), 1.2, .4), W('light') + .1, .5, .3, .6)
# 8-16: being watched, the hunter
put(music, drone(8.5, 49, 1., att=1.5), 8.2, 1., 0, .25)
put(music, pad(AM, 8, .9, att=1., rel=.6, cut=800), 8.2, 1, 0, .3)
k = 0
while 11.0 + k * BEAT < 16.2:
    put(music, tom(70 if k % 2 else 82, .9), 11.0 + k * BEAT, .8, 0); k += 1
put(sfx, leaves(.8, .9), 8.4, .7, -.3)
# 16-23: the stampede
put(sfx, rumble(7.2, 1.2), 16.0, 1., 0, .2)
k = 0
while 16.0 + k * BEAT / 2 < 23.0:
    put(music, tom(76 if k % 4 else 60, 1.0 if k % 4 == 0 else .7), 16.0 + k * BEAT / 2, .85, (k % 3 - 1) * .3); k += 1
put(music, pad(DM9, 7, 1., att=.8, rel=.2, cut=1400), 16.0, 1, 0, .25)
put(sfx, whoosh(.6, 300, 2400, 900, 1.), 20.85, .8, .2, .2)                # the leap
put(sfx, fade(filt(noise(1.2), 'band', [300, 2500]) * np.linspace(0, 1, int(1.2 * SR)) ** 2 * .3, .02, .02), W('easy') - .9, 1., 0, .3)
# 23-30: not real, the deflate, the tumbleweed silence
put(sfx, deflate(1.), 24.6, .9, .2, .2)
put(sfx, wind(3.0, 1.4), 27.0, .9, .4)
put(sfx, leaves(1.4, .5), 27.9, .6, .6)
# 30-40: the guide in the trees
put(music, pad([57, 64, 69, 71, 76], 6.2, 1., att=1.5, rel=.5, cut=1600), 30.0, 1, 0, .4)
for j, m in enumerate([88, 91, 95, 100]): put(sfx, bell(mf(m), 1.3, .35), 32.6 + j * .22, .5, -.4 + j * .25, .7)
put(sfx, bell(mf(100), 1.1, .5), 34.2, .55, .4, .6); put(sfx, tick(3200, .5), 34.2, .4, .4)        # glint
put(music, pad(F9, 4.2, .9, att=.6, rel=.4, cut=1200), 36.0, 1, 0, .3)
put(sfx, leaves(.9, 1.2), 37.0, .8, .2); put(sfx, whoosh(.5, 500, 1800, 600, .9), 37.2, .7, .1)
put(sfx, thud(130, 70, .2, .9, .8), 37.9, .9, 0, .2)                     # monk lands
put(sfx, tick(1700, .7), 38.9, .6, .3)                                    # the point
# 40-45: the real audience (warm)
put(music, pad(F9 + [72], 5.4, 1., att=.8, rel=.6, cut=1500), 40.0, 1, 0, .35)
for i, m in enumerate(F9): put(music, rhodes(m, 2.4, .9), 40.05 + i * .05, 1., (i - 2) * .16, .3)
motif(41.0, 8, BEAT / 2, 0, .8)
# 45-53.6: one post later, the joyful groove, then the sunset resolve
put(music, kick(1.), 45.0, .9); put(music, clap(.8), 45.0, .45, 0, .3)
groove(45.0, 49.0, [(F9, 41), (CE, 40)], full=True, vol=.9)
put(music, pad(BB7, 2.4, 1., att=.4, rel=.6, cut=1400), 49.0, 1, 0, .35)
put(music, pad([48, 55, 60, 64, 67, 72], END - 51.2 - .3, 1.2, att=.8, rel=1.2, cut=1500), 51.2, 1, 0, .4)
for i, m in enumerate([48, 55, 64, 67, 72]): put(music, rhodes(m, 2.6, 1.), 49.1 + i * .06, 1., (i - 2) * .2, .4)
e0 = CUTS[-1]
put(music, bass(41, BEAT * 3, 1), e0, 1.); put(music, kick(.8), e0, .8)
for i, m in enumerate([53, 60, 69, 76, 79]): put(music, rhodes(m, 2.4, 1.), e0 + .55 + i * .09, 1., (i - 2) * .2, .4)
put(sfx, pop(520, 780, .1, .8), e0 + 1.3, .6, 0, .3)
# a soft whoosh on every cut
for c in CUTS[1:]: put(sfx, whoosh(.3, 500, 2000, 900, .6), c - .12, .45, 0, .15)

# ---------- narration ----------
tmpw = os.path.join(HERE, 'input', 'voice_48k.wav')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(HERE, 'input', 'voice_isolated.mp3'), '-ac', '1', '-ar', str(SR), '-af',
                'highpass=f=70,equalizer=f=3000:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=2.5:attack=10:release=150:makeup=3,alimiter=limit=0.9', tmpw], check=True)
with wave.open(tmpw) as w: vo = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float64) / 32768
vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]; vo = vo / max(1e-9, np.sqrt((vo[np.abs(vo) > .01] ** 2).mean())) * .1
env = np.convolve((np.abs(vo) > .006).astype(float), np.ones(int(.3 * SR)) / int(.3 * SR), 'same'); env = np.clip(env * 3, 0, 1)
music *= .72 * (1 - .6 * env)[:, None]; sfx *= .85 * (1 - .35 * env)[:, None]
wet[:, 0] += vo * .05; wet[:, 1] += vo * .05
music += np.stack([vo, vo], 1) * 1.9 / .82
# ---------- reverb + master ----------
ir_t = tt(1.5); ir = np.stack([filt(rng.standard_normal(len(ir_t)), 'low', 5200) * np.exp(-ir_t / .32) for _ in range(2)], 1); ir[:int(.012 * SR)] = 0
rev = np.stack([signal.fftconvolve(wet[:, c], ir[:, c])[:N] for c in range(2)], 1) * .028
mix = music * .82 + sfx * .95 + rev
mix += np.stack([filt(rng.standard_normal(N), 'band', [120, 1800]) for _ in range(2)], 1) * .0012     # faint room tone so silences feel alive
mix = np.stack([filt(mix[:, c], 'high', 28) for c in range(2)], 1)
env = np.ones(N); nf = int(.9 * SR); env[-nf:] = np.linspace(1, 0, nf) ** 1.5; env[:int(.01 * SR)] = np.linspace(0, 1, int(.01 * SR)); mix *= env[:, None]
mix = np.tanh(mix * 1.5 / max(1e-9, np.percentile(np.abs(mix), 99.9))) * .84
print('peak %.3f  rms %.3f' % (np.abs(mix).max(), np.sqrt((mix ** 2).mean())))
with wave.open(os.path.join(HERE, 'sound.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes())
print('wrote sound.wav', round(N / SR, 2), 's')
