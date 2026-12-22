"""Paper labels and signs -> tex/*.png (typeset in the browser, printed onto the 3D props)."""
import os
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/opt/pw-browsers')
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__))
F = "@font-face{font-family:Outfit;src:url(fonts/outfit-latin.woff2);font-weight:100 900}@font-face{font-family:Baloo;src:url(fonts/baloo2-deva.woff2);font-weight:400 800;unicode-range:U+0900-097F}@font-face{font-family:Baloo;src:url(fonts/baloo2-latin.woff2);font-weight:400 800;unicode-range:U+0-FF}*{margin:0;box-sizing:border-box}body{font-family:Outfit;overflow:hidden}"
C = "display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;width:100vw;height:100vh;"
T = {
 'candle': (900, 420, f'<div style="{C}background:#E9D9BC;color:#3A2A1C"><div style="border:5px solid #3A2A1C;width:840px;height:360px;{C[:-28]}"></div><div style="position:absolute;top:300px;font-weight:600;font-size:52px;letter-spacing:.16em">FIG + HONEY CANDLE</div></div>'),
 'serum': (700, 620, f'<div style="{C}background:#D9D3C4;color:#2B2B2B"><div style="position:absolute;bottom:60px;font-weight:700;font-size:92px;letter-spacing:.1em">SERUM</div><div style="position:absolute;bottom:26px;font-size:32px">30 ml, vitamin something</div></div>'),
 'bar': (700, 1300, f'<div style="width:100vw;height:100vh;background:linear-gradient(#C8452E 0 66%,#EBC25A 66%);color:#FFF1D8;text-align:center;font-weight:800"><div style="position:absolute;top:880px;left:0;right:0;color:#5A1E12;font-size:128px;line-height:.95;letter-spacing:-.02em">PROTEIN<br>BAR</div><div style="position:absolute;top:1150px;left:130px;right:130px;background:#FFF8EA;color:#222;font:600 44px monospace;padding:10px">BEST BEFORE 03/26</div></div>'),
 'liner': (1024, 1024, '<div style="width:1024px;height:1024px;background:#B9B79C">' + ''.join(f'<div style="position:absolute;left:{(i%8)*128+(64 if (i//8)%2 else 0)+20}px;top:{(i//8)*128+24}px;width:22px;height:22px;border-radius:50%;background:#8D5B45;box-shadow:-17px 0 0 -3px #D7CDAE,17px 0 0 -3px #D7CDAE,0 -17px 0 -3px #D7CDAE,0 17px 0 -3px #D7CDAE"></div>' for i in range(64)) + '</div>'),
 'tag': (900, 520, f'<div style="{C}background:#EFE6D2;color:#222"><div style="font-weight:500;font-size:60px">TO:</div><div style="font-weight:800;font-size:92px;line-height:1">someone who<br>opens boxes</div></div>'),
 'line': (1400, 420, f'<div style="{C}background:#F3E9D6;color:#2A1D14;font-weight:700;font-size:128px;line-height:1.08;letter-spacing:-.03em">We find the ones<br>who open the box.</div>'),
 'logo': (1500, 420, f'<div style="{C}background:#1D1714;flex-direction:row;gap:36px;font-weight:800;color:#FAF3E6;font-size:220px;letter-spacing:-.04em;line-height:1"><span>Creator</span><span style="font-family:Baloo;color:#FF6A00;font-size:236px;letter-spacing:0;position:relative;top:14px">चाहिए?</span></div>'),
 'url': (1000, 150, f'<div style="{C}background:#FF6A00;color:#1D1714;font-weight:700;font-size:82px">creatorchahiye.com</div>'),
}
with sync_playwright() as p:
    b = p.chromium.launch(args=['--allow-file-access-from-files']); pg = b.new_page()
    for n, (w, h, body) in T.items():
        f = os.path.join(H, '_t.html'); open(f, 'w').write(f'<meta charset=utf-8><style>{F}</style>{body}'); pg.set_viewport_size({'width': w, 'height': h}); pg.goto('file://' + f); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(150); pg.screenshot(path=os.path.join(H, 'tex', n + '.png'))
    os.remove(f); b.close()
