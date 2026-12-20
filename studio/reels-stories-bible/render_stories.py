"""Render every story graphic in stories.html to stories/<name>.jpg (1080x1920; 02b is 1080x1350)."""
import pathlib, sys
from playwright.sync_api import sync_playwright
here = pathlib.Path(__file__).resolve().parent
out = here / 'stories'; (out / 'highlights').mkdir(parents=True, exist_ok=True)
only = sys.argv[1:]
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1920})
    pg.goto((here / 'stories.html').as_uri()); names = pg.evaluate('FRAMES')
    for n in names:
        if only and not any(o in n for o in only): continue
        pg.goto((here / 'stories.html').as_uri() + '?f=' + n)
        pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(150)
        el = pg.query_selector('.f'); el.screenshot(path=str(out / f'{n}.jpg'), type='jpeg', quality=92)
        print(n)
    b.close()
