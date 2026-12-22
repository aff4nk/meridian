import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import *
from mui import page,GAME
from playwright.sync_api import sync_playwright
W,H=map(int,sys.argv[1].split('x'));D=OUT+'/'+sys.argv[1]+'_'
with sync_playwright() as p:
    b,pg,errs=page(p,W,H,GAME)
    pg.wait_for_timeout(6500);pg.screenshot(path=D+'01_title.png')
    sp=pg.evaluate("[document.getElementById('splash').scrollHeight,innerHeight]")
    pg.evaluate("document.getElementById('sgo').click()");pg.wait_for_timeout(1000);pg.screenshot(path=D+'02_help.png')
    hp=pg.evaluate("(()=>{const c=document.querySelector('#mHelp .card');return [c.scrollHeight,c.clientHeight]})()")
    pg.click('#hMore');pg.wait_for_timeout(300);pg.screenshot(path=D+'02b_help2.png')
    hp2=pg.evaluate("(()=>{const c=document.querySelector('#mHelp .card');return [c.scrollHeight,c.clientHeight]})()")
    pg.keyboard.press('Escape');pg.wait_for_timeout(500)
    pg.screenshot(path=D+'03_question.png')
    pg.click('#clb');pg.wait_for_timeout(500);pg.screenshot(path=D+'04_clue.png')
    pg.fill('#g',pg.evaluate("G.qs[0].ans")+'s');pg.press('#g','Enter');pg.wait_for_timeout(1800);pg.screenshot(path=D+'05_right.png')
    pg.click('#nx');pg.wait_for_timeout(500);pg.screenshot(path=D+'06_q2.png')
    pg.fill('#g','abc');pg.click('#gup');pg.wait_for_timeout(400);pg.screenshot(path=D+'07_giveup_panel.png')
    pg.click('#gno');pg.wait_for_timeout(300);kept=pg.evaluate("document.getElementById('g').value")
    pg.click('#gup');pg.wait_for_timeout(300);pg.click('#gyes');pg.wait_for_timeout(1600);pg.screenshot(path=D+'08_gaveup.png')
    pg.click('#nx');pg.wait_for_timeout(450);pg.fill('#g','zzzz');pg.press('#g','Enter');pg.wait_for_timeout(1500);pg.screenshot(path=D+'09_wrong.png')
    pg.click('#mchip');pg.wait_for_timeout(600);pg.screenshot(path=D+'09b_mapchip.png');pg.click('#mchip');pg.wait_for_timeout(300)
    pg.click('#rpq');pg.wait_for_timeout(400);pg.screenshot(path=D+'10_report.png');pg.click('#rcopy');pg.wait_for_timeout(500);pg.screenshot(path=D+'10b_report_done.png')
    pg.keyboard.press('Escape');pg.wait_for_timeout(300)
    for i in (3,4):
        pg.click('#nx');pg.wait_for_timeout(450);pg.fill('#g',pg.evaluate(f"G.qs[{i}].ans"));pg.press('#g','Enter');pg.wait_for_timeout(1400)
    pg.click('#nx');pg.wait_for_timeout(4500);pg.screenshot(path=D+'11_result.png');pg.screenshot(path=D+'11b_result_full.png',full_page=True)
    rs=pg.evaluate("[document.documentElement.scrollHeight,innerHeight]")
    pg.click('#dRev');pg.wait_for_timeout(500);pg.screenshot(path=D+'12_answers.png');pg.keyboard.press('Escape');pg.wait_for_timeout(300)
    pg.click('#bMenu');pg.wait_for_timeout(500);pg.screenshot(path=D+'13_menu.png');pg.keyboard.press('Escape');pg.wait_for_timeout(300)
    pg.evaluate("openProfile()");pg.wait_for_timeout(400);pg.screenshot(path=D+'14_profile.png');pg.keyboard.press('Escape');pg.wait_for_timeout(300)
    st=pg.evaluate("shareText()")
    print(sys.argv[1],'splash',sp,'help',hp,hp2,'result',rs,'kept',repr(kept),'errs',errs);print(st);b.close()
