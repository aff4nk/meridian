import sys,os,json,base64;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import SITE,launch
from playwright.sync_api import sync_playwright
ROOT=SITE;HOST='https://playmeridian.test'
def route(rt):
    u=rt.request.url.replace(HOST,'').split('#')[0].split('?')[0] or '/'
    f=ROOT+('/index.html' if u=='/' else u)
    if os.path.isfile(f):
        ct={'html':'text/html','js':'text/javascript','png':'image/png','webmanifest':'application/manifest+json'}.get(f.rsplit('.',1)[-1],'application/octet-stream')
        rt.fulfill(status=200,body=open(f,'rb').read(),headers={'content-type':ct})
    else: rt.fulfill(status=404,body='')
with sync_playwright() as p:
    b=launch(p);ctx=b.new_context(viewport={'width':390,'height':844},service_workers='block');pg=ctx.new_page();errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    ctx.route(HOST+'/**',route)
    # a claude.ai player carries their progress over in one tap
    carry={'v':1,'p':{'xp':420,'played':5,'streak':3,'last':6,'best':3,'right':16,'asked':25,'hist':{'5':{'o':'ooomm','s':45}},'tips':{'lg':1,'st':1}},'deck':[{'a':'Sinai','day':6,'seen':0}],'d':None}
    enc=base64.urlsafe_b64encode(json.dumps(carry).encode()).decode().rstrip('=')
    pg.goto(HOST+'/#carry='+enc);pg.wait_for_timeout(1500)
    st=pg.evaluate("({own:OWN,site:SITE,xp:P.xp,streak:P.streak,deck:deck().map(x=>x.a),hash:location.hash,share:(()=>{try{return shareText().split('\\n').pop()}catch(e){return e.message}})(),manifest:!!document.querySelector('link[rel=manifest]'),apple:!!document.querySelector('link[rel=apple-touch-icon]'),og:document.querySelector('meta[property=\"og:image\"]').content})")
    print(st)
    pg.evaluate("document.getElementById('sgo').click()");pg.wait_for_timeout(800)
    print('help on carried player:',pg.evaluate("document.getElementById('mHelp').classList.contains('on')"))
    pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.classList.remove('on'));openMenu()");pg.wait_for_timeout(300)
    print('menu:',pg.evaluate("document.getElementById('menuBody').innerText").replace('\n',' | ')[:400])
    pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.classList.remove('on'));openReport(null)");pg.wait_for_timeout(300)
    print('report buttons:',pg.evaluate("[...document.querySelectorAll('#repBody .btn')].map(b=>b.textContent)"))
    print('errors',errs);b.close()
