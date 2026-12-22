"""Sound for The Drawer -> sound.wav (48 kHz stereo): real-world style foley and a small nylon/upright score, all synthesised here. No voices."""
import os, sys, wave, numpy as np
from scipy import signal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from cues import *
SR = 48000; N = int(END * SR); rng = np.random.default_rng(5); mus, fx, wet = (np.zeros((N, 2)) for _ in range(3)); tt = lambda d: np.arange(int(d * SR)) / SR; mf = lambda m: 440 * 2 ** ((m - 69) / 12)
filt = lambda x, k, fc, o=2: signal.sosfilt(signal.butter(o, fc, k, fs=SR, output='sos'), x); noise = lambda d: rng.standard_normal(int(d * SR))
def fade(x, a=.003, r=.02): n = len(x); na, nr = min(n, int(a * SR)), min(n, int(r * SR)); x = x.copy(); x[:na] *= np.linspace(0, 1, na); x[n - nr:] *= np.linspace(1, 0, nr); return x
def put(b, x, t, g=1., pan=0., send=0.):
    i = int(t * SR)
    if i < 0 or i >= N: return
    x = x[:N - i]; st = np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.41 * g; b[i:i + len(x)] += st
    if send: wet[i:i + len(x)] += st * send
def modes(fs, ds, amps, d, hit=.3, lp=5000):   # struck object: a few damped resonances plus a contact click
    t = tt(d); x = sum(a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t / q) for f, q, a in zip(fs, ds, amps)); return fade(x + hit * filt(noise(d), 'low', lp) * np.exp(-t * 180))
wood = lambda v=1., f=1.: modes([92 * f, 171 * f, 263 * f, 410 * f, 640 * f], [.11, .08, .05, .035, .02], [1, .7, .5, .35, .2], .5, .9, 2600) * v * .5
jar = lambda v=1., f=1.: modes([610 * f, 1430 * f, 2210 * f, 3350 * f, 190], [.09, .06, .045, .03, .06], [.6, .4, .3, .2, .9], .35, .6) * v * .4
plastic = lambda v=1., f=1.: modes([480 * f, 930 * f, 1720 * f], [.03, .025, .015], [.8, .6, .4], .15, .7) * v * .35
def slide(d, up, v=1.):   # wooden drawer on its runners
    n = noise(d); t = tt(d); k = t / d; e = np.sin(np.pi * k ** (.6 if up else 1.6)) ** .7; x = filt(n, 'band', [180, 900]) * .6 + filt(n, 'band', [1200, 3600]) * .18; r = .7 + .3 * np.sin(2 * np.pi * np.cumsum(28 + 20 * k) / SR); return fade(x * e * r * v * .5, .02, .04)
def slam(v=1.): t = tt(1.1); return fade((np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-t * 30)) / SR) * np.exp(-t * 7) + filt(noise(1.1), 'low', 420) * np.exp(-t * 13) * .8 + filt(noise(1.1), 'band', [700, 2600]) * np.exp(-t * 45) * .5) * v, .001, .2)
def rattle(t0, n, v=1.):
    for i in range(n): put(fx, [jar, plastic, wood][i % 3](v * rng.uniform(.15, .45), rng.uniform(.8, 1.7)), t0 + .02 + rng.exponential(.12), 1, rng.uniform(-.7, .7), .25)
