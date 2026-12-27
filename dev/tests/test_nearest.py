# 選起點時，「離你最近」的車站後面要有距離，而且會跟著位置更新
import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
import http.server,threading,functools
from playwright.sync_api import sync_playwright
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=ROOT)
s=http.server.ThreadingHTTPServer(('127.0.0.1',8143),H);threading.Thread(target=s.serve_forever,daemon=True).start()
def ck(n,ok,v=''):print('ok  ' if ok else 'FAIL',n,v)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for lang in('zh','en'):
        c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,color_scheme='dark',geolocation={'latitude':13.7960,'longitude':100.5900,'accuracy':20},permissions=['geolocation'])
        g=c.new_page();g.add_init_script("localStorage.setItem('bkk-tour','1')");g.set_default_timeout(5000);g.on('pageerror',lambda e:print('ERR',e));g.route('**/*googleapis*',lambda r:r.abort());g.route('**/*wikimedia*/**',lambda r:r.abort())
        g.goto('http://localhost:8143/index.html'+('?lang=en' if lang=='en' else ''));g.wait_for_timeout(900)
        A=lambda:g.eval_on_selector_all('#ls [data-aw]','e=>e.map(x=>x.textContent)')
        K=lambda:g.eval_on_selector_all('#ls [data-aw]','e=>e.map(x=>x.dataset.aw)')
        home=g.inner_text('#nb .sign .w').split()
        g.tap('#bfrom');g.wait_for_timeout(200);a=A();k=K();print(a,home)
        ck(lang+' 三站都有距離',len(a)==3 and all(('約 ' if lang=='zh' else 'About ') in x and 'm' in x for x in a))
        ck(lang+' 和首頁一致',' '.join(home[-2:]) in a[0],home)
        g.screenshot(path=f'{SHOTS}/nearest-{lang}.png')
        c.set_geolocation({'latitude':13.79443,'longitude':100.59445,'accuracy':20});g.wait_for_timeout(800)
        ck(lang+' 走到站會更新',A()[0]==('就在這' if lang=='zh' else 'Right here') and K()==k,A())
        g.fill('#q','Asok');ck(lang+' 搜尋結果不顯示',A()==[])
        g.tap('#cl');g.tap('#cl');g.tap('#bto');g.wait_for_timeout(100);ck(lang+' 選目的地不顯示',A()==[])
        ck(lang+' 沒有左右捲動',g.evaluate('document.documentElement.scrollWidth')==390)
        c.close()
