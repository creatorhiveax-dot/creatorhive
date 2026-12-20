"""Branded 9:16 version of the TurboHire x Vivek Jaglan reel (16:9 source) for Instagram Reels and LinkedIn.
Usage: python3 make.py SOURCE.mp4 [frames|audio|encode|all]
Writes frames/ (1080x1920 at 30 fps), reel_audio.wav (source audio + a short end-card sting) and turbohire-vivek-reel-9x16.mp4."""
import os, sys, subprocess, wave, numpy as np
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/opt/pw-browsers')
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30; VID_END = 30.42; END = 33.0; SR = 48000
SRC = os.path.abspath(sys.argv[1]); MODE = sys.argv[2] if len(sys.argv) > 2 else 'all'
SF = os.path.join(HERE, 'src_frames')

def frames():
    os.makedirs(SF, exist_ok=True)
    if not os.listdir(SF): subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', SRC, '-q:v', '2', os.path.join(SF, '%05d.jpg')], check=True)
    n_src = len(os.listdir(SF)); out = os.path.join(HERE, 'frames'); os.makedirs(out, exist_ok=True)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--allow-file-access-from-files', '--no-sandbox'])
        pg = b.new_page(viewport={'width': 1080, 'height': 1920}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('file://' + os.path.join(HERE, 'reel.html')); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(600)
        for f in range(int(END * FPS)):
            path = os.path.join(out, f'{f:05d}.jpg')
            if os.path.exists(path): continue
            src = min(n_src, f + 1); url = 'file://' + os.path.join(SF, f'{src:05d}.jpg')
            pg.evaluate('([t,u]) => render(t,u)', [f / FPS, url]); pg.screenshot(path=path, type='jpeg', quality=93)
        print('errors:', errs[:3]); b.close()

def audio():
    tmp = os.path.join(HERE, 'src_audio.wav')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', SRC, '-vn', '-ac', '2', '-ar', str(SR), tmp], check=True)
    with wave.open(tmp) as w: a = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float64).reshape(-1, 2) / 32768
    N = int(END * SR); mix = np.zeros((N, 2)); n = min(len(a), N); mix[:n] = a[:n]
    fo = int(.25 * SR); e = int(VID_END * SR); mix[e - fo:e] *= np.linspace(1, 0, fo)[:, None]; mix[e:] = 0
    t = np.arange(int(2.4 * SR)) / SR; mf = lambda m: 440 * 2 ** ((m - 69) / 12); sting = np.zeros(len(t))
    for i, m in enumerate([53, 60, 69, 76, 79]):          # warm chord under the logo
        d = np.clip(t - i * .07, 0, None); on = (t >= i * .07)
        sting += on * (np.sin(2 * np.pi * mf(m) * d + 1.2 * np.exp(-d * 5) * np.sin(2 * np.pi * mf(m) * d)) * np.exp(-d * 1.6)) * .09
    sting *= np.minimum(t / .01, 1) * np.clip((2.4 - t) / .6, 0, 1)
    s0 = int((VID_END + .55) * SR); seg = sting[:N - s0]; mix[s0:s0 + len(seg)] += seg[:, None]
    mix = np.clip(mix, -.98, .98)
    raw = os.path.join(HERE, 'reel_audio_raw.wav')
    with wave.open(raw, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes())
    # social-media loudness (about -14 LUFS, peaks under -1 dB)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), os.path.join(HERE, 'reel_audio.wav')], check=True)
    os.remove(tmp); os.remove(raw)

def encode():
    out = os.path.join(HERE, 'turbohire-vivek-reel-9x16.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(HERE, 'frames', '%05d.jpg'), '-i', os.path.join(HERE, 'reel_audio.wav'),
                    '-vf', 'scale=in_color_matrix=bt601:in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow',
                    '-b:v', '10M', '-maxrate', '14M', '-bufsize', '20M', '-g', '60', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
    print('wrote', out)

if MODE in ('frames', 'all'): frames()
if MODE in ('audio', 'all'): audio()
if MODE in ('encode', 'all'): encode()
