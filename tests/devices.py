"""Two devices, one account: a day finished on the phone shows as finished on the laptop (never replayed, never counted twice).
   python3 tests/devices.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import OUT, launch
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'boards.py')).read().split('\nfails = []')[0])   # HOST, MOCK, route
from playwright.sync_api import sync_playwright

fails = []
def ok(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name, '' if cond else extra)
    if not cond: fails.append(name)

with sync_playwright() as p:
    b = launch(p)
    def dev():
        c = b.new_context(viewport={'width': 402, 'height': 874}, device_scale_factor=2, service_workers='block'); c.route(HOST + '/**', route)
        g = c.new_page(); errs = []; g.on('pageerror', lambda e: errs.append(str(e))); g.goto(HOST + '/'); g.evaluate(MOCK); g.evaluate("ls.set(KS,1)"); return g, errs
    # phone: sign in, play the day with a clue on question 4 and one miss
    ph, e1 = dev()
    ph.evaluate("FB.U.signInWithPopup()"); ph.wait_for_timeout(300)
    ph.evaluate("G.clue=3;G.res=G.qs.map((q,i)=>({done:true,o:i==2?'miss':'ok',v:i==2?'Atlantis':q.ans}));G.idx=5;G.rec=false;G.sum=null;finish()")
    phone = ph.evaluate("({P:JSON.parse(JSON.stringify(P)),deck:deck(),s:dayScore().e,xp:P.xp})")
    ok('phone scored the day', phone['s'] == 85 - 0 or phone['s'] > 0, str(phone['s']))
    # laptop: old progress from yesterday, not played today; the cloud copy is the phone's
    lp, e2 = dev()
    lp.evaluate("P.xp=40;P.last=dayNum()-1;P.played=1;ls.set(KP,P)")
    lp.evaluate("FB.U.signInWithPopup()"); lp.wait_for_timeout(200)
    lp.evaluate("data=>{window.__db['users/me']={p:data.P,deck:data.deck}}", phone)
    lp.evaluate("view='play';render()"); lp.wait_for_timeout(300)
    lp.evaluate("fbPull()"); lp.wait_for_timeout(1200)
    st = lp.evaluate("({done:allDone(),view,s:dayScore().e,clue:G.clue,xp:P.xp,v:G.res[2].v,rec:G.rec})")
    ok('laptop shows the day as finished', st['done'] and st['view'] == 'done' and st['rec'], str(st))
    ok('same score, clue kept, typed answer kept', st['s'] == phone['s'] and st['clue'] == 3 and st['v'] == 'Atlantis', str(st))
    ok('leagues not added twice', st['xp'] == phone['xp'], str(st))
    t = lp.evaluate("document.getElementById('app').innerText")
    ok('result screen on the laptop', 'of 5 right' in t, t[:200])
    lp.screenshot(path=f'{OUT}/devices_laptop.png')
    # reload on the laptop: still finished
    lp.reload(); lp.evaluate(MOCK); lp.wait_for_timeout(1500)
    ok('after reload: See result, not Set sail', lp.evaluate("allDone()&&(document.getElementById('sgo')||{}).textContent==='See result'"))
    # an entry from before this version (no clue or typed answers saved): the clue is worked out from the score
    lp.evaluate("const h=P.hist[dayNum()];delete h.c;delete h.v;ls.set(KP,P);ls.set(KD,null);load()")
    ok('older entry: clue worked out from the score', lp.evaluate("allDone()&&G.clue===3&&dayScore().e===P.hist[dayNum()].s"))
    ok('no page errors', not e1 and not e2, str(e1 + e2))
    b.close()
print('FAILS', fails)
