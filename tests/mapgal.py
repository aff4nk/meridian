"""Render the voyage map for many days, states and screen shapes into one contact sheet per run.
usage: python3 mapgal.py OUT.png [days] [sizes] [states]
  days: comma list (default 6,7,8,9,10,11,12,13)
  sizes: comma list of WxH (default 402x230)
  states: comma list of mid2,end0..end5 (default mid2,end5,end2)"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import *
from mui import page,STU
from playwright.sync_api import sync_playwright
from PIL import Image
out=sys.argv[1]
days=[int(x) for x in (sys.argv[2] if len(sys.argv)>2 else '6,7,8,9,10,11,12,13').split(',')]
sizes=[tuple(map(int,s.split('x'))) for s in (sys.argv[3] if len(sys.argv)>3 else '402x230').split(',')]
states=(sys.argv[4] if len(sys.argv)>4 else 'mid2,end5,end2').split(',')
still=len(sys.argv)>5 and sys.argv[5]=='still'
tiles=[]
with sync_playwright() as p:
    b,pg,errs=page(p,1400,900,STU)
    pg.evaluate("document.getElementById('sgo').click()");pg.wait_for_timeout(700)
    pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.classList.remove('on'))")
    if still: pg.add_style_tag(content="*{animation-play-state:paused!important}")
    for d in days:
        pg.evaluate(f"stJump({d})");pg.wait_for_timeout(150)
        for st in states:
            n=int(st[-1]);end=st.startswith('end')
            pg.evaluate(f"""(()=>{{G.res=G.qs.map((q,i)=>({{done:{'true' if end else 'i<'+str(n)},o:i<{n}?'ok':'miss',v:''}}));G.sum={'1' if end else 'null'};G.arr={'true' if end and n==5 else 'false'};}})()""")
            for (w,h) in sizes:
                svg=pg.evaluate(f"mapSvg(true,{{end:true,A:{w}/{h},fill:true}})")
                pg.evaluate("""([w,h,svg])=>{let t=document.getElementById('tst');if(!t){t=document.createElement('div');t.id='tst';document.body.appendChild(t)}
                  t.style.cssText=`position:fixed;left:0;top:0;width:${w}px;height:${h}px;z-index:99999;overflow:hidden;border-radius:16px`;t.className='smap';t.innerHTML=svg;t.hidden=false}""",[w,h,svg])
                pg.wait_for_timeout(1700 if not still else 120)
                fn=OUT+f'/d{d}_{st}_{w}x{h}.png';pg.locator('#tst').screenshot(path=fn);tiles.append((fn,f'{d} {st} {w}x{h}'))
    print('errs',errs);b.close()
# contact sheet
from PIL import ImageDraw
ims=[Image.open(f) for f,_ in tiles];cols=min(len(states)*len(sizes),4)
W=max(i.width for i in ims);H=max(i.height for i in ims)+16
rows=(len(ims)+cols-1)//cols;sheet=Image.new('RGB',(cols*(W+8),rows*(H+8)),(20,20,28));dr=ImageDraw.Draw(sheet)
for k,(im,(f,lab)) in enumerate(zip(ims,tiles)):
    x=(k%cols)*(W+8);y=(k//cols)*(H+8);sheet.paste(im,(x,y+16));dr.text((x+4,y+2),lab,fill=(230,230,230))
sheet.save(out);print(out,sheet.size)
