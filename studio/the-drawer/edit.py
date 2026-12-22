"""Final edit: fr/*.png (12 poses/s, 720x1280) -> 1080x1920 at 24 fps with film texture, hand-placed subtitles and sound.
  python3 edit.py subs            -> subs/*.png
  python3 edit.py out.mp4 [voice.mp3 is mixed separately, see README]"""
import os, sys, subprocess, numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from cues import *
FR = os.path.join(H, os.environ.get('FR', 'fr')); N = int(END * FPS)
LANG = os.environ.get('LANG_', 'en'); SMALL = bool(os.environ.get('SMALL')); SUB = 'subs_' + LANG; Q = LANG == 'hi'
CAP = sorted([(a, b, (h if Q else x), 1) for a, b, x, h in STORY] + [(a, b + .25, (h if Q else x), 0) for a, b, _, x, h in SCRIPT])
def subs():
    os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/opt/pw-browsers'); from playwright.sync_api import sync_playwright
    os.makedirs(os.path.join(H, SUB), exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--allow-file-access-from-files']); pg = b.new_page(viewport={'width': 1080, 'height': 1920}); f = os.path.join(H, f'_s_{LANG}.html')
        for i, (a, z, x, tape) in enumerate(CAP):
            sh = [n for n, q in SHOTS if q <= a + .01][-1]; css = 'top:%dpx;white-space:nowrap' % {'drop': 1290 if tape else 1470, 'room': 925, 'bar1': 1530, 'bar2': 1530, 'last': 1492, 'box': 850 if tape else 1500}.get(sh, 1470)   # clear of faces, labels and the app's own buttons
            chip = ';display:inline-block;background:rgba(24,15,10,.94);-webkit-text-stroke:0;padding:14px 40px 20px;border-radius:14px' if sh == 'last' else ''      # this line sits on the bottle's own label
            inner = f'<span style="display:inline-block;background:#F2E6C9;color:#241A12;padding:16px 34px 20px;font-weight:700;font-size:{min(60, 1860 / len(x)):.0f}px;transform:rotate(-1.6deg);box-shadow:0 10px 22px rgba(0,0,0,.35);clip-path:polygon(0 4%,1.2% 14%,.2% 28%,1.3% 42%,.1% 57%,1.2% 72%,.2% 86%,.8% 100%,99.2% 98%,100% 84%,98.8% 70%,99.9% 55%,98.9% 40%,100% 26%,98.8% 12%,99.6% 0)">{x}</span>' if tape else f'<span style="font-weight:700;font-size:{min(68, 1960 / len(x)):.0f}px;line-height:1.16;letter-spacing:-.015em;color:#fff;-webkit-text-stroke:11px rgba(24,15,10,.92);paint-order:stroke fill{chip}">{x}</span>'
            open(f, 'w').write(f'<meta charset=utf-8><style>@font-face{{font-family:Outfit;src:url(fonts/outfit-latin.woff2);font-weight:100 900}}*{{margin:0}}body{{font-family:Outfit}}</style><div style="position:absolute;left:0;width:1080px;{css};text-align:center">{inner}</div>'); pg.goto('file://' + f); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(120); pg.screenshot(path=os.path.join(H, SUB, f'{i:02d}.png'), omit_background=True)
        os.remove(f); b.close()
VIG = None
def pose(k):
    global VIG
    if SMALL:   # quick look for checking story and timing
        im = Image.open(os.path.join(FR, f'{k:05d}.png')).convert('RGB').resize((540, 960), Image.BICUBIC); t = (k + .5) / FPS
        for i, (s, e, *_) in enumerate(CAP):
            if s <= t < min(e, CAP[i + 1][0] if i + 1 < len(CAP) else 99): c = Image.open(os.path.join(H, SUB, f'{i:02d}.png')).resize((540, 960), Image.LANCZOS); im.paste(c, (0, 0), c)
        return im.tobytes()
    rng = np.random.default_rng(k); im = Image.open(os.path.join(FR, f'{k:05d}.png')).convert('RGB').resize((1088, 1934), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 70, 2))
    ox, oy = 4 + rng.integers(-1, 2), 7 + rng.integers(-1, 2); a = np.asarray(im.crop((ox, oy, ox + 1080, oy + 1920)), np.float32) / 255      # a hair of gate weave
    if VIG is None: y, x = np.mgrid[0:1920, 0:1080]; VIG = 1 - .2 * np.clip(((x / 540 - 1) ** 2 * .55 + (y / 960 - 1) ** 2 * .75) - .35, 0, 1)[..., None]
    a = a * VIG * (1 + rng.normal(0, .006)); a = a + np.array([.012, .008, .004]) * (1 - a); l = a.mean(2, keepdims=True)
    g = rng.normal(0, 1, (960, 540)).astype(np.float32); g = np.asarray(Image.fromarray(g).resize((1080, 1920), Image.BICUBIC)) * .6 + rng.normal(0, .55, (1920, 1080)); a += g[..., None] * .017 * (1.15 - l)
    t = (k + .5) / FPS; im = Image.fromarray((a.clip(0, 1) * 255 + .5).astype(np.uint8))
    for i, (s, e, *_) in enumerate(CAP):
        if s <= t < min(e, CAP[i + 1][0] if i + 1 < len(CAP) else 99): c = Image.open(os.path.join(H, SUB, f'{i:02d}.png')); im.paste(c, (0, 0), c)
    return im.tobytes()
COMP = 'acompressor=threshold=-32dB:ratio=2.2:attack=15:release=350'      # brings the quiet scenes up to phone-speaker level
def main(out):
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', os.path.join(H, 'sound.wav'), '-af', COMP + ',ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; gain = -13.8 - float(m.rsplit('I:', 1)[1].split()[0])
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '540x960' if SMALL else '1080x1920', '-r', str(FPS), '-i', '-', '-i', os.path.join(H, 'sound.wav'), '-vf', 'fps=24,scale=out_color_matrix=bt709:out_range=tv', '-af', f'{COMP},volume={gain}dB,aresample=192000,alimiter=limit=0.8:attack=4:release=60:level=0,aresample=48000', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-maxrate', '10M', '-bufsize', '20M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', out], stdin=subprocess.PIPE)
    with ProcessPoolExecutor(int(os.environ.get('WORKERS', 3))) as ex:
        for b in ex.map(pose, range(N), chunksize=6): p.stdin.write(b)
    p.stdin.close(); p.wait()
if __name__ == '__main__': subs() if sys.argv[1] == 'subs' else main(sys.argv[1])
