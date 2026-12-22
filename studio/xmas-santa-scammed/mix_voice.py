"""Mixes the voice stem (audio/santa_voices_stem.mp3, already timed to the video) over sound.wav -> final_mix.wav.
Each line is levelled, cleaned and given a little of its scene's room; music and effects dip under the voices."""
import json, os, subprocess, wave, numpy as np
from scipy import signal
HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000; P = lambda f: os.path.join(HERE, f)
L = json.load(open(P('cues.json')))['LINES']
w = wave.open(P('sound.wav')); bed = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2) / 32768; N = len(bed)
v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', P('audio/santa_voices_stem.mp3'), '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, '<f4').astype(float)
v = np.pad(v, (0, max(0, N - len(v))))[:N]
filt = lambda x, k, fc, o=2: signal.sosfilt(signal.butter(o, fc, k, fs=SR, output='sos'), x)
v = filt(v, 'high', 75); v = v + .22 * filt(v, 'band', [2200, 5200], 1)   # less rumble, clearer consonants on phone speakers
PAN = {'santa': -.08, 'monk': .08, 'elf': -.18, 'nani': 0}
REL = {'name': -2, 'claus': -2, 'xmas': 3, 'mail': -1, 'sleigh': 1.5}            # keep some performance dynamics (dB)
ROOM = {'rocky': .05, 'deal': .05, 'mail': .16, 'sleigh': .2, 'nani': .06, 'photo': .06}
dry = np.zeros((N, 2)); send = np.zeros((N, 2)); gate = np.zeros(N)
for i, l in enumerate(L):
    a = l['t0'] - .06; b = min(l['t1'] + .45, L[i + 1]['t0'] - .06 if i + 1 < len(L) else 99); ia, ib = int(a * SR), int(b * SR); y = v[ia:ib].copy()
    act = np.sqrt(np.convolve(y ** 2, np.ones(960) / 960, 'same')); lv = np.sqrt((y[act > act.max() * .1] ** 2).mean())
    y *= .15 * 10 ** ((REL.get(l['shot'], 0) + (3 if 'Checked' in l['words'][0]['w'] else 0)) / 20) / lv
    env = signal.sosfiltfilt(signal.butter(1, 14, 'low', fs=SR, output='sos'), np.abs(y)).clip(1e-5); y *= np.minimum(1, (env / .13) ** (1 / 2.5 - 1))   # 2.5:1 compression
    n = int(.006 * SR); y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n); p = (PAN[l['s']] + 1) * np.pi / 4
    st = np.stack([y * np.cos(p), y * np.sin(p)], 1) * 1.41; dry[ia:ib] += st; send[ia:ib] += st * ROOM.get(l['shot'], .09)
    gate[int((l['t0'] - .08) * SR):int((l['t1'] + .1) * SR)] = 1
rng = np.random.default_rng(4); t = np.arange(int(.9 * SR)) / SR
ir = np.stack([filt(filt(rng.standard_normal(len(t)), 'low', 4200), 'high', 300) * np.exp(-t / .13) for _ in range(2)], 1); ir[:int(.01 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0))
room = np.stack([signal.fftconvolve(send[:, c], ir[:, c])[:N] for c in range(2)], 1)
g = signal.sosfiltfilt(signal.butter(1, 3.2, 'low', fs=SR, output='sos'), gate).clip(0, 1)
voice = (dry + room * 1.6) * 1.25
under = bed * (10 ** (-11 * g / 20))[:, None] * .62
mix = voice + under
A = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
bad = []
for l in L:
    s = slice(int(l['t0'] * SR), int(l['t1'] * SR)); d = A(voice[s]) - A(under[s]); print(f"{l['t0']:5.1f} {l['s']:5s} voice {A(voice[s]):6.1f}  bed {A(under[s]):6.1f}  voice over bed {d:5.1f} dB  {' '.join(q['w'] for q in l['words'])}")
print('mix peak', round(np.abs(mix).max(), 2))
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', P('final_mix.wav')], input=mix.astype('<f4').tobytes(), check=True)
# bring the whole track to -14 LUFS with a true look-ahead limiter
def lufs(af):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', P('final_mix.wav'), '-af', af + 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(e.rsplit('I:', 1)[1].split()[0])
gain = -14 - lufs(''); LIM = lambda g: f'volume={g:.2f}dB,aresample=192000,alimiter=limit=0.8:attack=4:release=60:level=0,aresample=48000'
gain += -14 - lufs(LIM(gain) + ','); print('gain dB', round(gain, 1)); open(P('mix_filter.txt'), 'w').write(LIM(gain))
