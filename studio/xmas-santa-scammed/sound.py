"""Soundtrack for "Santa Got Scammed" -> sound.wav (48 kHz stereo). Everything is synthesised here, so there is nothing to license:
- music: "Shchedryk" (Leontovych, 1916) and "Jingle Bells" (Pierpont, 1857), both public domain, in our own arrangement
- voices: each character "speaks" in formant-synthesised babble that follows the caption text
Timing comes from cues.json (python3 render.py cues).
Default output has NO voices (music + effects, slightly lower under the dialogue so a voice-over fits). `--babble` adds the babble voices."""
import json, os, re, sys, wave, numpy as np
from scipy import signal
HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000
CU = json.load(open(os.path.join(HERE, 'cues.json'))); T0 = CU['T0']; END = CU['END']; LINES = CU['LINES']; DUR = dict(CU['DUR'])
N = int(END * SR); rng = np.random.default_rng(12)
music, sfx, wet, vox = (np.zeros((N, 2)) for _ in range(4))
tt = lambda d: np.arange(int(d * SR)) / SR
mf = lambda m: 440 * 2 ** ((m - 69) / 12)
filt = lambda x, k, fc, o=2: signal.sosfilt(signal.butter(o, fc, k, fs=SR, output='sos'), x)
noise = lambda d: rng.standard_normal(int(d * SR))
def fade(x, a=.004, r=.01):
    n = len(x); e = np.ones(n); na, nr = min(n, int(a * SR)), min(n, int(r * SR))
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return x * e
def put(bus, x, t, g=1., pan=0., send=0.):
    i = int(round(t * SR))
    if i >= N or i < 0: return
    x = x[:N - i]; st = np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * g * 1.41
    bus[i:i + len(x)] += st
    if send: wet[i:i + len(x)] += st * send
def line(who, shot, k=0): return [l for l in LINES if l['shot'] == shot and l['s'] == who][k]

# ---------- instruments ----------
def kick(v=1.):
    t = tt(.34); f = 46 + 95 * np.exp(-t * 34); return fade((np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9.5) + .25 * filt(noise(.34), 'high', 3000) * np.exp(-t * 320)) * v, .001, .04)
def clap(v=1.):
    t = tt(.2); e = sum(np.exp(-np.maximum(t - d, 0) * 85) * (t >= d) for d in (0, .011, .023)) * .5 + np.exp(-t * 26) * .5
    return fade(filt(filt(noise(.2), 'high', 900), 'low', 5200) * e * v * .6, .001, .03)
def snap(v=1.):
    t = tt(.12); return fade(filt(noise(.12), 'band', [1500, 3800]) * np.exp(-t * 70) * v * .9 + np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 120) * .3 * v, .0005, .02)
def hat(v=1., d=.045):
    t = tt(d + .02); return fade(filt(noise(d + .02), 'high', 7200, 4) * np.exp(-t / d * 3.2) * v * .5, .0005, .01)
def celesta(m, v=1., d=1.1):
    t = tt(d); f = mf(m); x = np.sin(2 * np.pi * f * t) * np.exp(-t * 4) + .45 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 13) + .18 * np.sin(2 * np.pi * f * 8.1 * t) * np.exp(-t * 26)
    return fade(x * v * .26, .002, .1)
def pizz(m, v=1., d=.55):
    t = tt(d); f = mf(m); x = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (6 + 5 * k)) / k for k in range(1, 7)); return fade(x * v * .3, .002, .05)
def upright(m, v=1., d=.5):
    t = tt(d); f = mf(m) * (1 + .01 * np.exp(-t * 40)); ph = 2 * np.pi * np.cumsum(f) / SR
    return fade(filt((np.sin(ph) + .5 * np.sin(2 * ph) * np.exp(-t * 6) + .25 * np.sin(3 * ph) * np.exp(-t * 12)) * np.exp(-t * 3.2), 'low', 1100) * v * .5 + filt(noise(d), 'low', 900) * np.exp(-t * 90) * .1 * v, .003, .06)
