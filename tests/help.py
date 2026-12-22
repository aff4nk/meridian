import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import *
from mui import page,GAME as URL
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b,pg,errs=page(p,390,844,URL)
    def go():
        pg.evaluate("document.getElementById('sgo').click()");pg.wait_for_timeout(900)
        return pg.evaluate("document.getElementById('mHelp').classList.contains('on')")
    print('first visit:',go())
    pg.evaluate("document.querySelectorAll('.modal').forEach(m=>m.classList.remove('on'))")
    pg.reload();pg.wait_for_timeout(1500);print('second visit:',go())
    pg.evaluate("localStorage.removeItem('meridian.v9.seen');const p=JSON.parse(localStorage.getItem('meridian.v9.p')||'{}');p.played=3;localStorage.setItem('meridian.v9.p',JSON.stringify(p))")
    pg.reload();pg.wait_for_timeout(1500);print('returning player without flag:',go())
    print(errs);b.close()
