import os
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(HERE));SITE=os.path.join(ROOT,'site')
from playwright.sync_api import sync_playwright
mk=open(os.path.join(HERE,'mark_medium.svg')).read().replace("<svg xmlns='http://www.w3.org/2000/svg' viewBox='-20 -20 240 240'>","").replace('</svg>','')
svg='''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="{s}" height="{s}"><defs><radialGradient id="g" cx=".5" cy=".38" r=".75"><stop offset="0" stop-color="#15395f"/><stop offset=".7" stop-color="#0a1b30"/><stop offset="1" stop-color="#07111f"/></radialGradient></defs><rect width="200" height="200" fill="url(#g)"/><g transform="translate(34 34) scale(.55)"><g transform="translate(20 20)">'''+mk+'''</g></g></svg>'''
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    for s,name in ((512,'icon-512.png'),(192,'icon-192.png'),(180,'apple-touch-icon.png')):
        pg=b.new_page(viewport={'width':s,'height':s});pg.set_content('<html><body style="margin:0">'+svg.format(s=s)+'</body></html>');pg.screenshot(path=os.path.join(SITE,name),clip={'x':0,'y':0,'width':s,'height':s})
    b.close()
print('icons done')
