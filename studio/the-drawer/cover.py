"""Covers: cover-hi.jpg and cover-en.jpg (1080x1920; title sits inside the 3:4 profile-grid crop)."""
import os
from PIL import Image, ImageFilter
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/opt/pw-browsers')
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__))
Image.open(os.path.join(H, 'fr/00372.png')).convert('RGB').resize((1080, 1920), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 80, 2)).save(os.path.join(H, 'stills', '_bg.png'))
T = dict(hi=('Is drawer se', 'koi wapas nahi aaya.'), en=('Nobody leaves', 'this drawer.'))
with sync_playwright() as p:
    b = p.chromium.launch(args=['--allow-file-access-from-files']); pg = b.new_page(viewport={'width': 1080, 'height': 1920}); f = os.path.join(H, '_c.html')
    for l, (x, y) in T.items():
        tape = lambda t, r, s: f'<div><span style="display:inline-block;background:#F2E6C9;color:#241A12;padding:14px 38px 22px;font-size:{s}px;transform:rotate({r}deg);box-shadow:0 14px 30px rgba(0,0,0,.5);clip-path:polygon(0 4%,1.2% 14%,.2% 28%,1.3% 42%,.1% 57%,1.2% 72%,.2% 86%,.8% 100%,99.2% 98%,100% 84%,98.8% 70%,99.9% 55%,98.9% 40%,100% 26%,98.8% 12%,99.6% 0)">{t}</span></div>'
        open(f, 'w').write(f'<meta charset=utf-8><style>@font-face{{font-family:Outfit;src:url(fonts/outfit-latin.woff2);font-weight:100 900}}*{{margin:0}}body{{font-family:Outfit;font-weight:800;letter-spacing:-.02em;background:url(stills/_bg.png);width:1080px;height:1920px;overflow:hidden}}</style><div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 58%,transparent 45%,rgba(0,0,0,.5))"></div><div style="position:absolute;top:1405px;width:1080px;text-align:center;line-height:1.1">{tape(x, -2, 92)}<div style="height:2px"></div>{tape(y, 1.2, 84 if l == "hi" else 100)}</div>')
        pg.goto('file://' + f); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(200); pg.screenshot(path=os.path.join(H, f'cover-{l}.jpg'), type='jpeg', quality=93)
    os.remove(f); b.close()
