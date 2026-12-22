import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import *
from mui import page,STU
from playwright.sync_api import sync_playwright
JS=r"""async (N)=>{const bad=[],chk=(t,where)=>{const m=t.match(/undefined|NaN|\bnull\b|\[object|\$\{|Infinity/);if(m)bad.push(where+': '+m[0]+' … '+t.slice(Math.max(0,t.indexOf(m[0])-60),t.indexOf(m[0])+40).replace(/\s+/g,' '))};
 const snapP=localStorage.getItem(KP),snapD=localStorage.getItem(KD);
 for(let d=0;d<N;d++){try{stJump(d);modal('#mStudio',false);
  // title
  try{showTitle();chk(document.getElementById('splash')?document.getElementById('splash').innerText:'','title d'+d);const s=document.getElementById('splash');if(s)s.remove()}catch(e){bad.push('title d'+d+' ERR '+e.message)}
  // each question card
  for(let i=0;i<5;i++){G.idx=i;G.look=null;view='play';render();chk(document.getElementById('app').innerText,'q d'+d+' i'+i);chk(document.getElementById('legs').innerText,'legs d'+d)}
  // each ending
  for(const n of [0,1,2,3,4,5]){G.res=G.qs.map((q,i)=>({done:true,o:i<n?'ok':(i===4?'pass':'miss'),v:i<n?'':'zz'}));G.idx=5;G.rec=false;G.sum=null;finish();view='done';render();
   chk(document.getElementById('app').innerText,'end d'+d+' n'+n);chk(shareText(),'share d'+d+' n'+n);const E=endInfo();if(!E.place||!E.head)bad.push('end d'+d+' n'+n+' empty place');
   try{openAnswers();chk(document.getElementById('ansBody').innerText,'ans d'+d+' n'+n);modal('#mAns',false)}catch(e){bad.push('ans d'+d+' ERR '+e.message)}
   try{openLog();chk(document.getElementById('logBody').innerText,'log d'+d+' n'+n);modal('#mLog',false)}catch(e){bad.push('log d'+d+' ERR '+e.message)}
   localStorage.setItem(KP,snapP||'{}');P=Object.assign({xp:0,played:0},JSON.parse(snapP||'{}'));P.tips=Object.assign({},P.tips||{})}
 }catch(e){bad.push('day '+d+' ERR '+e.message+' '+(e.stack||'').split('\n')[1])}}
 try{openProfile();chk(document.getElementById('profBody').innerText,'profile');modal('#mProf',false)}catch(e){bad.push('profile ERR '+e.message)}
 try{openMenu();chk(document.getElementById('menuBody').innerText,'menu')}catch(e){bad.push('menu ERR '+e.message)}
 return bad}"""
with sync_playwright() as p:
    b,pg,errs=page(p,390,844,STU)
    pg.evaluate("document.getElementById('sgo').click()");pg.wait_for_timeout(800);pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.classList.remove('on'))")
    bad=pg.evaluate(JS,int(sys.argv[1]) if len(sys.argv)>1 else 90)
    pg.wait_for_timeout(1500)
    print('BAD',len(bad));[print(' ',x) for x in bad[:60]]
    print('ERRS',len(errs));[print(' ',x) for x in errs[:30]]
    b.close()
