"""Friends boards, end to end, with an in-memory stand-in for Firebase (the real one needs the network).
   python3 tests/boards.py [WxH]   screenshots go to tests/out/board_*.png"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import SITE, OUT, FONTS, launch
from playwright.sync_api import sync_playwright

HOST = 'https://playmeridian.test'
W, H = map(int, (sys.argv[1] if len(sys.argv) > 1 else '402x874').split('x'))
CREW = 'hunties2k8m9q'
MOCK = """(()=>{const store=window.__db={};
const F={doc:(db,...s)=>({path:s.join('/'),id:s[s.length-1]}),collection:(db,...s)=>({cpath:s.join('/')}),
 serverTimestamp:()=>({ts:Date.now()}),increment:n=>({inc:n}),
 setDoc:async(r,d,o)=>{const cur=store[r.path]||{},out=o&&o.merge?Object.assign({},cur):{};for(const[k,v]of Object.entries(d))out[k]=v&&v.inc!=null?((cur[k]||0)+v.inc):v;store[r.path]=out},
 getDoc:async r=>({exists:()=>!!store[r.path],data:()=>store[r.path]}),
 getDocs:async c=>({docs:Object.keys(store).filter(p=>p.startsWith(c.cpath+'/')&&p.split('/').length===c.cpath.split('/').length+1).map(p=>({id:p.split('/').pop(),data:()=>store[p]}))}),
 deleteDoc:async r=>{delete store[r.path]},addDoc:async(c,d)=>{store[c.cpath+'/r'+Math.random()]=d}};
const U={GoogleAuthProvider:function(){},signInWithPopup:async()=>{FB.user={uid:'me',displayName:'Affan Khan',email:'a@example.com'};acctUI()},signOut:async()=>{FB.user=null;acctUI()}};
FB={auth:{},db:{},U,F,user:null};
const d=dayNum();store['crews/%s']={name:'hunties',owner:'u2'};
store['crews/%s/members/u2']={name:'Annie',day:d,today:85,streak:4,xp:330,o:'ooomo'};
store['crews/%s/members/u3']={name:'Preeti',day:d,today:55,streak:2,xp:190,o:'oomom'};
store['crews/%s/members/u4']={name:'Alap',day:d-1,today:70,streak:6,xp:600,o:'ooooo'};
store['crews/%s/members/u5']={name:'Kiran',day:d+1,today:40,streak:3,xp:100,o:'oommm',pday:d,ptoday:70,po:'ooomm'};
store['crews/%s/members/u6']={name:'Zed',day:d,today:0,streak:1,xp:20,o:''};
store['crews/%s/answers/u2_'+d]={uid:'u2',day:d,a:['Paris','Nile','Andes','Atlantis','Lima'],o:'ooomo',c:-1};
const set0=F.setDoc;F.setDoc=async(r,d,o)=>{if(window.__oldRules&&d&&'pday' in d){const e=new Error('denied');e.code='permission-denied';throw e}return set0(r,d,o)};})()""".replace('%s', CREW)

def route(rt):
    u = rt.request.url.replace(HOST, '').split('#')[0].split('?')[0] or '/'
    f = SITE + (u + 'index.html' if u.endswith('/') else u)
    if os.path.isfile(f):
        ct = {'html': 'text/html', 'js': 'text/javascript', 'png': 'image/png', 'webmanifest': 'application/manifest+json'}.get(f.rsplit('.', 1)[-1], 'application/octet-stream')
        rt.fulfill(status=200, body=open(f, 'rb').read(), headers={'content-type': ct})
    else:
        rt.fulfill(status=404, body='')

fails = []
def ok(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name, extra if not cond else '')
    if not cond: fails.append(name)

with sync_playwright() as p:
    b = launch(p); ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=2, service_workers='block')
    ctx.route(HOST + '/**', route)
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(HOST + '/join/?crew=' + CREW); pg.wait_for_url(HOST + '/**'); pg.wait_for_timeout(300); pg.evaluate(MOCK)
    ok('invite remembered, link cleared', pg.evaluate(f"ls.get(KINV)==='{CREW}'&&!location.hash"))
    pg.evaluate("ls.set(KS,1)"); pg.wait_for_timeout(3200)
    pg.evaluate("document.getElementById('sgo').click()"); pg.wait_for_timeout(1800)
    ok('board opens after Set sail', pg.evaluate("document.getElementById('mCrew').classList.contains('on')"))
    ok('signed out: invited + sign-in button', 'invited' in pg.evaluate("document.getElementById('crewBody').innerText").lower())
    pg.screenshot(path=f'{OUT}/board_1_invite.png')
    pg.evaluate("document.querySelector('#crewBody [data-c=signin]').click()"); pg.wait_for_timeout(700)
    t = pg.evaluate("document.getElementById('crewBody').innerText")
    ok('after sign-in: join hunties with my name', 'Join hunties' in t and pg.evaluate("document.getElementById('crN').value") == 'Affan', t[:120])
    pg.screenshot(path=f'{OUT}/board_2_join.png')
    pg.evaluate("document.querySelector('#crewBody [data-c=join]').click()"); pg.wait_for_timeout(900)
    t = pg.evaluate("document.getElementById('crList').innerText")
    ok('board lists everyone, ranked', t.find('Annie') < t.find('Preeti') and 'Alap' in t and 'not yet' in t, t[:200])
    rows = pg.evaluate("[...document.querySelectorAll('#crList .crr')].map(e=>e.querySelector('.crnm').childNodes[0].textContent.trim()+':'+((e.querySelector('.crs')||{}).textContent||'-'))")
    ok('a friend already on the next day still shows today\'s score', 'Kiran:70' in rows and rows.index('Kiran:70') == 1, str(rows))
    ok('an entry with no answers today is not yet', 'Zed:-' in rows, str(rows))
    ok('answers are locked until you finish today', pg.evaluate("document.querySelectorAll('#crList .crr.tap').length") == 0 and 'Finish today' in pg.evaluate("document.getElementById('crList').innerText"))
    ok('my entry is on the board', pg.evaluate("!!window.__db['crews/%s/members/me']" % CREW))
    pg.screenshot(path=f'{OUT}/board_3_board.png')
    # finish the day: 4 right
    pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.classList.remove('on'));MAPON=false;G.res=G.qs.map((q,i)=>({done:true,o:i==2?'miss':'ok',v:q.ans}));G.idx=5;G.rec=false;G.sum=null;finish();view='done';render();layout()")
    pg.wait_for_timeout(1200)
    me = pg.evaluate("window.__db['crews/%s/members/me']" % CREW)
    ok('my score posted on finishing', me and me['day'] == pg.evaluate("dayNum()") and me['today'] == pg.evaluate("dayScore().e") and me['o'] == 'oomoo', str(me))
    ok('day counted once', pg.evaluate("(window.__db['stats/'+dayNum()]||{}).n") == 1)
    line = pg.evaluate("(document.querySelector('#crln .sl1')||{}).innerText||''")
    ok('result line shows my place', 'hunties' in line and 'of 4 so far' in line, line)
    a = pg.evaluate("window.__db['crews/%s/answers/me_'+dayNum()]" % CREW)
    ok('my typed answers are shared with the board', a and a['o'] == 'oomoo' and a['a'][2] == pg.evaluate('G.qs[2].ans') and len(a['a']) == 5, str(a))
    pg.evaluate("openCrews()"); pg.wait_for_timeout(900)
    ok('after finishing, friends who sailed can be tapped', pg.evaluate("document.querySelectorAll('#crList .crr.tap').length") >= 2 and 'Tap a name' in pg.evaluate("document.getElementById('crList').innerText"))
    pg.evaluate("[...document.querySelectorAll('#crList .crr.tap')].find(e=>e.innerText.includes('Annie')).click()"); pg.wait_for_timeout(600)
    t = pg.evaluate("(document.querySelector('#crList .crr.open .cra')||{}).innerText||''")
    ok('tapping Annie shows what she typed, with the answer beside her miss', 'Paris' in t and 'Atlantis' in t and pg.evaluate("G.qs[3].ans") in t, t)
    pg.screenshot(path=f'{OUT}/board_answers.png')
    pg.evaluate("[...document.querySelectorAll('#crList .crr.tap')].find(e=>e.innerText.includes('Annie')).click()"); pg.wait_for_timeout(300)
    ok('tapping again closes it', not pg.evaluate("!!document.querySelector('#crList .crr.open')"))
    pg.evaluate("[...document.querySelectorAll('#crList .crr.tap')].find(e=>e.innerText.includes('Kiran')).click()"); pg.wait_for_timeout(600)
    ok('a friend whose answers aren\'t saved yet gets a note', 'next open' in pg.evaluate("(document.querySelector('#crList .crr.open .cra')||{}).innerText||''"))
    pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.classList.remove('on'))")
    # the next morning in my time zone: my entry keeps yesterday's result for friends still on yesterday
    pg.evaluate("DOFF+=1;crewPostAll()"); pg.wait_for_timeout(500)
    me2 = pg.evaluate("window.__db['crews/%s/members/me']" % CREW)
    ok('after my midnight: yesterday kept for friends behind me', me2['day'] == me['day'] and me2['today'] == me['today'] and me2['o'] == me['o'], str(me2))
    pg.evaluate("P.hist[dayNum()]={s:30,o:'ommmm'};P.last=dayNum();crewPostAll()"); pg.wait_for_timeout(500)
    me3 = pg.evaluate("window.__db['crews/%s/members/me']" % CREW)
    ok('after playing the next day: the day before rides along', me3['day'] == me['day'] + 1 and me3.get('pday') == me['day'] and me3.get('ptoday') == me['today'], str(me3))
    pg.evaluate("window.__oldRules=true;crewPostAll()"); pg.wait_for_timeout(500)
    me4 = pg.evaluate("window.__db['crews/%s/members/me']" % CREW)
    ok('older rules: still saves, without the day before', me4['day'] == me['day'] + 1 and 'pday' not in me4, str(me4))
    pg.evaluate("window.__oldRules=false;delete P.hist[dayNum()];P.last=dayNum()-1;DOFF-=1;crewPostAll()"); pg.wait_for_timeout(500)
    pg.screenshot(path=f'{OUT}/board_4_result.png', full_page=True)
    pg.evaluate("document.getElementById('crln').click()"); pg.wait_for_timeout(900)
    pg.screenshot(path=f'{OUT}/board_5_after.png')
    lv = pg.evaluate("[...document.querySelectorAll('#crList .crlv')].map(e=>e.textContent).join(' | ')")
    ok('every row shows the ship level and total', 'Raft · 190 leagues' in lv and 'Skiff · 330 leagues' in lv and 'Cutter · 600 leagues' not in lv, lv)
    pg.evaluate("document.querySelector('#crList [data-v=all]').click()"); pg.wait_for_timeout(700)
    names = pg.evaluate("[...document.querySelectorAll('#crList .crnm')].map(e=>e.childNodes[0].textContent.trim())")
    ok('All time ranks by total leagues', names[:2] == ['Alap', 'Annie'], str(names))
    pg.screenshot(path=f'{OUT}/board_5b_alltime.png')
    pg.evaluate("document.querySelector('#crList [data-v=today]').click()"); pg.wait_for_timeout(500)
    # a different name on this board only
    pg.evaluate("document.querySelector('#crewBody [data-c=rename]').click()"); pg.wait_for_timeout(200)
    pg.fill('#crN', 'Captain Affan'); pg.evaluate("document.querySelector('#crewBody [data-c=savename]').click()"); pg.wait_for_timeout(800)
    ok('renamed on hunties', pg.evaluate("window.__db['crews/%s/members/me'].name" % CREW) == 'Captain Affan')
    # a second board, then switch, then leave
    pg.evaluate("document.querySelector('#crewBody [data-c=new]').click()"); pg.wait_for_timeout(300)
    ok('new board starts from your Google name, not the other board\'s', pg.evaluate("document.getElementById('crN').value") == 'Affan')
    pg.fill('#crB', 'Family'); pg.fill('#crN', 'Bhai'); pg.evaluate("document.querySelector('#crewBody [data-c=create]').click()"); pg.wait_for_timeout(1000)
    fam = pg.evaluate("myCrews().find(c=>c.name==='Family').id")
    ok('each board keeps its own name', pg.evaluate("window.__db['crews/'+%r+'/members/me'].name" % fam) == 'Bhai' and pg.evaluate("window.__db['crews/%s/members/me'].name" % CREW) == 'Captain Affan')
    pg.evaluate("crewPostAll()"); pg.wait_for_timeout(500)
    ok('reposting keeps both names', pg.evaluate("window.__db['crews/'+%r+'/members/me'].name" % fam) == 'Bhai' and pg.evaluate("window.__db['crews/%s/members/me'].name" % CREW) == 'Captain Affan')
    ok('new board created and joined', pg.evaluate("myCrews().length") == 2 and 'Family' in pg.evaluate("document.getElementById('crewBody').innerText"))
    ok('invite link copied or shown', 'crew=' in pg.evaluate("document.getElementById('crInv').innerText") or 'copied' in pg.evaluate("document.getElementById('crInv').innerText"))
    ok('invite links use the invite page', pg.evaluate("crewLink('abc')").endswith('/join/?crew=abc'))
    pg.screenshot(path=f'{OUT}/board_6_two.png')
    pg.evaluate("[...document.querySelectorAll('#crewBody .crtab')].find(e=>e.textContent==='hunties').click()"); pg.wait_for_timeout(700)
    ok('tabs switch boards', 'Annie' in pg.evaluate("document.getElementById('crList').innerText"))
    lv = "document.querySelector('#crewBody [data-c=leave]').click()"
    pg.evaluate(lv); pg.evaluate(lv); pg.wait_for_timeout(700)
    ok('left hunties', pg.evaluate("myCrews().map(c=>c.name).join()") == 'Family' and not pg.evaluate("!!window.__db['crews/%s/members/me']" % CREW))
    ok('left stays left when another device still lists it', pg.evaluate("mergeP(P,Object.assign({},P,{crews:[{id:'%s',name:'hunties',me:'Affan',mt:1}].concat(P.crews)})).crews.map(c=>c.name).join()" % CREW) == 'Family')
    pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.classList.remove('on'));openMenu()"); pg.wait_for_timeout(300)
    ok('menu has Friends boards', 'Friends boards' in pg.evaluate("document.getElementById('menuBody').innerText"))
    pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.classList.remove('on'));openPrivacy()"); pg.wait_for_timeout(300)
    pt = pg.evaluate("document.getElementById('infoBody').innerText")
    ok('privacy describes boards and the count, not claude.ai', 'Friends boards' in pt and 'counter' in pt and 'claude.ai' not in pt)
    # boards show the last loaded copy at once, even while the network is slow
    ok('board cached after loading', pg.evaluate("!!ccGet(myCrews()[0].id)"))
    pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.classList.remove('on'));window.__g0=FB.F.getDocs;FB.F.getDocs=(...a)=>new Promise(r=>setTimeout(()=>r(window.__g0(...a)),4000));openCrews()"); pg.wait_for_timeout(250)
    ok('board appears instantly from the last load', pg.evaluate("document.querySelectorAll('#crList .crr').length") >= 1)
    pg.wait_for_timeout(4300); pg.evaluate("FB.F.getDocs=window.__g0;0")
    # practice deck: a removed card stays removed even when the cloud copy still has it, and the count updates
    a0, a1 = pg.evaluate("[QS[0].ans,QS[1].ans]")
    pg.evaluate("([a,b])=>{document.querySelectorAll('.modal').forEach(m=>m.classList.remove('on'));ls.set(KDK,[{a,day:1,seen:0},{a:b,day:1,seen:0}]);window.__db['users/me']={p:JSON.parse(JSON.stringify(P)),deck:[{a,day:1,seen:0},{a:b,day:1,seen:0}]};view='done';render()}", [a0, a1]); pg.wait_for_timeout(400)
    ok('result screen says 2 to retry', '2 questions to retry' in pg.evaluate("($('#pdln')||{}).textContent||''"))
    pg.evaluate("a=>deckRemove(a)", a0); pg.wait_for_timeout(200)
    ok('count updates after removing a card', '1 question to retry' in pg.evaluate("($('#pdln')||{}).textContent||''"))
    pg.evaluate("fbPull()"); pg.wait_for_timeout(1200)
    ok('removed card stays removed after syncing', pg.evaluate("deck().map(x=>x.a)") == [a1], str(pg.evaluate("deck().map(x=>x.a)")))
    pg.evaluate("a=>deckRemove(a)", a1); pg.wait_for_timeout(200)
    ok('last card removed: the practice line goes away', not pg.evaluate("!!$('#pdln')"))
    pg.evaluate("deckAdd(QS[0])")
    ok('missing it again later brings it back', pg.evaluate("deck().map(x=>x.a)") == [a0])
    ok('no page errors', not errs, str(errs))
    # an invite opened inside Messenger's built-in browser: Google refuses sign-in there, so we point to Safari
    MUA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/22B83 [FBAN/MessengerForiOS;FBAV/480.0.0.40.108;FBBV/1;FBDV/iPhone15,2;FBMD/iPhone;FBSN/iOS;FBSV/18.1;FBSS/3;FBCR/;FBID/phone;FBLC/en_US;FBOP/5]'
    c2 = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=2, service_workers='block', user_agent=MUA, has_touch=True, is_mobile=True)
    c2.route(HOST + '/**', route); q = c2.new_page(); e2 = []; q.on('pageerror', lambda e: e2.append(str(e)))
    q.goto(HOST + '/?crew=' + CREW); q.evaluate(MOCK)
    ok('?crew= link remembered and cleaned', q.evaluate(f"ls.get(KINV)==='{CREW}'&&!location.search"))
    q.evaluate("ls.set(KS,1)"); q.wait_for_timeout(3200); q.evaluate("document.getElementById('sgo').click()"); q.wait_for_timeout(1500)
    t = q.evaluate("document.getElementById('crewBody').innerText")
    href = q.evaluate("(document.querySelector('#crewBody a.btn')||{}).href||''")
    ok('Messenger: sends you to Safari', 'Messenger' in t and 'open in safari' in t.lower() and href.startswith('x-safari-https://playmeridian.test/?crew=' + CREW), t[:160] + ' | ' + href[:80])
    print('href', href[:90]); q.screenshot(path=f'{OUT}/board_7_inapp.png')
    q.evaluate("document.querySelector('#crewBody [data-c=copylink]').click()"); q.wait_for_timeout(400)
    ok('Messenger: copy link works', 'copied' in q.evaluate("document.getElementById('crInv').innerText").lower() or 'crew=' in q.evaluate("document.getElementById('crInv').innerText"))
    q.evaluate("document.querySelectorAll('.modal').forEach(m=>m.classList.remove('on'));fbSignIn()"); q.wait_for_timeout(500)
    ok('Messenger: sign-in from the menu shows the same help', 'Safari' in q.evaluate("document.getElementById('crewBody').innerText"))
    ok('Messenger: no page errors', not e2, str(e2))
    b.close()
print('FAILS', fails)
