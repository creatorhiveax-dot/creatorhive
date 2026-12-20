"""Build CreatorChahiye_Reels_Stories_Bible.pdf from BIBLE.md + logos + story graphics."""
import pathlib, re, markdown
from playwright.sync_api import sync_playwright
here = pathlib.Path(__file__).resolve().parent
md = (here / 'BIBLE.md').read_text()
# python-markdown needs a blank line before a list that follows a paragraph
lines, out = md.split('\n'), []
isl = lambda l: bool(re.match(r'\s*([-*]|\d+\.)\s', l))
for l in lines:
    if isl(l) and out and out[-1].strip() and not isl(out[-1]): out.append('')
    out.append(l)
md = '\n'.join(out)
html = markdown.markdown(md, extensions=['tables'])
html = re.sub(r'<hr\s*/?>', '', html)
# every numbered section starts on a new page
html = re.sub(r'<h2>(\d+ ·)', r'<h2 class="pb">\1', html)
# visual logo sheet after the logo table
brands = [('thub','T-Hub'),('hirelayer','HireLayer'),('qwipo','Qwipo'),('swipe','Swipe'),(None,'TurboHire'),
          ('mitube','MI TUBE'),('marg','Marg'),('persaura','Persaura'),('eatpur','EatPur Naturals'),('dnome','D-NOME')]
cells = ''.join(
    f'<div class="lg"><div class="ch{" dk" if f=="marg" else ""}">' + (f'<img src="assets/logos/{f}.png">' if f else '<b>TurboHire</b>') +
    f'</div><span>{n}</span></div>' for f, n in brands)
logo_sheet = f'<div class="logos">{cells}</div>'
html = re.sub(r'(<h2 class="pb">2 ·.*?)(<table>)', lambda m: m.group(1) + logo_sheet + m.group(2), html, count=1, flags=re.S)
# story gallery at the end of section 8
# small thumbnails keep the PDF light
from PIL import Image
th = here / '.thumbs'; (th / 'highlights').mkdir(parents=True, exist_ok=True)
for q in list((here / 'stories').glob('*.jpg')) + list((here / 'stories/highlights').glob('*.jpg')):
    im = Image.open(q).convert('RGB'); im.thumbnail((360, 640)); im.save(th / q.relative_to(here / 'stories'), quality=80)
shots = sorted(p.name for p in (here / 'stories').glob('*.jpg'))
hls = sorted(p.name for p in (here / 'stories/highlights').glob('*.jpg'))
gal = '<div class="gal">' + ''.join(f'<figure><img src=".thumbs/{s}"><figcaption>{s}</figcaption></figure>' for s in shots) + '</div>'
gal += '<div class="gal hl">' + ''.join(f'<figure><img src=".thumbs/highlights/{s}"><figcaption>{s[:-4]}</figcaption></figure>' for s in hls) + '</div>'
html = html.replace('<h2 class="pb">9 ·', gal + '<h2 class="pb">9 ·', 1)
# drop the markdown H1 (the cover replaces it)
html = re.sub(r'^<h1>.*?</h1>', '', html, count=1, flags=re.S)
page = f'''<!doctype html><html><head><meta charset="utf-8"><title>Reels and Stories Bible</title><style>
@font-face{{font-family:Outfit;src:url(fonts/outfit-latin.woff2) format('woff2');font-weight:100 900}}
@font-face{{font-family:Outfit;src:url(fonts/outfit-latinext.woff2) format('woff2');font-weight:100 900;unicode-range:U+0100-024F,U+20B9}}
@page{{size:A4;margin:15mm 14mm}}
body{{font-family:Outfit,sans-serif;color:#1A1410;font-size:10.3pt;line-height:1.5;margin:0}}
h2{{font-size:21pt;letter-spacing:-.02em;margin:0 0 10px;padding-bottom:8px;border-bottom:4px solid #FF6A00;color:#1A1410}}
h2.pb{{page-break-before:always}}
h3{{font-size:13pt;margin:16px 0 5px;color:#3A1E0E}}
table{{border-collapse:collapse;width:100%;margin:8px 0 12px;font-size:8.8pt;page-break-inside:auto}} tr{{page-break-inside:avoid}}
th,td{{border:1px solid #E2D6C8;padding:5px 7px;text-align:left;vertical-align:top}} th{{background:#FAF1E6}}
code{{font-family:ui-monospace,Menlo,monospace;font-size:8.6pt;background:#F6F1EA;padding:0 3px;border-radius:3px}}
blockquote{{margin:8px 0;padding:8px 12px;border-left:4px solid #FF9142;background:#FFF7EF}}
strong{{color:#000}}
.cover{{height:267mm;margin:-15mm -14mm 0;padding:0 18mm;background:radial-gradient(140mm 110mm at 85% 10%,#4a2410,rgba(10,9,8,0) 70%),#0A0908;color:#FAF7F2;
  display:flex;flex-direction:column;justify-content:center;page-break-after:always;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.cover .t{{font-size:46pt;font-weight:800;letter-spacing:-.035em;line-height:1.02}} .cover .o{{color:#FF6A00}}
.cover p{{font-size:13pt;color:#BFAF9F;max-width:150mm}}
.cover .row{{display:flex;gap:10px;flex-wrap:wrap;margin-top:22px}}
.cover .row span{{border:1px solid rgba(255,145,66,.5);color:#FF9142;border-radius:99px;padding:4px 12px;font-size:10pt;font-weight:600}}
.logos{{display:grid;grid-template-columns:repeat(5,1fr);gap:14px;margin:14px 0;padding:16px;border-radius:12px;background:#0A0908;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.lg{{display:flex;flex-direction:column;align-items:center;gap:6px;color:#FAF7F2;font-weight:600;font-size:9pt}}
.ch{{width:62px;height:62px;border-radius:50%;background:#fff;overflow:hidden;display:flex;align-items:center;justify-content:center}}
.ch img{{width:100%;height:100%;object-fit:contain}} .ch.dk{{background:#0E1F17;padding:8px}} .ch b{{color:#0B3D91;font-size:9pt}}
.gal{{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;margin:10px 0}} .gal.hl{{grid-template-columns:repeat(7,1fr)}}
figure{{margin:0;page-break-inside:avoid}} figure img{{width:100%;border-radius:6px;display:block}} figcaption{{font-size:7pt;color:#6B5D52;margin-top:2px;word-break:break-all}}
</style></head><body>
<div class="cover"><img src="assets/icon-512.png" style="width:74px;border-radius:18px;margin-bottom:26px">
<div class="t">Reels &amp; Stories<br><span class="o">Bible</span></div>
<p style="margin-top:18px">For Muse. Every brand, logo and campaign; the proof lines; reel and story formats; story sequences, highlights and a 14-day plan. Source of truth: creatorchahiye.com, December 2026.</p>
<div class="row"><span>T-Hub · India's largest startup incubator</span><span>10 brands</span><span>5,000+ creators</span><span>20 ready story graphics</span></div></div>
{html}</body></html>'''
(here / 'bible.html').write_text(page)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page()
    pg.goto((here / 'bible.html').as_uri()); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
    pg.pdf(path=str(here / 'CreatorChahiye_Reels_Stories_Bible.pdf'), format='A4', print_background=True,
           margin={'top': '15mm', 'bottom': '15mm', 'left': '14mm', 'right': '14mm'})
    b.close()
print('ok')
