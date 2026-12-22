"""Renderer for the Christmas reel. Usage:
  python3 render.py cues                      -> cues.json (shot starts, dialogue timing) for sound.py
  python3 render.py test 1.0 5.5              -> stills/ (1080x1920)
  python3 render.py thumb                     -> thumbnail.jpg
  python3 render.py full A Z [offer|plain]    -> 1080x1920 frames A..Z-1 at 30 fps into fr_<variant>/, resumable"""
import sys, io, os, json, numpy as np
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/opt/pw-browsers')
from playwright.sync_api import sync_playwright
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30; mode = sys.argv[1]
var = sys.argv[4] if mode == 'full' and len(sys.argv) > 4 else ('plain' if os.environ.get('PLAIN') else 'offer')
PAGE = 'file://' + os.path.join(HERE, 'film.html') + ('?offer=0' if var == 'plain' else '')
with sync_playwright() as p:
    b = p.chromium.launch(args=['--allow-file-access-from-files', '--no-sandbox'])
    pg = b.new_page(viewport={'width': 1080, 'height': 1920}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(PAGE); pg.wait_for_timeout(800)
    if errs: print('errors:', errs[:3]); sys.exit(1)
    cues = json.loads(pg.evaluate('JSON.stringify(cues())')); pg.evaluate(f"render({cues['T0']['end']}+2)"); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
    if mode == 'cues': json.dump(cues, open(os.path.join(HERE, 'cues.json'), 'w')); print(cues['END'], cues['T0'])
    elif mode == 'test':
        os.makedirs(os.path.join(HERE, 'stills'), exist_ok=True)
        for t in sys.argv[2:]: pg.evaluate(f'render({t})'); pg.screenshot(path=os.path.join(HERE, 'stills', f'{float(t):06.2f}.jpg'), type='jpeg', quality=88)
    elif mode == 'thumb':
        pg.evaluate('renderThumb()'); pg.screenshot(path=os.path.join(HERE, 'thumbnail.jpg'), type='jpeg', quality=93)
    else:
        FR = os.path.join(HERE, 'fr_' + var); os.makedirs(FR, exist_ok=True); a, z = int(sys.argv[2]), int(sys.argv[3])
        T0 = cues['T0']   # 180-degree shutter blur on the fast shots
        HI = [(T0['deal'], T0['mail']), (T0['photo'], T0['photo'] + .6), (T0['flood'] + .3, T0['sleigh'] + 1)]
        for f in range(a, z):
            out = f'{FR}/{f:05d}.jpg'
            if os.path.exists(out): continue
            S = 4 if any(x <= f / FPS <= y for x, y in HI) else 1; acc = 0
            for s in range(S):
                pg.evaluate(f'render({max(0, (f + s / S * .5) / FPS)})')
                acc = acc + np.asarray(Image.open(io.BytesIO(pg.screenshot(type='jpeg', quality=95))), dtype=np.float32)
            Image.fromarray((acc / S + .5).astype(np.uint8)).save(out + '.tmp', 'JPEG', quality=95, subsampling=0); os.replace(out + '.tmp', out)
    print('errors:', errs[:3]); b.close()
