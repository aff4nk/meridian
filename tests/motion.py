"""Reduce Motion on (and animations skipped): nothing the player needs may stay invisible.
   python3 tests/motion.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import OUT, launch
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'boards.py')).read().split('\nfails = []')[0])   # HOST, route
from playwright.sync_api import sync_playwright
fails = []
def ok(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name, '' if cond else extra)
    if not cond: fails.append(name)
HIDDEN = """(sel)=>[...document.querySelectorAll(sel)].filter(e=>{const r=e.getBoundingClientRect(),c=getComputedStyle(e);if(!r.width||!r.height||c.display==='none'||c.visibility==='hidden'||e.closest('[hidden],.modal:not(.on)'))return false;
 let o=1;for(let x=e;x&&x!==document;x=x.parentElement)o*=+getComputedStyle(x).opacity;return o<.05}).map(e=>(e.id?'#'+e.id:'')+'.'+String(e.className&&e.className.baseVal!=null?e.className.baseVal:e.className).split(' ').join('.')+' '+(e.textContent||'').trim().slice(0,30))"""
with sync_playwright() as p:
    b = launch(p)
    for mode in ['reduce', 'stalled']:
        c = b.new_context(viewport={'width': 390, 'height': 844}, reduced_motion='reduce' if mode == 'reduce' else 'no-preference', service_workers='block'); c.route(HOST + '/**', route)
        g = c.new_page(); errs = []; g.on('pageerror', lambda e: errs.append(str(e)))
        g.goto(HOST + '/')
        if mode == 'stalled':   # animations that never run, as on some phones in low power
            g.evaluate("document.getAnimations().forEach(a=>a.pause())"); g.wait_for_timeout(5000)
        else:
            g.wait_for_timeout(600)
        hid = g.evaluate("(H)=>eval(H)('#splash .sgo,#splash .swm span,#splash .swel,#splash .sbr,#splash .sst')", HIDDEN)
        ring = g.evaluate("getComputedStyle(document.querySelector('.compass .d')).strokeDashoffset")
        ok(f'{mode}: title screen fully shown', not hid and ring in ('0', '0px'), str(hid) + ' ring=' + ring)
        g.screenshot(path=f'{OUT}/motion_{mode}.png')
        if mode == 'reduce':
            g.evaluate("ls.set(KS,1)"); g.click('#sgo'); g.wait_for_timeout(800)
            hid = g.evaluate("(H)=>eval(H)('#app *')", HIDDEN)
            ok('reduce: question screen has nothing stuck invisible', not hid, str(hid[:8]))
            g.evaluate("document.querySelectorAll('.modal').forEach(m=>m.classList.remove('on'));G.res=G.qs.map((q,i)=>({done:true,o:i==2?'miss':'ok',v:q.ans}));G.idx=5;G.rec=false;G.sum=null;finish();view='done';render();layout()"); g.wait_for_timeout(800)
            hid = g.evaluate("(H)=>eval(H)('#app *')", HIDDEN)
            ok('reduce: result screen has nothing stuck invisible', not hid, str(hid[:8]))
            g.screenshot(path=f'{OUT}/motion_reduce_result.png', full_page=True)
        ok(f'{mode}: no page errors', not errs, str(errs))
        c.close()
    b.close()
print('FAILS', fails)