def strings(ms, d, v=1., att=.05, rel=.25, cut=2600, trem=0):
    t = tt(d + rel); x = np.zeros(len(t))
    for m in ms:
        for det in (-.08, .0, .07): x += signal.sawtooth(2 * np.pi * mf(m + det) * t + rng.uniform(0, 6) + .15 * np.sin(2 * np.pi * 5.4 * t + rng.uniform(0, 6)))
    e = np.clip(t / att, 0, 1) * (1 - np.clip((t - d) / rel, 0, 1)) ** 1.5
    if trem: e *= .55 + .45 * np.sin(2 * np.pi * trem * t)
    return filt(filt(x, 'low', cut, 3), 'high', 120) * e * v * .05 / max(1, len(ms) ** .6)
def brass(m, d, v=1.):
    t = tt(d + .12); f = mf(m); e = np.clip(t / .03, 0, 1) * (1 - np.clip((t - d) / .12, 0, 1)); x = sum(np.sin(2 * np.pi * f * k * t) / k ** (1.1 + 1.2 * np.exp(-t * 14)) for k in range(1, 11)); return fade(x * e * v * .17, .004, .03)
def sleighbells(v=1., d=.16):
    t = tt(d); x = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) for f in rng.uniform(3600, 9000, 14)); return fade((x * .07 + filt(noise(d), 'high', 6500) * .22) * np.exp(-t * 24) * v, .002, .03)
def bell(f, d=1.2, v=1.):
    t = tt(d); return fade((np.sin(2 * np.pi * f * t) * np.exp(-t * 5 / d) + .4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 11 / d) + .2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 20 / d)) * v * .3, .002, .05)
def boom(v=1., f=52, d=1.4):
    t = tt(d); return fade((np.sin(2 * np.pi * np.cumsum(f * (.55 + .9 * np.exp(-t * 7))) / SR) * np.exp(-t * 3.2) + filt(noise(d), 'low', 260) * np.exp(-t * 8) * .9) * v, .001, .1)
def braam(d=1.3, v=1.):
    t = tt(d); x = sum(signal.sawtooth(2 * np.pi * f * t + rng.uniform(0, 6)) for f in (55, 55.4, 82.4, 110.3, 116.5)); return fade(filt(np.tanh(x * .8), 'low', 1400) * np.exp(-t * 2.2) * v * .33, .01, .2)
def thud(f0=95, f1=44, d=.3, v=1., body=.5):
    t = tt(d); f = f0 + (f1 - f0) * (t / d) ** .5; return fade((np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11) + filt(noise(d), 'low', 700) * np.exp(-t * 40) * body) * v, .001, .05)
def tick(f=2100, v=1.):
    t = tt(.05); return fade((np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.5 * t)) * np.exp(-t * 120) * v * .3, .0005, .01)
def whoosh(d, f0, f1, v=1.):
    n = noise(d); t = tt(d); out = np.zeros(len(t)); s = 14; hop = len(t) / s; idx = np.arange(len(t))
    for i in range(s): out += filt(n, 'band', [f0 * (f1 / f0) ** (i / s) * .6, f0 * (f1 / f0) ** (i / s) * 1.6]) * np.clip(1 - np.abs(idx - (i + .5) * hop) / hop, 0, 1)
    return out * np.sin(np.pi * t / d) ** 2 * v * .4
def paper(v=1.):
    d = rng.uniform(.04, .1); t = tt(d); return fade(filt(noise(d), 'band', [1200, 7000]) * np.sin(np.pi * t / d) ** .6 * v * .3, .002, .01)
def creak(d=.45, v=1.):
    t = tt(d); f = 260 + 220 * t / d + 24 * np.sin(2 * np.pi * 7 * t); return fade(filt(signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) * (.5 + .5 * np.sin(2 * np.pi * 34 * t)) ** 2, 'band', [600, 2400]) * np.sin(np.pi * t / d) * .16 * v, .02, .05)

