import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
import http.server,threading,functools,os
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
os.makedirs('/tmp/w',exist_ok=True);os.path.exists('/tmp/w/bangkok-mrt') or os.symlink(ROOT,'/tmp/w/bangkok-mrt')
sv=http.server.ThreadingHTTPServer(('127.0.0.1',8149),functools.partial(Q,directory='/tmp/w'));threading.Thread(target=sv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);g=c.new_page();g.add_init_script("localStorage.setItem('bkk-tour','1')");g.on('pageerror',lambda e:print('ERR',e))
    U='http://localhost:8149/bangkok-mrt/';g.goto(U,wait_until='domcontentloaded');g.evaluate('navigator.serviceWorker.ready');g.wait_for_timeout(1500)
    sv.shutdown();sv.server_close();c.set_offline(True);g.goto(U+'?v=9',wait_until='domcontentloaded');g.wait_for_timeout(300)
    g.tap('#bfrom');g.fill('#q','BL15');g.press('#q','Enter');g.wait_for_timeout(100);g.tap('#bto');g.fill('#q','大皇宫');g.press('#q','Enter');g.wait_for_timeout(200);print('offline:',g.inner_text('.tot').replace('\n','/'))
    g.tap('nav [data-v=vs]');g.tap('#cats [data-k="藝文展館"]');print(g.inner_text('#pl').count('暫停開放'))
