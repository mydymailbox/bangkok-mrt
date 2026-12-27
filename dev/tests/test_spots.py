import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
import http.server,threading,functools
from playwright.sync_api import sync_playwright
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=ROOT)
s=http.server.ThreadingHTTPServer(('127.0.0.1',8126),H);threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,geolocation={'latitude':13.7449,'longitude':100.5342,'accuracy':20},permissions=['geolocation'])
    g=c.new_page();g.add_init_script("localStorage.setItem('bkk-tour','1')");g.on('pageerror',lambda e:print('ERR',e));g.route('**/*googleapis*',lambda r:r.abort());g.route('**/*wikimedia*/**',lambda r:r.abort())
    g.goto('http://localhost:8126/index.html');g.wait_for_timeout(900);print(g.inner_text('#ns').replace('\n','/')[:500])
    g.tap('#bto');g.fill('#q','bl31');g.press('#q','Enter');g.wait_for_timeout(300)
    g.evaluate("document.querySelector('.ncs').scrollIntoView({block:'center'})");g.wait_for_timeout(200);g.screenshot(path=SHOTS+'/1.png')
    g.tap('nav [data-v=vs]');g.wait_for_timeout(200);g.screenshot(path=SHOTS+'/2.png');print(g.inner_text('#pl').replace('\n','/')[:1500])
    g.tap('#pl [data-s="2"]');g.wait_for_timeout(200);g.screenshot(path=SHOTS+'/3.png');g.tap('#sh .x')
    for q in ['A3','PK20','bl19','E17','pp6','bl30','N5']:
        g.tap('#ctr');g.fill('#q',q);g.press('#q','Enter');g.wait_for_timeout(100);print('##',q,g.eval_on_selector_all('#pl .sc','e=>e.map(x=>x.querySelector("b").textContent+":"+x.querySelector(".ds").textContent)'))
    g.tap('#cats [data-k="藝文展館"]');print(g.eval_on_selector_all('#pl .sc','e=>e.map(x=>x.querySelector("b").textContent+":"+x.querySelector(".ds").textContent)'))
    g.tap('nav [data-v=vr]');g.wait_for_timeout(100);print(g.evaluate('document.documentElement.scrollWidth'))
    g.tap('[data-new]');g.wait_for_timeout(200);g.evaluate('scrollTo(0,500)');g.wait_for_timeout(200);g.screenshot(path=SHOTS+'/4.png')