# ---------- character voices ----------
VOW = {'a': (760, 1250, 2550), 'e': (500, 1800, 2500), 'i': (340, 2150, 2900), 'o': (480, 860, 2450), 'u': (340, 900, 2300), 'y': (320, 2100, 2800)}
#          f0, formant scale, tremble, gain, pan
CAST = {'santa': (104, .9, .035, 1.15, -.1), 'monk': (138, 1., .008, 1., .12), 'elf': (330, 1.36, .02, .8, -.3), 'nani': (228, 1.16, .03, .95, 0)}
def syllable(f0a, f0b, d, v0, v1, scale, tremble):
    n = int(d * SR); t = np.arange(n) / SR; k = np.clip(t / d, 0, 1)
    f0 = (f0a + (f0b - f0a) * k) * (1 + tremble * np.sin(2 * np.pi * 5.6 * t + rng.uniform(0, 6))); ph = np.cumsum(f0) / SR
    src = np.where((ph % 1) < .42, np.sin(np.pi * (ph % 1) / .42) ** 2, 0); src = np.diff(src, prepend=0) * 14 + rng.standard_normal(n) * .012   # glottal pulses + breath
    out = np.zeros(n)
    for (fa, fb, g, bw) in ((v0[0], v1[0], 1., 90), (v0[1], v1[1], .62, 120), (v0[2], v1[2], .28, 170)):
        for w, fc in ((1 - k, fa * scale), (k, fb * scale)):
            r = np.exp(-np.pi * bw / SR); th = 2 * np.pi * fc / SR; out += signal.lfilter([(1 - r) * 2], [1, -2 * r * np.cos(th), r * r], src) * g * w
    return fade(out, min(.03, d * .2), min(.05, d * .3))
def speak(l):
    who = l['s']; f0, sc, tr, g, pan = CAST[who]; tot = max(.01, l['t1'] - l['t0']); q = l['words'][-1]['w'].endswith('?')
    for w in l['words']:
        txt = {'4,812': 'fourayetoneseven', '11:52.': 'elevenfiftytoo', 'HO': 'ho', 'HO!': 'ho'}.get(w['w'], w['w'].lower()); vs = re.findall('[aeiouy]+', re.sub('[^a-z]', '', txt)) or ['a']
        n = w['n']; ds = w['d'] / n; cons = re.sub('[^a-z]', '', txt)[:1]
        for i in range(n):
            v = vs[min(i, len(vs) - 1)]; a = VOW[v[0]]; b = VOW[v[-1]] if len(v) > 1 else a; ts = w['t'] + i * ds; pos = (ts - l['t0']) / tot
            c = 1.12 - .22 * pos + (.42 * max(0, pos - .55) if q else 0) + (.16 if w.get('em') else 0) + rng.uniform(-.03, .03)
            f = f0 * c; end = f * (1.22 if q and w is l['words'][-1] and i == n - 1 else .9)
            x = syllable(f, end, ds * .96, a, b, sc, tr); put(vox, x, ts, g * (1.15 if w.get('em') else 1), pan, .1)
            if i == 0 and cons in 'stcfkhptw' or i: put(vox, fade(filt(noise(.045), 'band', [2200 * sc, 7500] if cons in 'stcz' else [900, 3200]) * np.exp(-tt(.045) * 40) * .1, .003, .01), ts - .02 if ts > .02 else ts, g, pan)
wet0 = wet.copy()
for l in LINES: speak(l)
# sobbing sniff before "Claus", gulp of air before HO HO HO
for t in (T0['claus'] + .08, T0['xmas'] + .1): put(vox, fade(filt(noise(.24), 'band', [900, 3600]) * np.sin(np.pi * tt(.24) / .24) * .16, .02, .05), t, 1., -.1, .15)
vwet = wet - wet0

# ---------- music: Shchedryk ostinato in A minor (3/4) ----------
BAR = 60 / 171 * 3; MOT = [(0, 72), (1, 71), (1.5, 72), (2, 69)]; BASS = [57, 55, 53, 52]
def carol(t0, t1, lead=.8, bass=0., drums=0., str_=0., bells=0., oct_=0, bar0=0):
    n = 0
    while t0 + n * BAR < t1 - .05:
        b = t0 + n * BAR; r = BASS[(n + bar0) % 4]
        for q, m in MOT:
            t = b + q * BAR / 3
            if t >= t1 - .03: break
            put(music, celesta(m, 1), t, lead, .2, .35)
            if oct_: put(music, celesta(m + 12, .8), t, lead * oct_, -.25, .35); put(music, strings([m], BAR / 6, 1, .01, .08, 4200), t, lead * oct_ * 1.6, -.2, .2)
        if bass:
            for q, m in ((0, r - 12), (1, r), (2, r)):
                if b + q * BAR / 3 < t1 - .03: put(music, pizz(m, 1), b + q * BAR / 3, bass * (1 if q == 0 else .55), -.1, .15)
        if str_: put(music, strings([r, r + 7 if r != 53 else 60, 64 if r != 55 else 62, 69 if r != 55 else 67], min(BAR, t1 - b) - .02, 1, .04, .12), b, str_, 0, .3)
        for q in range(6):
            t = b + q * BAR / 6
            if t >= t1 - .03: break
            if drums:
                if q == 0: put(music, kick(), t, drums)
                if q in (2, 4): put(music, clap(), t, drums * .5, .1, .15)
                put(music, hat(.8 if q % 2 == 0 else .45), t, drums * .5, .3)
            if bells and q % 2 == 0: put(music, sleighbells(1 if q == 0 else .7), t, bells, -.35, .15)
        n += 1
