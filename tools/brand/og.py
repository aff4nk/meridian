import os
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(HERE));SITE=os.path.join(ROOT,'site')
from playwright.sync_api import sync_playwright
FD=os.path.join(ROOT,'tests','node_modules','@fontsource-variable')
logo='<svg viewBox="-20 -20 240 240" width="250" height="250"><circle cx="100" cy="100" r="88" fill="none" stroke="#f1e8d3" stroke-width="6.5"/><circle cx="100" cy="100" r="64" fill="none" stroke="#f1e8d3" stroke-width="4.5" opacity=".45"/><path d="M100 12V188" stroke="#e0b865" stroke-width="3.5" opacity=".6"/><g transform="rotate(70 100 100)"><path d="M100 26L118 100H82z" fill="#e0b865"/><path d="M100 174L118 100H82z" fill="#f1e8d3" opacity=".92"/></g><circle cx="100" cy="100" r="10.5" fill="#07111f" stroke="#e0b865" stroke-width="5"/></svg>'
stars=''.join(f'<i style="left:{(i*137)%1200}px;top:{(i*71)%420}px;opacity:{.25+(i%5)*.12}"></i>' for i in range(70))
html=f"""<html><head><style>
@font-face{{font-family:'Unbounded';src:url('file://{FD}/unbounded/files/unbounded-latin-wght-normal.woff2');font-weight:200 900}}
@font-face{{font-family:'Bricolage Grotesque';src:url('file://{FD}/bricolage-grotesque/files/bricolage-grotesque-latin-wght-normal.woff2');font-weight:200 800}}
body{{margin:0}}.c{{position:relative;width:1200px;height:630px;overflow:hidden;background:radial-gradient(70% 90% at 50% 105%,#2a4f7a 0%,#12365a 35%,#07111f 80%);display:flex;align-items:center;justify-content:center;gap:56px;font-family:'Bricolage Grotesque'}}
i{{position:absolute;width:3px;height:3px;border-radius:50%;background:#fff}}
.t{{position:relative;z-index:2}}svg{{position:relative;z-index:2}}.t h1{{margin:0;font:700 104px 'Unbounded';letter-spacing:.06em;background:linear-gradient(180deg,#fff6d8,#e0b865);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 2px 0 rgba(0,0,0,.25))}}
.t p{{margin:14px 0 0 6px;font:500 38px 'Bricolage Grotesque';color:#c9d3dc}}
.sea{{position:absolute;left:0;right:0;bottom:0;height:90px;background:linear-gradient(180deg,#12304d,#0a1d31)}}
.moon{{position:absolute;right:120px;top:70px;width:70px;height:70px;border-radius:50%;background:radial-gradient(circle at 70% 50%,#f6ecd0 48%,#0b1a2c 50%);box-shadow:0 0 40px 10px rgba(246,236,208,.2)}}
</style></head><body><div class="c">{stars}<div class="moon"></div>{logo}<div class="t"><h1><span>M</span><span>E</span><span>R</span><span>I</span><span>D</span><span>I</span><span>A</span><span>N</span></h1><p>Five questions. One voyage a day.</p></div><div class="sea"></div></div></body></html>"""
open(os.path.join(HERE,'og.html'),'w').write(html)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox','--allow-file-access-from-files'])
    pg=b.new_page(viewport={'width':1200,'height':630});pg.goto('file://'+os.path.join(HERE,'og.html'));pg.wait_for_timeout(800)
    pg.screenshot(path=os.path.join(SITE,'og.png'));b.close()
