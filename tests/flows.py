import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import *
from mui import page,GAME,STU
from playwright.sync_api import sync_playwright
R=[]
def ok(name,cond,info=''):
    R.append((name,bool(cond),info));print(('PASS ' if cond else 'FAIL ')+name+(' | '+str(info) if info else ''))
def answer(pg,v):
    pg.fill('#g',v);pg.evaluate("document.getElementById('f').requestSubmit()");pg.wait_for_timeout(350)
def nxt(pg):
    pg.evaluate("document.getElementById('nx').click()");pg.wait_for_timeout(300)
with sync_playwright() as p:
    b,pg,errs=page(p,390,844,GAME)
    pg.evaluate("document.getElementById('sgo').click()");pg.wait_for_timeout(900);pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.classList.remove('on'))")
    qs=pg.evaluate("G.qs.map(q=>q.ans)")
    # Q1 with clue, right
    pg.evaluate("document.getElementById('clb').click()");pg.wait_for_timeout(200)
    ok('clue box shows',pg.evaluate("!!document.querySelector('.q-card .clue,.q-card .clb2,.q-card [class*=clue]')"))
    ok('header shows half worth',pg.evaluate("document.querySelector('.qtop').innerText").lower().find('5 leagues')>=0,pg.evaluate("document.querySelector('.qtop').innerText"))
    answer(pg,qs[0]);ok('Q1 right reveal',pg.evaluate("document.querySelector('.res.ok')!==null"))
    nxt(pg)
    # Q2: near spelling -> did you mean
    a2=qs[1];typo=a2[:-1]+('x' if a2[-1]!='x' else 'y') if len(a2)>=6 else a2+'x'
    answer(pg,typo);dym=pg.evaluate("!!document.querySelector('.dym')");res=pg.evaluate("!!document.querySelector('.res')")
    ok('Q2 typo -> did-you-mean or accepted',dym or res,typo)
    if dym: pg.evaluate("document.getElementById('dyY').click()");pg.wait_for_timeout(300)
    # reload mid-game
    pg.reload();pg.wait_for_timeout(1500)
    st=pg.evaluate("({idx:G.idx,clue:G.clue,done:G.res.map(r=>r.done)})")
    ok('reload keeps progress and clue',st['idx']>=1 and st['clue']==0,st)
    pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.classList.remove('on'));const s=document.getElementById('splash');if(s)s.remove();goToday()");pg.wait_for_timeout(400)
    if pg.evaluate("!!document.getElementById('nx')"):nxt(pg)
    # Q3: give up -> keep trying restores text
    pg.fill('#g','abc');pg.evaluate("document.getElementById('gup').click()");pg.wait_for_timeout(200)
    ok('give up panel',pg.evaluate("!!document.querySelector('.gupp')"))
    pg.evaluate("document.getElementById('gno').click()");pg.wait_for_timeout(200)
    ok('keep trying restores text',pg.evaluate("document.getElementById('g').value")=='abc')
    pg.evaluate("document.getElementById('gup').click()");pg.wait_for_timeout(150);pg.evaluate("document.getElementById('gyes').click()");pg.wait_for_timeout(300)
    ok('gave up reveal neutral',pg.evaluate("!!document.querySelector('.res.pass')") and 'Here' in pg.evaluate("document.querySelector('.res .rhd').innerText"))
    ok('no flag icon anywhere',pg.evaluate("!document.body.innerHTML.includes('🏳')"))
    # review Q1 via strip, then back
    pg.evaluate("document.querySelector('.rs-stop[data-k=\"0\"]').click()");pg.wait_for_timeout(250)
    ok('review shows Q1',pg.evaluate("document.querySelector('.qtop').textContent").find('review')>=0 and pg.evaluate("G.look")==0)
    pg.evaluate("document.getElementById('nx').click()");pg.wait_for_timeout(250)
    # report from question
    ok('no report link on a right or given-up answer',pg.evaluate("!document.getElementById('rpq')"))
    pg.evaluate("openReport({q:G.qs[0],i:0,v:'x'})");pg.wait_for_timeout(250)
    ok('report sheet opens',pg.evaluate("document.getElementById('mRep')?document.getElementById('mRep').classList.contains('on'):!!document.querySelector('.modal.on #repBody')"))
    pg.keyboard.press('Escape');pg.wait_for_timeout(200)
    ok('Esc closes report',pg.evaluate("!document.querySelector('.modal.on')"))
    if pg.evaluate("!!document.getElementById('nx')"):nxt(pg)
    # finish: back to current, then Q4 wrong, Q5 right
    for _ in range(20):
        if pg.evaluate("view")!='play' or pg.evaluate("G.idx")>=5 and not pg.evaluate("!!document.getElementById('nx')"):break
        if pg.evaluate("!!document.getElementById('nx')"):nxt(pg);continue
        if pg.evaluate("!!document.querySelector('.dym')"):pg.evaluate("document.getElementById('dyN').click()");pg.wait_for_timeout(250);continue
        i=pg.evaluate("G.idx")
        answer(pg,qs[4] if i==4 else 'zzzz qqqq')
    pg.wait_for_timeout(800)
    txt=pg.evaluate("document.getElementById('app').innerText")
    ok('result shows of 100',' of 100 leagues' in txt,txt[:160].replace('\n',' | '))
    ok('ship line present',pg.evaluate("!!document.getElementById('shipln')"))
    sh=pg.evaluate("shareText()");ok('share has no x/5 and has /100','/100 leagues' in sh and '/5' not in sh.split('\n')[0],sh.replace('\n',' / '))
    # answers sheet report
    pg.evaluate("openAnswers()");pg.wait_for_timeout(200);pg.evaluate("document.querySelector('#ansBody [data-rq]').click()");pg.wait_for_timeout(250)
    ok('report from answers sheet',pg.evaluate("!!document.querySelector('.modal.on #repBody')"))
    pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.classList.remove('on'))")
    # deck
    nd=pg.evaluate("deck().length");ok('missed questions in deck',nd>=2,nd)
    pg.evaluate("openDeck()");pg.wait_for_timeout(250);ok('deck opens',pg.evaluate("document.getElementById('deckBody').innerText.length>20"))
    pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.classList.remove('on'))")
    # menu rows
    for a in ['home','help','prof','deck','fb']:
        pg.evaluate("openMenu()");pg.wait_for_timeout(150)
        try:
            pg.evaluate(f"document.querySelector('#menuBody [data-a=\"{a}\"]').click()");pg.wait_for_timeout(250);ok('menu '+a,True)
        except Exception as e: ok('menu '+a,False,str(e)[:100])
        pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.classList.remove('on'));const s=document.getElementById('splash');if(s)s.remove()")
    # reload on finished day
    pg.reload();pg.wait_for_timeout(1500);pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.classList.remove('on'));const s=document.getElementById('splash');if(s)s.remove();goToday()");pg.wait_for_timeout(500)
    ok('finished day reloads to result',pg.evaluate("view")=='done')
    ok('no double count on reload',pg.evaluate("P.played")==1,pg.evaluate("P.played"))
    print('ERRS',errs);b.close()
    # streak across days + threshold crossing + legacy save, in Studio with day offsets
    b,pg,errs=page(p,390,844,STU)
    pg.evaluate("localStorage.setItem('meridian.v9.p',JSON.stringify({xp:240,played:3,streak:2,last:5,best:2,right:9,asked:15,hist:{3:{o:'ooomm',n:150},4:{o:'oomm',n:90},5:{o:'ooooo',n:290}}}));localStorage.setItem('meridian.v17.daily',JSON.stringify({day:6,res:[{done:true,o:'ok',v:'Kiwi',x:15},{done:false},{done:false},{done:false},{done:false}]}))")
    pg.reload();pg.wait_for_timeout(1500)
    pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.classList.remove('on'));const s=document.getElementById('splash');if(s)s.remove()")
    pg.evaluate("stJump(6);modal('#mStudio',false)")
    st=pg.evaluate("({fresh:G.res.every(r=>!r.done),q0:G.qs[0].ans})");ok('legacy Dec 21 save starts the new set',st['fresh'] and st['q0']=='Thames',st)
    pg.evaluate("G.res=G.qs.map((q,i)=>({done:true,o:'ok',v:''}));G.idx=5;G.rec=false;G.sum=null;finish();view='done';render()");pg.wait_for_timeout(600)
    pr=pg.evaluate("({xp:P.xp,streak:P.streak,up:G.sum.after>G.sum.before})");ok('perfect day: +100, streak 3, new ship',pr['xp']==340 and pr['streak']==3 and pr['up'],pr)
    t=pg.evaluate("document.getElementById('app').innerText");ok('banner merged',('New ship: Skiff · Perfect day' in t and t.count('100 of 100')==1),t[:300].replace('\n',' | '))
    pg.evaluate("openProfile()");pg.wait_for_timeout(200);ok('profile average from old+new days',pg.evaluate("document.getElementById('profBody').innerText").find('/100')>=0)
    pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.classList.remove('on'))")
    pg.evaluate("stJump(8);modal('#mStudio',false)")
    pg.evaluate("G.res=G.qs.map((q,i)=>({done:true,o:i<2?'ok':'miss',v:''}));G.idx=5;G.rec=false;G.sum=null;finish()")
    ok('skipped a day: streak resets to 1',pg.evaluate("P.streak")==1,pg.evaluate("P.streak"))
    print('ERRS',errs);b.close()
    # storage that throws
    b,pg,errs=page(p,390,844,GAME)
    pg.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new Error('blocked')}})")
    pg.reload();pg.wait_for_timeout(1500)
    pg.evaluate("document.getElementById('sgo').click()");pg.wait_for_timeout(900)
    ok('works with storage blocked',pg.evaluate("!!document.getElementById('g')||!!document.querySelector('.modal.on')"),errs[:3])
    b.close()
print('FAILS',[r for r in R if not r[1]])