X = line('santa', 'xmas')['t0']
carol(T0['hook'] + .55, X - .05, lead=.62, bass=.0)                                    # lonely music box
put(music, strings([33, 45, 52], X - .7, 1, 1.5, .3, 700), .2, 1.2, 0, .3)
put(music, strings([45, 57, 60, 64], T0['rocky'] - X - .1, 1, .02, .3, 1800, 0), X, 2.2, 0, .5)
carol(T0['rocky'], T0['mail'] - .02, lead=.75, bass=1.1, drums=.55, str_=.7, bells=.3)
sf = line('elf', 'mail')['t0']                                                         # "Zero, sir." then two sad notes
for i, (m, d) in enumerate(((53, .3), (52, .9))): put(music, brass(m - 5, d, .8), sf + .95 + i * .36, .7, .1, .3)
z = [w['t'] for w in line('monk', 'bots', 1)['words']][1]
put(music, strings([57, 60, 63], z - T0['look'] - .1, 1, 2.2, .05, 2400, 11), T0['look'], 1.7, 0, .3)
for k in range(int((z - T0['look']) / (BAR / 6))):
    if k % 6 in (0, 3): put(music, thud(60, 40, .2, .8, .2), T0['look'] + k * BAR / 6, .5 + .5 * k / 26)
    put(music, hat(.4), T0['look'] + k * BAR / 6, .35, .2)
carol(T0['photo'] + .1, T0['nani'], lead=.6, bass=.55)
carol(T0['nani'], T0['flood'], lead=.65, bass=.9, str_=.8, bells=.45)
carol(T0['flood'] + .35, T0['sleigh'], lead=.8, bass=1.3, drums=1.05, str_=1.7, bells=.9, oct_=.7)
# Jingle Bells, C major: first half on the sleigh, resolved on the end card
def jingle(t0, beat, notes, drum, vb, vs):
    q = 0
    for m, d in notes:
        put(music, celesta(m + 12, 1), t0 + q * beat, .7, .2, .35); put(music, brass(m, d * beat * .8, .9), t0 + q * beat, vb, -.1, .2); put(music, brass(m - 5 if m in (72,) else m - 3 if m != 74 else m - 3, d * beat * .8, .5), t0 + q * beat, vb * .6, .2, .2); q += d
    for b in range(int(round(q))):
        t = t0 + b * beat; put(music, upright(36 if b % 4 < 2 else 43, 1, beat), t, 1.); put(music, kick() if b % 2 == 0 else clap(), t, drum * (1 if b % 2 == 0 else .55), 0, .05)
        for h in (0, .5): put(music, sleighbells(1 if h == 0 else .6), t + h * beat, .8 * vs, -.3, .15); put(music, hat(.6), t + h * beat, drum * .4, .3)
    put(music, strings([48, 55, 60, 64], q * beat - .1, 1, .05, .2), t0, vs * 1.1, 0, .3)
SB = DUR['sleigh'] / 8
jingle(T0['sleigh'], SB, [(76, 1), (76, 1), (76, 2), (76, 1), (76, 1), (76, 2)], 1.1, 1.1, 1.2)
EB = DUR['end'] / 8.4
jingle(T0['end'], EB, [(76, 1), (79, 1), (72, 1.5), (74, .5), (76, 4)], .85, .75, .9)
# detective jazz under the punchline: upright bass and finger snaps, stops dead before the last line
my = line('santa', 'twist', 1)['t0']; ck = line('monk', 'twist', 1); WB = .36
for i, m in enumerate([45, 48, 50, 51, 52, 48, 45, 43, 45, 52]):
    t = T0['twist'] + .05 + i * WB
    if t > my - .7: break
    put(music, upright(m - 5, 1.1), t, 1.05, -.1, .1)
    if i % 2: put(music, snap(), t, .55, .25, .3)

