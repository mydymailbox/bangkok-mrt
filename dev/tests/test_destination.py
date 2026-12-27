import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
import http.server,threading,functools
from playwright.sync_api import sync_playwright
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=ROOT)
s=http.server.ThreadingHTTPServer(('127.0.0.1',8129),H);threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,color_scheme='dark',geolocation={'latitude':13.7376,'longitude':100.5172,'accuracy':20},permissions=['geolocation'])
    g=c.new_page();g.add_init_script("localStorage.setItem('bkk-tour','1')");g.set_default_timeout(5000);g.on('pageerror',lambda e:print('ERR',e));g.route('**/*googleapis*',lambda r:r.abort());g.route('**/*wikimedia*/**',lambda r:r.abort())
    g.goto('http://localhost:8129/index.html');g.wait_for_timeout(900)
    C=lambda t:print(t,'|',g.inner_text('#ctr').replace('\n','/'),'|',g.inner_text('#sw').replace('\n','/') if g.is_visible('#sw') else '-','|',g.inner_text('#pl').replace('\n','/')[:170])
    g.tap('#ns [data-eat]');C('home eat, no dest')
    g.tap('nav [data-v=vr]');g.tap('#bto');g.fill('#q','BL15');g.press('#q','Enter')
    g.tap('nav [data-v=vs]');C('dest+eat');g.tap('#cats [data-k="附近"]');C('dest near');g.wait_for_timeout(200);g.screenshot(path=SHOTS+'/1.png')
    g.tap('#sw button:nth-child(2)');C('mine');g.tap('#cats [data-k="美食"]');C('mine eat')
    g.tap('nav [data-v=vr]');g.tap('nav [data-v=vs]');C('return')
    g.tap('#ctr');print(g.inner_text('#ls').replace('\n','/')[:120]);g.fill('#q','E4');g.press('#q','Enter');C('manual')
    g.tap('nav [data-v=vr]');g.tap('#bto');g.fill('#q','BL31');g.press('#q','Enter');g.tap('nav [data-v=vs]');C('new dest');print(g.evaluate('document.documentElement.scrollWidth'))
