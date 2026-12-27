import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
import http.server,threading,functools
from playwright.sync_api import sync_playwright
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=ROOT)
s=http.server.ThreadingHTTPServer(('127.0.0.1',8127),H);threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,color_scheme='dark',geolocation={'latitude':13.8050,'longitude':100.5735,'accuracy':20},permissions=['geolocation'])
    g=c.new_page();g.add_init_script("localStorage.setItem('bkk-tour','1')");g.set_default_timeout(5000);g.on('pageerror',lambda e:print('ERR',e));g.route('**/*googleapis*',lambda r:r.abort());g.route('**/*wikimedia*/**',lambda r:r.abort())
    g.goto('http://localhost:8127/index.html');g.wait_for_timeout(900)
    T=lambda q:g.inner_text(q).replace('\n','/')
    g.tap('#fv [data-fadd]');g.tap('[data-fsave]');print(T('#fs .er'))
    g.tap('[data-q="酒店"]');g.check('#fl');g.screenshot(path=SHOTS+'/1.png');g.tap('[data-fsave]');print(T('#fv'))
    g.tap('#fv [data-fadd]');g.fill('#fn','<b>小明</b> & 家');g.tap('[data-fst]');g.fill('#q','E9');g.press('#q','Enter');print(T('#fs'));g.tap('[data-fsave]');print(T('#fv'))
    g.evaluate('scrollTo(0,150)');g.wait_for_timeout(200);g.screenshot(path=SHOTS+'/2.png')
    c.set_geolocation({'latitude':13.7456,'longitude':100.5342,'accuracy':20});g.wait_for_timeout(500)
    g.reload();g.wait_for_timeout(900);g.tap('#fv [data-f]');g.wait_for_timeout(300);print(T('#ask'),'|',T('#res')[:150]);print(g.eval_on_selector_all('#res .act a,#res .act button','e=>e.map(x=>x.textContent+" "+(x.href||""))'))
    g.tap('#bto');g.wait_for_timeout(100);print(T('#ls')[:160]);g.screenshot(path=SHOTS+'/3.png');g.fill('#q','小明');print(T('#ls'));g.press('#q','Enter');g.wait_for_timeout(200);print(T('#ask'))
    g.tap('#bto');g.fill('#q','BL31');g.press('#q','Enter');g.wait_for_timeout(200);g.tap('#res [data-fadd]');print(T('#fs')[:80]);g.tap('[data-fx]')
    g.tap('#bto');g.fill('#q','小明');g.press('#q','Enter');g.wait_for_timeout(200);g.reload();g.wait_for_timeout(900);print('reload',T('#ask'));g.tap('[data-new]');g.tap('[data-fman]');g.screenshot(path=SHOTS+'/4.png')
    g.tap('.mg:nth-of-type(3) [data-fe]');g.fill('#fn','老家');g.tap('[data-fsave]');g.tap('[data-fman]');g.tap('[data-fd]');g.tap('[data-fd]');g.tap('[data-fx]');print(T('#fv'),g.evaluate("localStorage['bkk-fav']"),g.evaluate('document.documentElement.scrollWidth'))
