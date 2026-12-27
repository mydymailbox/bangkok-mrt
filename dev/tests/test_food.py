import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
import http.server,threading,functools
from playwright.sync_api import sync_playwright
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=ROOT)
s=http.server.ThreadingHTTPServer(('127.0.0.1',8128),H);threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,color_scheme='dark',geolocation={'latitude':13.7424,'longitude':100.5101,'accuracy':20},permissions=['geolocation'])
    g=c.new_page();g.add_init_script("localStorage.setItem('bkk-tour','1')");g.set_default_timeout(5000);g.on('pageerror',lambda e:print('ERR',e));g.route('**/*googleapis*',lambda r:r.abort());g.route('**/*wikimedia*/**',lambda r:r.abort())
    g.goto('http://localhost:8128/index.html');g.wait_for_timeout(900)
    g.evaluate("document.querySelector('.eat').scrollIntoView({block:'center'})");g.wait_for_timeout(200);g.screenshot(path=SHOTS+'/1.png')
    g.tap('[data-eat]');g.wait_for_timeout(200);g.screenshot(path=SHOTS+'/2.png')
    g.tap('#pl .sc');g.wait_for_timeout(200);g.screenshot(path=SHOTS+'/3.png');print(g.eval_on_selector_all('#sh a','e=>e.map(x=>x.href)'))
    g.tap('#sh [data-go]');g.wait_for_timeout(300);print(g.inner_text('#ask').replace('\n','/'))
    g.tap('#bto');g.fill('#q','jeh o');g.press('#q','Enter');g.wait_for_timeout(300);print(g.inner_text('#res').replace('\n','/')[:900]);g.evaluate("document.querySelector('.eat').scrollIntoView({block:'center'})");g.wait_for_timeout(200);g.screenshot(path=SHOTS+'/4.png')
    g.tap('nav [data-v=vs]')
    for q in ['PK20','BL15','BL31','G2']:
        g.tap('#ctr');g.fill('#q',q);g.press('#q','Enter');g.tap('#cats [data-k="美食"]');print(q,g.eval_on_selector_all('#pl .sc','e=>e.map(x=>x.querySelector("b").textContent+":"+x.querySelector(".ds").textContent)'))
    print(g.evaluate('document.documentElement.scrollWidth'))
