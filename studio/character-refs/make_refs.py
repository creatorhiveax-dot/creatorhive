"""Renders character reference images for AI video tools -> out/<name>_clean.png (upload these) and out/<name>_sheet.png (for people).
Usage: python3 make_refs.py"""
import os
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH', '/opt/pw-browsers')
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
exe = '/opt/pw-browsers/chromium' if os.path.exists('/opt/pw-browsers/chromium') else None
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=exe, args=['--allow-file-access-from-files', '--no-sandbox'])
    pg = b.new_page(viewport={'width': 768, 'height': 1024}, device_scale_factor=2); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + os.path.join(HERE, 'refs.html')); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(600)
    for k in ['kabir', 'tara', 'monk', 'herd']:
        for mode in ['clean', 'sheet']:
            pg.evaluate(f'{mode}("{k}")'); pg.wait_for_timeout(100)
            pg.locator('#s').screenshot(path=os.path.join(OUT, f'{k}_{mode}.png'))
    print('errors:', errs[:3]); b.close()
