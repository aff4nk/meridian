"""The link-preview picture for board invites (site/invite.png, 1200x630): two of the game's ships sailing together.
   python3 tools/brand/invite.py   (needs build/game/index.html: run src/build.py first)"""
import os, json
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(HERE));SITE=os.path.join(ROOT,'site')
from playwright.sync_api import sync_playwright
FD=os.path.join(ROOT,'tests','node_modules','@fontsource-variable')
logo='<svg viewBox="-20 -20 240 240" width="74" height="74"><circle cx="100" cy="100" r="88" fill="none" stroke="#f1e8d3" stroke-width="9"/><circle cx="100" cy="100" r="64" fill="none" stroke="#f1e8d3" stroke-width="6" opacity=".45"/><path d="M100 12V188" stroke="#e0b865" stroke-width="5" opacity=".6"/><g transform="rotate(70 100 100)"><path d="M100 26L118 100H82z" fill="#e0b865"/><path d="M100 174L118 100H82z" fill="#f1e8d3" opacity=".92"/></g><circle cx="100" cy="100" r="11" fill="#07111f" stroke="#e0b865" stroke-width="6"/></svg>'
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox','--allow-file-access-from-files'])
    g=b.new_page();g.goto('file://'+os.path.join(ROOT,'build','game','index.html'));g.wait_for_timeout(500)
    ships=g.evaluate("[SHIPS[4],SHIPS[3]]");paints=g.evaluate("[PAINTS.classic,PAINTS.ember||PAINTS.classic]")
    def pv(pt):return ';'.join(f'--{v}:{pt[k]}' for v,k in [('ps1','s1'),('ps2','s2'),('pa1','a1'),('pa2','a2'),('ph1','h1'),('ph2','h2')] if pt.get(k))
    stars=''.join(f'<i style="left:{(i*137)%1200}px;top:{(i*71)%380}px;opacity:{.22+(i%5)*.12}"></i>' for i in range(64))
    html=f"""<html><head><style>
@font-face{{font-family:'Unbounded';src:url('file://{FD}/unbounded/files/unbounded-latin-wght-normal.woff2');font-weight:200 900}}
@font-face{{font-family:'Bricolage Grotesque';src:url('file://{FD}/bricolage-grotesque/files/bricolage-grotesque-latin-wght-normal.woff2');font-weight:200 800}}
body{{margin:0}}.c{{position:relative;width:1200px;height:630px;overflow:hidden;background:radial-gradient(80% 90% at 70% 100%,#2c5682 0%,#143a60 38%,#07111f 82%);font-family:'Bricolage Grotesque'}}
i{{position:absolute;width:3px;height:3px;border-radius:50%;background:#fff}}
.moon{{position:absolute;right:96px;top:58px;width:64px;height:64px;border-radius:50%;background:radial-gradient(circle at 70% 50%,#f6ecd0 48%,#0b1a2c 50%);box-shadow:0 0 40px 10px rgba(246,236,208,.2)}}
.sea{{position:absolute;left:0;right:0;bottom:0;height:150px;background:linear-gradient(180deg,#16395c,#0a1d31)}}
.glint{{position:absolute;bottom:0;right:150px;width:330px;height:150px;background:linear-gradient(180deg,rgba(246,236,208,.16),rgba(246,236,208,0));clip-path:polygon(40% 0,60% 0,100% 100%,0 100%)}}
.wake{{position:absolute;height:3px;border-radius:3px;background:linear-gradient(90deg,rgba(241,232,211,0),rgba(241,232,211,.55))}}
.sh{{position:absolute}}.sh svg{{width:100%;height:auto;display:block;filter:drop-shadow(0 6px 10px rgba(0,0,0,.35))}}
.brand{{position:absolute;left:72px;top:64px;display:flex;align-items:center;gap:18px}}
.brand b{{font:700 34px 'Unbounded';letter-spacing:.05em;background:linear-gradient(180deg,#fff6d8,#e0b865);-webkit-background-clip:text;background-clip:text;color:transparent}}
.t{{position:absolute;left:72px;top:196px;width:560px}}
.t h1{{margin:0;font:800 76px/1.02 'Bricolage Grotesque';color:#f1e8d3;letter-spacing:-.01em}}
.t h1 em{{font-style:normal;background:linear-gradient(180deg,#fff6d8,#e0b865);-webkit-background-clip:text;background-clip:text;color:transparent}}
.t p{{margin:22px 0 0;font:500 30px/1.3 'Bricolage Grotesque';color:#c9d3dc}}
</style></head><body><div class="c">{stars}<div class="moon"></div><div class="sea"></div><div class="glint"></div>
<div class="brand">{logo}<b>MERIDIAN</b></div>
<div class="t"><h1>Sail with <em>friends</em></h1><p>Five geography questions a day. See who sails best.</p></div>
<div class="wake" style="left:640px;bottom:118px;width:150px"></div><div class="wake" style="left:820px;bottom:92px;width:130px;opacity:.8"></div>
<div class="sh" style="left:770px;bottom:104px;width:250px;{pv(paints[0])}">{ships[0]}</div>
<div class="sh" style="left:940px;bottom:72px;width:200px;{pv(paints[1])}">{ships[1]}</div>
</div></body></html>"""
    open(os.path.join(HERE,'invite.html'),'w').write(html)
    pg=b.new_page(viewport={'width':1200,'height':630});pg.goto('file://'+os.path.join(HERE,'invite.html'));pg.wait_for_timeout(800)
    pg.screenshot(path=os.path.join(SITE,'invite.png'));b.close()
print('wrote site/invite.png')
