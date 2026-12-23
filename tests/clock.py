"""The question clock: starts when the question is on screen, keeps running if you leave or reload, and at zero
   what you've typed is your answer.   python3 tests/clock.py"""
import sys, os, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import OUT, launch
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'boards.py')).read().split('\nfails = []')[0])   # HOST, route
from playwright.sync_api import sync_playwright
fails = []
def ok(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name, '' if cond else extra)
    if not cond: fails.append(name)
T0 = datetime.datetime(2026, 12, 23, 12, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=-6)))
with sync_playwright() as p:
    b = launch(p)
    for W, H in [(390, 844), (1280, 800)]:
        c = b.new_context(viewport={'width': W, 'height': H}, timezone_id='America/Chicago', service_workers='block'); c.route(HOST + '/**', route)
        g = c.new_page(); g.clock.install(time=T0); e = []; g.on('pageerror', lambda x: e.append(str(x)))
        g.goto(HOST + '/'); g.clock.run_for(4000)
        g.click('#sgo'); g.clock.run_for(1500)
        help_open = g.evaluate("!!document.querySelector('.modal.on')")
        if help_open:
            ok(f'{W}: clock waits while How it works is open', g.evaluate("!(G.qt&&G.qt[0])"))
            g.evaluate("document.querySelectorAll('.modal.on').forEach(m=>m.classList.remove('on'))"); g.clock.run_for(600)
        ok(f'{W}: clock shows 0:30 on question 1', g.evaluate("($('#qclk')||{}).textContent") == '0:30', str(g.evaluate("($('#qclk')||{}).textContent")))
        g.clock.run_for(21000)
        st = g.evaluate("({t:$('#qclk').textContent,low:$('#qclk').classList.contains('low')})")
        ok(f'{W}: counts down, warns in the last 10 seconds', st['t'] in ('0:09', '0:08') and st['low'], str(st))
        g.screenshot(path=f'{OUT}/clock_{W}_low.png')
        # time runs out with the right answer typed: it counts
        g.fill('#g', g.evaluate("G.qs[0].ans")); g.clock.run_for(10000)
        r0 = g.evaluate("G.res[0]")
        ok(f'{W}: at zero, what you typed is your answer', r0['done'] and r0['o'] == 'ok' and r0.get('time'), str(r0))
        g.click('#nx'); g.clock.run_for(1500)
        ok(f'{W}: question 2 starts its own 30 seconds', g.evaluate("$('#qclk').textContent") in ('0:30', '0:29', '0:28'), str(g.evaluate("($('#qclk')||{}).textContent")))
        # leaving the app: the clock keeps going
        g.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});document.dispatchEvent(new Event('visibilitychange'))")
        g.clock.fast_forward(40000)
        g.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>false});document.dispatchEvent(new Event('visibilitychange'))"); g.clock.run_for(1000)
        r1 = g.evaluate("G.res[1]")
        ok(f'{W}: leaving the app doesn\'t stop the clock', r1['done'] and r1['o'] == 'miss' and r1.get('time'), str(r1))
        ok(f'{W}: says Time\'s up', 'Time’s up' in g.evaluate("$('#app').innerText"))
        g.screenshot(path=f'{OUT}/clock_{W}_up.png')
        g.click('#nx'); g.clock.run_for(1500)
        # reload mid-question: the time already used stays used
        g.clock.run_for(20000); g.reload(); g.clock.run_for(4000)
        if g.evaluate("!!document.getElementById('sgo')"): g.click('#sgo'); g.clock.run_for(1500)
        t = g.evaluate("($('#qclk')||{}).textContent")
        sec = int(t.split(':')[1]) if t and ':' in t else -1
        ok(f'{W}: reloading keeps the time already used', 0 < sec <= 25, str(t))
        # finish the rest by answering
        for k in range(2, 5):
            if g.evaluate(f"G.res[{k}].done"): continue
            g.fill('#g', g.evaluate(f"G.qs[{k}].ans")); g.evaluate("$('#f').requestSubmit()"); g.clock.run_for(1500); g.click('#nx'); g.clock.run_for(1500)
        txt = g.evaluate("$('#app').innerText")
        ok(f'{W}: result shows time on the clock', 'on the clock' in txt, txt[:300])
        g.screenshot(path=f'{OUT}/clock_{W}_result.png')
        g.evaluate("openDeck&&openDeck()"); g.clock.run_for(500)
        ok(f'{W}: no clock in the practice deck', not g.evaluate("!!document.querySelector('.modal.on .qclk')"))
        ok(f'{W}: no page errors', not e, str(e))
        c.close()
    b.close()
print('FAILS', fails)
