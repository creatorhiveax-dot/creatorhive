"""Remasters the "Wild Creators" reel: 720p -> 1080x1920, a gentle camera push and a punch-in on every cut, colour grade,
vignette and grain, and a new animated end card. Frames go to frames/ (resumable), then encode with sound.wav.
Usage: python3 remaster.py end            # render end card frames into end/
       python3 remaster.py frames A B     # process source frames A..B-1 (run ranges in parallel)
       python3 remaster.py encode         # frames/ + sound.wav -> wild-creators-remaster-1080p.mp4"""
import os, sys, subprocess, numpy as np
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, 'input', 'source.mp4')
FPS = 24; SW, SH = 720, 1280; W, H = 1080, 1920
CUTS = [0, 4, 8, 11, 16, 23, 27, 30, 36, 40, 45, 49]       # shot starts (s), measured from the source
END0 = 53.625; END_LEN = 4.0                                # end card starts where the source fades to its card
LOW_MOTION = {0, 4, 8, 27, 40, 45, 49}                     # nearly still shots get a stronger push
TOTAL = int(round((END0 + END_LEN) * FPS))
C = lambda v, a=0, b=1: min(b, max(a, v)); P = lambda t, a, b: C((t - a) / (b - a)); eo = lambda x: 1 - (1 - x) ** 3
es = lambda x: (1 - np.cos(np.pi * C(x))) / 2
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H * .47) / (H / 2)) ** 2)
VIG = (1 - .2 * np.clip(r, 0, 1.6) ** 2.4)[..., None].astype(np.float32)

def grade(img, f):
    a = np.asarray(img, dtype=np.float32) / 255
    a = (a - .5) * 1.06 + .5                                            # contrast
    lum = (a * [.299, .587, .114]).sum(-1, keepdims=True); a = lum + (a - lum) * 1.07   # saturation
    a = a * [1.015, 1.0, .985]                                          # warm
    a = a * VIG
    g = np.random.default_rng(f).standard_normal((H // 2, W // 2)).astype(np.float32)
    a = a + np.kron(g, np.ones((2, 2), np.float32))[..., None] * .011    # fine film grain
    return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))

def shot_of(t):
    i = max(k for k, c in enumerate(CUTS) if t >= c); t0 = CUTS[i]; t1 = CUTS[i + 1] if i + 1 < len(CUTS) else END0
    return t0, t - t0, t1 - t0

def camera(t):
    t0, lt, d = shot_of(t); push = .1 if t0 in LOW_MOTION else .04
    return 1 + push * es(lt / d) + .06 * (1 - eo(P(lt, 0, .35))) * (t0 > 0)

def frames(a, b):
    out = os.path.join(HERE, 'frames'); os.makedirs(out, exist_ok=True)
    last = int(END0 * FPS)
    cmd = ['ffmpeg', '-loglevel', 'error', '-i', SRC, '-vf', f'select=between(n\\,{a}\\,{min(b, last) - 1})', '-vsync', '0', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE); f = a
    while f < min(b, last):
        buf = p.stdout.read(SW * SH * 3)
        if len(buf) < SW * SH * 3: break
        path = os.path.join(out, f'{f:05d}.jpg')
        if not os.path.exists(path):
            src = Image.frombuffer('RGB', (SW, SH), buf, 'raw', 'RGB', 0, 1); z = camera(f / FPS)
            w, h = SW / z, SH / z; x0 = C(SW * .5 - w / 2, 0, SW - w); y0 = C(SH * .46 - h / 2, 0, SH - h)
            im = src.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h)).filter(ImageFilter.UnsharpMask(radius=2, percent=55, threshold=3))
            grade(im, f).save(path, quality=94)
        f += 1
    p.stdout.close(); p.wait()
    # end card (with a 0.4 s crossfade from the last sunset frame)
    if b > last:
        hold = Image.open(os.path.join(out, f'{last - 1:05d}.jpg')) if os.path.exists(os.path.join(out, f'{last - 1:05d}.jpg')) else None
        for f in range(max(a, last), min(b, TOTAL)):
            path = os.path.join(out, f'{f:05d}.jpg')
            if os.path.exists(path): continue
            k = f - last; ec = Image.open(os.path.join(HERE, 'end', f'{k:04d}.png')).convert('RGB')
            im = grade(ec, f)
            if hold is not None and k < 10: im = Image.blend(hold, im, es((k + 1) / 10))
            im.save(path, quality=94)

def end():
    os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/opt/pw-browsers')
    from playwright.sync_api import sync_playwright
    out = os.path.join(HERE, 'end'); os.makedirs(out, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--allow-file-access-from-files', '--no-sandbox'])
        pg = b.new_page(viewport={'width': W, 'height': H}); pg.goto('file://' + os.path.join(HERE, 'endcard.html'))
        pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(800)
        for k in range(int(END_LEN * FPS)):
            pg.evaluate(f'render({k / FPS})'); pg.screenshot(path=os.path.join(out, f'{k:04d}.png'))
        b.close()

def encode():
    out = os.path.join(HERE, 'wild-creators-remaster-1080p.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(HERE, 'frames', '%05d.jpg'), '-i', os.path.join(HERE, 'sound.wav'),
                    '-vf', 'scale=in_color_matrix=bt601:in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow',
                    '-b:v', '12M', '-maxrate', '16M', '-bufsize', '24M', '-g', '48', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
                    '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], check=True)
    print('wrote', out)

if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'end': end()
    elif m == 'frames': frames(int(sys.argv[2]), int(sys.argv[3]))
    elif m == 'encode': encode()
    print('total frames', TOTAL)