# ---------- effects ----------
put(sfx, boom(1.25), .04, 1., 0, .35); put(sfx, bell(mf(69), 1.8, .8), .06, .5, 0, .6); put(sfx, bell(mf(68.4), 1.8, .6), .06, .4, 0, .6)
for i in range(5): put(sfx, sleighbells(.9 - i * .15), .1 + i * .07, .5, .3, .4)
for a, d in ((0, T0['rocky']), (T0['look'], .01), (T0['over'], DUR['over']), (T0['twist'], DUR['twist'])):
    t = tt(max(.05, d)); put(sfx, fade(np.tanh(3 * np.sin(2 * np.pi * 100 * t)) * .008 + filt(noise(max(.05, d)), 'low', 420) * (.05 + .025 * np.sin(2 * np.pi * .3 * t)), .1, .1), a, 1.)
order = [n for n, _ in CU['DUR']]
for i, n in enumerate(order[1:]):
    if n in ('claus', 'what', 'xmas', 'mail', 'over', 'twist'): continue
    put(sfx, whoosh(.34, 500, 2600 + 250 * (i % 3), .9), T0[n] - .16, .7, (i % 2 - .5) * .5, .15)
for n in ('name', 'claus', 'what'): put(sfx, thud(130, 70, .12, .5, .8), T0[n], .5)
put(sfx, boom(1.3, 46, 1.6), X, 1., 0, .4); put(sfx, bell(mf(93), .6, .5), X + .55, .5, .2, .6)   # tear drop
n0 = line('santa', 'rocky', 1)['t0']
for k in range(16): put(sfx, tick(1500 + 70 * k, .6), n0 + .8 * (k / 16) ** 1.4, .6, (k / 16 - .5) * .6)
put(sfx, bell(mf(88), .8, .7), n0 + .8, .5, .1, .4)
for k in range(8): put(sfx, thud(150, 90, .06, .4, 1.), T0['deal'] + .1 + k * .34, .5, -.2 + k * .08); put(sfx, sleighbells(.5), T0['deal'] + .1 + k * .34, .3, .1)
M = T0['mail']; put(sfx, creak(.5), M + .8, 1.4, .2, .3); put(sfx, thud(120, 60, .2, .7), M + 1.26, .8, .2, .2)
put(sfx, fade(filt(noise(DUR['mail']), 'low', 500) * .06, .3, .2), M, 1., 0, .3)
for k in range(40): put(sfx, fade(filt(noise(.022), 'band', [900, 3500]) * .13, .003, .008), M + 1.4 + k * .05, .8 * np.sin(np.pi * k / 40), -.1 + k * .02)       # moth wings
for j in range(5):                                                                                                       # one cricket
    for k in range(3): c = tt(.045); put(sfx, np.sin(2 * np.pi * 4600 * c) * np.sin(np.pi * c / .045) ** 2 * .07, M + 1.6 + j * .5 + k * .065, 1, .6, .3)