crinkle = lambda d=.3, v=1.: fade(filt(noise(d), 'high', 2500) * (rng.random(int(d * SR)) > .993).astype(float).cumsum() % 2 * np.sin(np.pi * tt(d) / d) * v * .18, .01, .05)
cloth = lambda d=.4, v=1.: fade(filt(noise(d), 'band', [500, 3000]) * np.sin(np.pi * tt(d) / d) ** 2 * v * .14)
blinkf = lambda v=1.: modes([1500, 2400], [.006, .005], [.6, .4], .05, .4) * v * .22
step = lambda v=1.: fade((np.sin(2 * np.pi * np.cumsum(48 + 30 * np.exp(-tt(.4) * 25)) / SR) * np.exp(-tt(.4) * 12) + filt(noise(.4), 'low', 260) * np.exp(-tt(.4) * 18)) * v, .002, .08)
e = EV
# room: muffled inside the drawer, open air when it is open
op = np.zeros(N); T = np.arange(N) / SR
for a, b in ((0, e['slam1']), (e['open1'], e['slam2']), (e['open2'], 36.0), (e['flaps'], 46.0), (46.0, e['slam3'])): op[(T >= a) & (T < b)] = 1
op = signal.sosfiltfilt(signal.butter(1, 6, 'low', fs=SR, output='sos'), op)
for c in range(2): n = rng.standard_normal(N); fx[:, c] += filt(n, 'low', 190) * .02 * (1 - op * .6) + filt(filt(n, 'band', [300, 3200], 1), 'low', 3000) * .0042 * op
def birds(a, b):
    t = a
    while t < b:
        f = rng.uniform(2800, 4200)
        for k in range(rng.integers(2, 5)): d = tt(.07); put(fx, fade(np.sin(2 * np.pi * np.cumsum(f + 700 * np.sin(np.pi * d / .07)) / SR) * np.sin(np.pi * d / .07) * .022), t + k * .11, 1, rng.uniform(-.8, .8), .5)
        t += rng.uniform(.8, 1.7)
birds(39.7, 43.)
# foley
put(fx, cloth(.5), .05, 1.); put(fx, jar(1.5, .8), e['land'], 1, 0, .2); put(fx, jar(.8, .82), e['land'] + .3, 1, 0, .2); put(fx, jar(.4, .85), e['land'] + .5, 1, 0, .2); put(fx, cloth(.4), 1.0, .9)
put(fx, slide(.42, 0, 1.3), e['slam1'] - .36, 1, 0, .1); put(fx, slam(1.1), e['slam1'], 1, 0, .25); rattle(e['slam1'], 9)
for i in range(13): put(fx, blinkf(.9), 4.95 + .075 * i, 1, rng.uniform(-.8, .8), .35)
put(fx, blinkf(1.4), 4.45, 1, .3, .4); put(fx, crinkle(.25), 5.0, .8, -.5, .2)
for t in np.arange(9.5, 11.3, .16): put(fx, crinkle(rng.uniform(.08, .2), 1.3), t, 1, -.1, .15)
put(fx, wood(.25, 2.), 11.65, 1, .3, .2); put(fx, jar(.4, 1.5), 16.1, .8, .3, .2)
put(fx, crinkle(.7, .8), 22.4, 1, 0, .15)
for i, s in enumerate(e['steps']): put(fx, step(.8 + .35 * i), s, 1, -.2 + .1 * i, .2); rattle(s + .02, 3, .5)
put(fx, slide(.5, 1, 1.2), e['open1'] - .05, 1, 0, .1)
for k, t in enumerate(np.arange(25.45, 27.6, .157)): put(fx, plastic(.7, 1 + .1 * (k % 2)), t, .9, -.45, .15); (k % 3 == 0) and put(fx, crinkle(.1), t, .7, -.45)
for i in range(12): put(fx, wood(.2, rng.uniform(1.2, 2.4)), 25.6 + i * .17, .8, rng.uniform(-.7, .7), .2)
put(fx, cloth(.5), 26., .9, -.3); put(fx, cloth(.4), 27.2, .9, .3); put(fx, plastic(1.2, 1.2), e['grab'], 1, .5, .2)
for i in range(6): put(fx, plastic(.35, 1.6 + .1 * i), 28.0 + i * .07, .8, .55, .2)
put(fx, slide(.4, 0, 1.3), e['slam2'] - .34, 1, 0, .1); put(fx, slam(1.2), e['slam2'], 1, 0, .25); rattle(e['slam2'], 9)
put(fx, slide(.5, 1, 1.1), e['open2'] - .05, 1, 0, .1); put(fx, cloth(.5), 32.4, .9); put(fx, jar(.6, 1.1), e['grab2'], 1, -.2, .2); put(fx, cloth(.6), e['lift2'] + .05, 1, -.2)
put(fx, jar(.7, .7), 36.03, .9, 0, .1)
for t, v in ((37.45, .5), (37.62, .7)): put(fx, fade(filt(noise(.16), 'band', [1500, 6500]) * np.sin(np.pi * tt(.16) / .16) * .22 * v), t, 1, .1, .1)   # tape
for t in (37.8, 37.97): put(fx, fade(filt(noise(.3), 'band', [250, 1800]) * np.exp(-tt(.3) * 14) * .5), t, 1, -.4 if t < 37.9 else .4, .15); put(fx, wood(.35, 1.4), t + .16, .8, -.4 if t < 37.9 else .4, .2)
put(fx, fade(filt(noise(.35), 'band', [1800, 7500]) * np.exp(-tt(.35) * 9) * .3), e['flame'] - .28, 1, .1, .1); put(fx, fade(filt(noise(.5), 'low', 900) * np.sin(np.pi * tt(.5) / .5) ** 2 * .35), e['flame'], 1, .05, .1)   # match, flame
for t in np.arange(e['flame'] + .4, 45.8, .13): (rng.random() < .5) and put(fx, fade(filt(noise(.012), 'high', 1800) * .05), t + rng.uniform(0, .1), 1, .05)
beep = tt(.09); put(fx, fade(np.sin(2 * np.pi * 1320 * beep) * .06), 39.95, 1, -.5, .1)
for i in range(3): put(fx, wood(.55, 1.5 - .15 * i), e['card'] + .28 + i * .35, 1, (-.1, .1, 0)[i], .2)
put(fx, plastic(1.3, .7), e['land2'], 1, -.15, .2); put(fx, plastic(.6, .75), e['land2'] + .3, 1, -.15, .2); put(fx, slide(.3, 0, 1.3), e['slam3'] - .26, 1, 0, .1); put(fx, slam(1.1), e['slam3'], 1, 0, .25); rattle(e['slam3'], 9)
# music: plucked strings and an upright bass, slightly loose timing, like two people in a room
def pluck(m, d=1.4, v=1., br=.5):
    f = mf(m) * 2 ** (rng.normal(0, 3) / 1200); p = SR / f; n = int(d * SR); b = int(p); ex = filt(rng.uniform(-1, 1, b), 'low', 1400 + 5200 * br, 1); y = np.zeros(n); y[:b] = ex; al = p - b
    a = np.zeros(b + 3); a[0] = 1; g = .9965 if m > 50 else .998; a[b] -= g * .5 * (1 - al); a[b + 1] -= g * .5; a[b + 2] -= g * .5 * al; x = np.zeros(n); x[:b] = ex; y = signal.lfilter([1], a, x); return fade(y * v * .32, .001, .15)
