import sys,json,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import GAME,STUDIO,FONTS,OUT,launch
from playwright.sync_api import sync_playwright
FD=FONTS
css=f"""@font-face{{font-family:'Unbounded';src:url('file://{FD}/unbounded/files/unbounded-latin-wght-normal.woff2');font-weight:200 900}}
@font-face{{font-family:'Bricolage Grotesque';src:url('file://{FD}/bricolage-grotesque/files/bricolage-grotesque-latin-wght-normal.woff2');font-weight:200 800}}"""
STU=STUDIO
def page(p,w,h,url,init=None):
    b=launch(p)
    pg=b.new_page(viewport={'width':w,'height':h},device_scale_factor=1);errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    if init: pg.add_init_script(init)
    pg.goto(url);pg.add_style_tag(content=css);pg.wait_for_timeout(1800)
    return b,pg,errs
def flow(w,h,tag,url=GAME,init=None,answers=None):
    with sync_playwright() as p:
        b,pg,errs=page(p,w,h,url,init)
        pg.screenshot(path=OUT+f'/v_{tag}_0splash.png')
        pg.evaluate("document.getElementById('sgo').click()");pg.wait_for_timeout(900)
        pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.classList.remove('on'))");pg.wait_for_timeout(300)
        pg.screenshot(path=OUT+f'/v_{tag}_1home.png',full_page=True)
        pg.click('.vlog >> visible=true');pg.wait_for_timeout(400);pg.screenshot(path=OUT+f'/v_{tag}_2log.png')
        pg.keyboard.press('Escape');pg.wait_for_timeout(200)
        lo=pg.evaluate("document.querySelector('#mLog').classList.contains('on')")
        pg.click('#go');pg.wait_for_timeout(400);pg.screenshot(path=OUT+f'/v_{tag}_3play.png')
        ans=answers or pg.evaluate("G.qs.map((q,i)=>i==2?'zzzz':i==3?q.ans.slice(0,-1)+'x':q.ans)")
        for i,a in enumerate(ans):
            pg.fill('#g',a);pg.press('#g','Enter');pg.wait_for_timeout(2000)
            if i==0: pg.screenshot(path=OUT+f'/v_{tag}_4result.png')
            pg.click('#nx');pg.wait_for_timeout(450)
        pg.wait_for_timeout(2200);pg.screenshot(path=OUT+f'/v_{tag}_5done.png',full_page=True)
        st=pg.evaluate("shareText()")
        pg.click('#shr');pg.wait_for_timeout(1600);pg.screenshot(path=OUT+f'/v_{tag}_6share.png')
        src=pg.evaluate("document.getElementById('cardImg').src")
        if w>=1000:
            import base64;open(OUT+f'/v_{tag}_card.png','wb').write(base64.b64decode(src.split(',')[1]))
        ov=pg.evaluate("document.documentElement.scrollWidth-innerWidth")
        sr=pg.evaluate("document.getElementById('sr').textContent")
        print(tag,'overflow',ov,'logClosedByEsc',not lo,'errs',errs);print(st);print('sr:',sr);b.close()
if __name__=='__main__':
    for a in sys.argv[1:]:
        w,h=map(int,a.split('x'));flow(w,h,a)
