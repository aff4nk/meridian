"""Real-life situations that broke things before: a tab left open past midnight, two tabs, a shared device,
   travelling across time zones, the boards limit.   python3 tests/scenarios.py"""
import sys, os, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import OUT, launch
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'boards.py')).read().split('\nfails = []')[0])   # HOST, MOCK, route
from playwright.sync_api import sync_playwright
fails = []
def ok(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name, '' if cond else extra)
    if not cond: fails.append(name)
TZ = 'America/Chicago'
def at(h, m, day=23):   # Dec <day> 2026, Chicago time
    return datetime.datetime(2026, 12, day, h, m, tzinfo=datetime.timezone(datetime.timedelta(hours=-6)))
FINISH = "G.res=G.qs.map((q,i)=>({done:true,o:i==2?'miss':'ok',v:q.ans}));G.idx=5;G.rec=false;G.sum=null;finish();view='done';render();layout()"
with sync_playwright() as p:
    b = launch(p)
    def ctx(t, **kw):
        c = b.new_context(viewport={'width': 390, 'height': 844}, timezone_id=TZ, service_workers='block', **kw); c.route(HOST + '/**', route)
        g = c.new_page(); g.clock.install(time=t); e = []; g.on('pageerror', lambda x: e.append(str(x))); return c, g, e
    def boot(g, hash=''):
        g.goto(HOST + '/' + hash); g.clock.run_for(4000); g.evaluate("ls.set(KS,1)")
    def wake(g):   # the phone brings the tab back
        g.evaluate("document.dispatchEvent(new Event('visibilitychange'));window.dispatchEvent(new Event('focus'));window.dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}))"); g.clock.run_for(2000)

    # A. title screen left open overnight
    c, g, e = ctx(at(23, 58))
    boot(g); d0 = g.evaluate("G.day")
    g.clock.fast_forward(5 * 60 * 1000); wake(g)
    ok('A: title screen left open past midnight moves to the new day', g.evaluate("G.day===dayNum()") and g.evaluate("G.day") == d0 + 1, str(g.evaluate("[G.day,dayNum()]")))
    ok('A: the title shows the new route', g.evaluate("(document.getElementById('sbr')||{textContent:''}).textContent.includes(G.dest)||!document.getElementById('splash')"))
    c.close()
    # B. result screen left open overnight, then the phone wakes in the morning
    c, g, e = ctx(at(23, 40))
    boot(g); g.click('#sgo'); g.clock.run_for(800); g.evaluate(FINISH); g.clock.run_for(1500)
    d0 = g.evaluate("G.day"); x0 = g.evaluate("P.xp")
    g.clock.fast_forward(9 * 3600 * 1000); wake(g)
    st = g.evaluate("({day:G.day,now:dayNum(),done:allDone(),view,dest:G.dest,scene:(document.querySelector('#scene')||{}).dataset?document.querySelector('#scene').dataset.route||'':''})")
    ok('B: next morning shows the new day, not yesterday\'s result', st['day'] == d0 + 1 and st['now'] == d0 + 1 and not st['done'], str(st))
    ok('B: no page errors', not e, str(e))
    c.close()
    # C. answering across midnight: yesterday's puzzle is finished and counted as yesterday's
    c, g, e = ctx(at(23, 59))
    boot(g); g.click('#sgo'); g.clock.run_for(500); d0 = g.evaluate("G.day")
    g.evaluate("G.res[0]={done:true,o:'ok',v:G.qs[0].ans};G.res[1]={done:true,o:'ok',v:G.qs[1].ans};G.idx=2;save()")
    g.clock.fast_forward(3 * 60 * 1000); wake(g)
    ok('C: half-played day is not thrown away at midnight', g.evaluate("G.day") == d0, str(g.evaluate("[G.day,dayNum()]")))
    g.evaluate(FINISH); g.clock.run_for(2500)
    ok('C: finished late, saved as that day', g.evaluate(f"P.last==={d0}&&!!P.hist[{d0}]"))
    ok('C: the late result stays on screen for a bit', g.evaluate("allDone()&&view==='done'"))
    g.clock.fast_forward(11 * 60 * 1000); wake(g)
    ok('C: then moves on to today\'s puzzle', g.evaluate("G.day===dayNum()&&!allDone()"), str(g.evaluate("[G.day,dayNum(),allDone()]")))
    c.close()
    # D. two tabs: finishing in one can't be played again in the other
    c, g, e = ctx(at(12, 0))
    boot(g); g.click('#sgo'); g.clock.run_for(500)
    g2 = c.new_page(); g2.clock.install(time=at(12, 0)); g2.goto(HOST + '/'); g2.clock.run_for(4000); g2.click('#sgo'); g2.clock.run_for(500)
    g.evaluate(FINISH); g.clock.run_for(1500); x1 = g.evaluate("P.xp")
    g2.clock.run_for(1500); wake(g2)
    st = g2.evaluate("({done:allDone(),xp:P.xp,view})")
    ok('D: the other tab shows the finished day', st['done'] and st['xp'] == x1, str(st))
    g2.evaluate("if(!allDone()){" + FINISH + "}"); g2.clock.run_for(1500)
    ok('D: leagues counted once across tabs', g2.evaluate("P.xp") == x1 and g.evaluate("JSON.parse(localStorage.getItem('meridian.v9.p')||localStorage.getItem(KP)||'{}').xp||P.xp") == x1, str([g2.evaluate("P.xp"), x1]))
    c.close()
    # E. a shared device: someone else signs in after you signed out
    c, g, e = ctx(at(12, 0))
    boot(g); g.evaluate(MOCK)
    g.evaluate("FB.U.signInWithPopup=async()=>{FB.user={uid:'alice',displayName:'Alice A',email:'a@x'};acctUI();fbPull()};FB.U.signInWithPopup()"); g.clock.run_for(1500)
    g.evaluate("P.xp=500;P.played=5;ls.set(KP,P);fbPush()"); g.clock.run_for(1500)
    g.evaluate("FB.user=null;acctUI()"); g.clock.run_for(300)
    g.evaluate("window.__db['users/bob']={p:{xp:40,played:1,last:dayNum()-3,streak:1,hist:{}},deck:[]};FB.U.signInWithPopup=async()=>{FB.user={uid:'bob',displayName:'Bob B',email:'b@x'};acctUI();fbPull()};FB.U.signInWithPopup()"); g.clock.run_for(2500)
    ok('E: a second account on the device does not get the first person\'s leagues', g.evaluate("P.xp") == 40 and (window_bob := g.evaluate("(window.__db['users/bob'].p||{}).xp")) == 40, str([g.evaluate("P.xp"), g.evaluate("(window.__db['users/bob'].p||{}).xp")]))
    g.evaluate("FB.user=null;acctUI();FB.U.signInWithPopup=async()=>{FB.user={uid:'alice',displayName:'Alice A',email:'a@x'};acctUI();fbPull()};FB.U.signInWithPopup()"); g.clock.run_for(2500)
    ok('E: the first person gets theirs back on signing in again', g.evaluate("P.xp") == 500, str(g.evaluate("P.xp")))
    c.close()
    # F. travelling west across midnight: yesterday again for a few hours
    c, g, e = ctx(at(12, 0))
    boot(g); d = g.evaluate("dayNum()")
    g.evaluate(f"P.last={d+1};P.streak=4;P.hist={{}};P.hist[{d+1}]={{s:80,o:'ooomo'}};P.hist[{d}]={{s:60,o:'oomoo'}};ls.set(KP,P);ls.set(KD,null);load();render()")
    ok('F: the day already played shows as done', g.evaluate("allDone()"))
    g.evaluate(f"delete P.hist[{d}];ls.set(KP,P);ls.set(KD,null);load();view='play';render()"); g.evaluate(FINISH)
    ok('F: playing an earlier day late keeps the streak and latest day', g.evaluate(f"P.last==={d+1}&&P.streak===4"), str(g.evaluate("[P.last,P.streak]")))
    c.close()
    # G. the boards limit
    c, g, e = ctx(at(12, 0))
    boot(g); g.evaluate(MOCK); g.evaluate("FB.U.signInWithPopup()"); g.clock.run_for(500)
    g.evaluate("P.crews=[...Array(8)].map((_,i)=>({id:'board0000000'+i,name:'B'+i,me:'A',mt:1}));ls.set(KP,P);window.__db['crews/newboard12345']={name:'Ninth',owner:'x'};ls.set(KINV,'newboard12345');openCrews()"); g.clock.run_for(800)
    t = g.evaluate("document.getElementById('crewBody').innerText")
    ok('G: a ninth board explains the limit instead of quietly dropping one', '8' in t and 'leave' in t.lower(), t[:200])
    c.close()
    # H. an open tab updates itself to a newer version when it comes back (not mid-puzzle, once per version)
    c, g, e = ctx(at(12, 0))
    boot(g)
    g.evaluate("window.__rl=0;window.__fv='v999';window.fetch=async u=>({json:async()=>({v:window.__fv})});VCT=0")
    g.evaluate("G.res[0]={done:true,o:'ok',v:'x'};view='play';verCheck()"); g.clock.run_for(300)
    ok('H: no update in the middle of a puzzle', g.evaluate("ls.get('meridian.updatedTo')") is None)
    g.evaluate("G.res[0]={done:false};view='play';VCT=0;verCheck()"); g.wait_for_load_state(); g.clock.run_for(1500)
    ok('H: updates when idle, once per version', g.evaluate("JSON.parse(localStorage.getItem('meridian.updatedTo'))") == 'v999')
    c.close()
    # I. invite page: people go into the game; preview fetchers (iMessage uses this user agent) stay and read the invite picture
    c = b.new_context(user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_11_1) AppleWebKit/601.2.4 (KHTML, like Gecko) Version/9.0.1 Safari/601.2.4 facebookexternalhit/1.1 Facebot Twitterbot/1.0'); c.route(HOST + '/**', route)
    g = c.new_page(); g.goto(HOST + '/join/?crew=abcdefghjk23'); g.wait_for_timeout(800)
    ok('I: preview fetcher stays on the invite page', '/join/' in g.url and 'invite.png' in g.evaluate("document.querySelector('meta[property=\"og:image\"]').content"), g.url)
    c.close()
    b.close()
print('FAILS', fails)