def arco(m, d, v=1.): t = tt(d); f = mf(m) * (1 + .003 * np.sin(2 * np.pi * 5 * t) * np.clip(t - .3, 0, 1)); s = signal.sawtooth(2 * np.pi * np.cumsum(f) / SR); return filt(s, 'low', 900) * np.clip(t / .35, 0, 1) * np.clip((d - t) / .4, 0, 1) * v * .11
h = lambda t: t + rng.normal(0, .009)
def riff(t0, t1, seq, step_, v=1., br=.4, pan=0):
    i = 0
    while t0 + i * step_ < t1 - .05:
        m = seq[i % len(seq)]
        for q in (m if isinstance(m, tuple) else (m,) if m else ()): put(mus, pluck(q, 1.3, v * rng.uniform(.8, 1.05), br), h(t0 + i * step_), 1, pan, .22)
        i += 1
put(mus, pluck(76, 1.6, .7), .02, 1, .1, .3); put(mus, pluck(79, 1.6, .7), .2, 1, .1, .3); put(mus, pluck(84, 1.6, .7), .38, 1, .1, .3)
bl = [40, 0, 0, 47, 0, 46, 45, 0]; riff(4.0, 9.35, bl, .36, 1.5, .1); riff(6.9, 9.35, [0, (64, 67), 0, (64, 66)], .36, .45, .3, .25)              # prison-yard bass
riff(9.4, 11.55, [76, 75, 76, 75, 79, 78], .12, .5, .8, -.2); put(mus, pluck(28, 2., 1.6, .1), 11.55, 1)
riff(11.7, 15.7, bl, .36, 1.4, .1); put(mus, arco(40, 1.5, .8), 16.5, 1, 0, .4)                                                       # stops dead for "...Which one?"
riff(18.1, 20.2, [(64, 67), 71, 76, 71], .3, .5, .5, .15); put(mus, arco(39, 2., 1.), 20.3, 1, 0, .4); put(mus, arco(46, 1.7, .6), 20.6, 1, .1, .4)
for i, m in enumerate((71, 70, 69, 68)): put(mus, pluck(m, 1.2, .55, .3), 22.0 + i * .24, 1, .1, .4)
put(mus, arco(28, 2., 1.3), 23., 1, 0, .3); put(mus, arco(35, 2., .8), 23., 1, 0, .3)
riff(25.1, 27.85, [(60, 64), 67, 72, 67, (62, 65), 69, 74, 69, (64, 67), 71, 76, 71], .115, .62, .8, .1); riff(25.1, 27.85, [36, 0, 0, 0, 38, 0, 0, 0, 40, 0, 0, 0], .115, 1.3, .2)
for i, m in enumerate((68, 65, 61, 56)): put(mus, pluck(m, 1.3, .7, .4), 28.05 + i * .2, 1, .1, .4)
put(mus, arco(33, 1.7, .9), 29.6, 1, 0, .4)
riff(32.1, 35.0, [48, 0, 55, 0, 53, 0, 55, 0], .24, .9, .3); put(mus, arco(60, 2., .7), 34.1, 1, -.1, .5); put(mus, arco(64, 1.6, .6), 34.5, 1, .1, .5); put(mus, arco(67, 1.3, .6), 34.9, 1, 0, .5)
put(mus, arco(39, 1.5, .5), 36.2, 1, 0, .3)
# the box opens: the same three notes as the first second, now with room to breathe
CH = [(48, 64, 67, 72), (45, 64, 69, 72), (41, 65, 69, 72), (43, 62, 67, 71)]; t = 38.0
for k in range(6):
    c = CH[k % 4] if k < 5 else (48, 64, 67, 76)
    for j, m in enumerate((c[0], c[1], c[2], c[3], c[2], c[1])): put(mus, pluck(m, 2., .75 if j else 1., .5), h(t + j * .21), 1, -.15 + .06 * j, .3)
    put(mus, arco(c[1], 1.5, .35), t, 1, .2, .5); t += 1.28
