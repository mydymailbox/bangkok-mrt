import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
import re
import http.server,threading,functools
from playwright.sync_api import sync_playwright
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=ROOT)
s=http.server.ThreadingHTTPServer(('127.0.0.1',8126),H);threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,geolocation={'latitude':13.7449,'longitude':100.5342,'accuracy':20},permissions=['geolocation'])
    g=c.new_page();g.add_init_script("localStorage.setItem('bkk-tour','1')");g.on('pageerror',lambda e:print('ERR',e));g.route('**/*googleapis*',lambda r:r.abort());g.route('**/*wikimedia*/**',lambda r:r.abort())
    g.goto('http://localhost:8126/index.html');g.wait_for_timeout(900);
    import urllib.parse as U
    bad=[]
    g.tap('nav [data-v=vs]');g.tap('#cats [data-k="全部"]')
    n=g.eval_on_selector_all('#pl .sc','e=>e.length')
    for k in range(n):
        g.evaluate(f"document.querySelectorAll('#pl .sc')[{k}].click()")
        h=g.eval_on_selector('#sh .act a','e=>e.href+"#"+e.textContent');q=U.parse_qs(U.urlparse(h).query)['destination'][0]
        if re.search('[一-鿿]',q): bad.append(q)
        if k in(1,42,63): print(h,'|',g.inner_text('#sh .wh').replace('\n',' '))
        g.evaluate("document.querySelector('#sh [data-x]').click()")
    print(n,'bad',bad)