for k in range(12): put(sfx, tick(1300 + 30 * (k % 3), .4), T0['bots'] + .05 + .75 * (k / 12) ** 1.6, .5, .1)                     # list scroll
put(sfx, braam(1.4, 1.3), z, 1.1, 0, .4); put(sfx, boom(1.2, 44), z, 1.)
g = tt(.34); put(sfx, fade(signal.square(2 * np.pi * np.repeat(rng.uniform(200, 2600, 18), len(g) // 18 + 1)[:len(g)] * g) * .11, .002, .03), z, 1., 0, .1)
O = T0['over']
for k in range(4): put(sfx, tick(1900 if k % 2 else 1500, .8), O + .1 + k * .5, .7, .2, .3)
put(sfx, thud(100, 45, .35, 1.4), O + 1.22, 1.1, 0, .2); put(sfx, bell(2900, .3, .35), O + 1.25, .6, -.5, .1)
F = T0['photo']; put(sfx, whoosh(.45, 900, 3200, 1.), F - .02, .8, 0, .1); put(sfx, thud(200, 110, .07, .6, 1.), F + .42, .7)
rl = line('monk', 'photo', 1)['words'][1]['t']; put(sfx, thud(150, 55, .28, 1.6, 1.2), rl + .05, 1.2, .1, .25); put(sfx, bell(mf(96), .9, .5), rl + .1, .5, .1, .5)
for k in range(10): put(sfx, tick(2500 + 200 * (k % 2), .35), T0['nani'] + .1 + k * .242, .5, .15 * (-1) ** k)               # knitting needles
for k in range(9): put(sfx, bell(mf([84, 88, 91, 96][k % 4]), .3, .22), T0['nani'] + .6 + k * .22, .4, rng.uniform(-.6, .6), .3)
r = tt(1.1); put(sfx, fade(filt(noise(1.1), 'high', 1800) * (r / 1.1) ** 3 * .28, .05, .01), T0['flood'] - .78, 1., 0, .2)       # riser
FL = T0['flood']; put(sfx, thud(110, 50, .4, 1.3), FL + .33, 1.1, .1, .2); put(sfx, boom(1., 50), FL + .35, .9)
for i, tl in enumerate(CU['FL']): put(sfx, paper(1.), FL + tl, .55, rng.uniform(-.8, .8), .06)
for k in range(44): put(sfx, tick(1100 + 32 * k, .35), FL + .4 + 2.1 * (k / 44) ** .8, .4, .1)
put(sfx, bell(mf(84), 1.4, .9), FL + 2.52, .6, 0, .5); put(sfx, bell(mf(91), 1.4, .7), FL + 2.6, .5, .2, .5)
put(sfx, whoosh(1.1, 300, 2400, 1.4), T0['sleigh'] - .1, 1., -.3, .2)
put(sfx, fade(sum(np.sin(2 * np.pi * f * tt(.09)) for f in (700, 1100)) * .1, .005, .03), T0['sleigh'] + 1.38, .9, .4, .2)
gl = ck['t0'] - .1 + .55; put(sfx, bell(mf(100), 1.1, .7), gl + .1, .7, .2, .7); put(sfx, bell(mf(107), 1., .4), gl + .18, .6, .3, .7)
put(sfx, whoosh(.25, 700, 2600, .9), ck['t0'] - .15, .7)
E0 = T0['end']; put(sfx, boom(.9, 55), E0, .8, 0, .3); put(sfx, thud(180, 80, .14, .9, 1.), E0 + 1.05, .8, 0, .2); put(sfx, bell(mf(96), 1., .5), E0 + 1.6, .5, .1, .5); put(sfx, tick(3000, .6), E0 + 2.45, .6, .1, .3)

# ---------- mix ----------
pk = np.sqrt((vox[np.abs(vox).sum(1) > .001] ** 2).mean()); vox *= .135 / pk; vox = np.tanh(vox * 2.2) / 2.2 * 1.05
env = np.clip(np.convolve((np.abs(vox).max(1) > .012).astype(float), np.ones(int(.16 * SR)) / int(.16 * SR), 'same') * 2.5, 0, 1)
BAB = '--babble' in sys.argv; duck = .5 if BAB else .28
music *= (1 - duck * env)[:, None]; sfx *= (1 - .22 * env)[:, None]
if not BAB: vox[:] = 0; wet -= vwet   # drop the voices and their reverb
it = tt(1.6); ir = np.stack([filt(rng.standard_normal(len(it)), 'low', 5200) * np.exp(-it / .34) for _ in range(2)], 1); ir[:int(.012 * SR)] = 0
rev = np.stack([signal.fftconvolve(wet[:, c], ir[:, c])[:N] for c in range(2)], 1) * .026
mix = music * .78 + sfx * .62 + vox * 1.25 + rev; mix = np.stack([filt(mix[:, c], 'high', 30) for c in range(2)], 1)
nf = int(.35 * SR); mix[-nf:] *= (np.linspace(1, 0, nf) ** 1.4)[:, None]
mix = np.tanh(mix * 1.45 / np.percentile(np.abs(mix), 99.8)) * .88
for n in order: a = int(T0[n] * SR); b = int((T0[n] + DUR[n]) * SR); rr = lambda x: 20 * np.log10(np.sqrt((x[a:b] ** 2).mean()) + 1e-9); print(f'{n:7s} mix {rr(mix):6.1f}  vox {rr(vox * 1.25):6.1f}  music {rr(music * .78):6.1f}  sfx {rr(sfx * .62):6.1f}')
with wave.open(os.path.join(HERE, 'sound.wav'), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes())