for i, m in enumerate((76, 79, 84)): put(mus, pluck(m, 1.8, .7), 42.2 + i * .19, 1, .1, .4)
for i, m in enumerate((72, 76, 79, 84)): put(mus, pluck(m, 2., .75), 44.7 + i * .12, 1, .1, .35)
# mix
it = tt(.8); ir = np.stack([filt(rng.standard_normal(len(it)), 'low', 4500) * np.exp(-it / .12) for _ in range(2)], 1); ir /= np.sqrt((ir ** 2).sum(0)); rev = np.stack([signal.fftconvolve(wet[:, c], ir[:, c])[:N] for c in range(2)], 1)
duck = np.zeros(N)
for a, b, *_ in LINES: duck[int(a * SR):int(b * SR)] = 1
duck = signal.sosfiltfilt(signal.butter(1, 3, 'low', fs=SR, output='sos'), duck).clip(0, 1)
mix = mus * (1 - .3 * duck)[:, None] * 1.0 + fx * 1.0 + rev * .8; mix = np.stack([filt(mix[:, c], 'high', 32) for c in range(2)], 1); mix[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))[:, None]
mix = np.tanh(mix * .8 / np.percentile(np.abs(mix), 99.7) * 1.1) * .9
R = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
for (n, a), b in zip(SHOTS, [s[1] for s in SHOTS[1:]] + [END]): i, j = int(a * SR), int(b * SR); print(f'{n:7s} mix {R(mix[i:j]):6.1f}  music {R(mus[i:j]):6.1f}  fx {R(fx[i:j]):6.1f}')
with wave.open(os.path.join(HERE, 'sound.wav'), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix.clip(-1, 1) * 32767).astype('<i2').tobytes())
