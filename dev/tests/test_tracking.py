import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
import http.server,threading,functools,json
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',8139),functools.partial(Q,directory=ROOT));threading.Thread(target=sv.serve_forever,daemon=True).start()
U='http://localhost:8139/index.html'
MOCK='''(()=>{try{if(!sessionStorage.tour)localStorage.setItem('bkk-tour','1')}catch(e){}  /* 其他測試不要新手帶領 */let off=+(sessionStorage.o||0);const D=Date.now.bind(Date);Date.now=()=>D()+off;window.adv=s=>{off+=s*1000;sessionStorage.o=off};window.cbs={};let id=0;
const g={watchPosition(o,e){cbs[++id]=[o,e];return id},clearWatch(i){delete cbs[i]},getCurrentPosition(){}};Object.defineProperty(navigator,'geolocation',{value:g});
window.fix=(la,lo,acc=20,age=0)=>Object.values(cbs).forEach(c=>c[0]({coords:{latitude:la,longitude:lo,accuracy:acc},timestamp:Date.now()-age*1000}));window.err=c=>Object.values(cbs).forEach(x=>x[1]({code:c}))})()'''
S=json.loads(__import__('subprocess').run(['node','-e',"process.argv[2]='index.html';const m=require('./dev/tests/dump.js');console.log(JSON.stringify(m.S))"],capture_output=True,text=True).stdout)
P=lambda c:(S[c][3],S[c][4]); M=lambda a,b,t:(P(a)[0]+(P(b)[0]-P(a)[0])*t,P(a)[1]+(P(b)[1]-P(a)[1])*t)
ok=lambda n,c,x='':print('PASS' if c else 'FAIL',n,'' if c else x)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    def new(st=None,**k):
        c=b.new_context(**{**dict(viewport={'width':390,'height':844},has_touch=True,is_mobile=True),**k});g=c.new_page();g.set_default_timeout(4000);g.on('pageerror',lambda e:print('ERR',e))
        g.route('**/*googleapis*',lambda r:r.abort());g.route('**/*wikimedia*/**',lambda r:r.abort());g.add_init_script(MOCK)
        if st: g.add_init_script('if(!sessionStorage.x){sessionStorage.x=1;'+''.join(f'localStorage.setItem({json.dumps(a)},{json.dumps(v)});' for a,v in st.items())+'}')
        g.goto(U);g.wait_for_timeout(200);return g
    fx=lambda g,q,acc=20,age=0:(g.evaluate(f'fix({q[0]},{q[1]},{acc},{age})'),g.wait_for_timeout(20))
    live=lambda g:g.inner_text('#live').replace('\n','/') if g.query_selector('#live') else '(none)'
    def dest(g,q):g.tap('#bto');g.fill('#q',q);g.press('#q','Enter');g.wait_for_timeout(120)
    vis=lambda g,i:g.is_visible('#'+i) and not g.evaluate(f"document.getElementById('{i}').hidden")  # 視窗關閉後還會滑出一下，這時算已關閉
    # 返回鍵、焦點、捲動
    g=new();fx(g,P('BL15'));g.evaluate('scrollTo(0,300)');g.tap('#bto');g.wait_for_timeout(100);ok('ov focus',g.evaluate("document.activeElement.id")=='q');ok('inert',g.evaluate("document.querySelector('#app').inert"))
    g.go_back();g.wait_for_timeout(200);ok('back closes search',not vis(g,'ov'));ok('scroll kept',abs(g.evaluate('scrollY')-300)<60,g.evaluate('scrollY'))  # Playwright 點按前會自己捲一點;ok('focus back',g.evaluate("document.activeElement.id")=='bto')
    g.tap('nav [data-v=vs]');g.tap('#cats [data-k="全部"]');g.wait_for_timeout(100);g.evaluate('scrollTo(0,900)');g.wait_for_timeout(50);g.locator('#pl [data-s]').nth(8).tap();g.wait_for_timeout(150);ok('sheet',vis(g,'sh'));ok('locked',g.evaluate("getComputedStyle(document.body).position")=='fixed')
    y=g.evaluate('-parseFloat(document.body.style.top)');g.go_back();g.wait_for_timeout(200);ok('back closes sheet',not vis(g,'sh') and vis(g,'vs'));ok('list pos',abs(g.evaluate('scrollY')-y)<2,(g.evaluate('scrollY'),y))
    g.go_back();g.wait_for_timeout(200);ok('back to route tab',vis(g,'vr') and not vis(g,'vs'));ok('still on site',g.url.startswith(U))
    for _ in range(4):g.tap('#bto');g.press('#q','Escape');g.wait_for_timeout(30)
    g.wait_for_timeout(300);ok('hist settle',g.evaluate('history.state&&history.state.d||0')==0,g.evaluate('history.state'))
    dest(g,'BL29');ok('enter chooses, closed',not vis(g,'ov'));ok('from auto',"叻拋" in g.inner_text('#bfrom') );print(live(g))
    # 常用：未存的名稱不會被點背景弄丟
    g.tap('#cto');g.wait_for_timeout(100);g.tap('[data-fadd]');g.fill('#fn','我的酒店');g.touchscreen.tap(195,20);g.wait_for_timeout(100);ok('draft kept',vis(g,'fs') and g.input_value('#fn')=='我的酒店')
    # 訊號中斷推估
    g=new();fx(g,P('BL15'));dest(g,'BL29');fx(g,P('BL15'));ok('at BL15','你現在在/叻拋' in live(g),live(g))
    for t in(.3,.6,.9):g.evaluate('adv(25)');fx(g,M('BL15','BL16',t))
    ok('to BL16','BL16' in live(g),live(g));g.evaluate('adv(240);err(3)');g.wait_for_timeout(50);x=live(g);ok('estimate','推估' in x and 'BL16' not in x,x);print(x[:120])
    fx(g,P('BL20'),300);fx(g,P('BL20'),20);g.evaluate('adv(3)');fx(g,P('BL20'),18);fx(g,P('BL20'),19);ok('resync BL20','你現在在/拉瑪九' in live(g),live(g))
    fx(g,P('BL16'),65);ok('outlier ignored','BL20' in live(g),live(g))
    # 改目的地 → 從目前站
    g.evaluate('adv(20)');fx(g,M('BL20','BL21',.5));dest(g,'E9');ok('replan','碧武里' in g.inner_text('#bfrom'),g.inner_text('#bfrom'));print(live(g)[:100])
    g.evaluate('adv(30)');fx(g,P('BL21'));g.evaluate('adv(60)');fx(g,M('BL21','BL22',.6));
    # 重新整理後接續
    a=live(g);g.reload();g.wait_for_timeout(200);x=live(g);ok('restore','碧武里' in g.inner_text('#bfrom') and 'BL22' in x,x)
    # 靜止沒移動、訊號沒了
    g=new();fx(g,P('BL20'));dest(g,'BL34');fx(g,P('BL20'));g.evaluate('adv(200);err(3)');g.wait_for_timeout(50);x=live(g);ok('stale label','最後收到' in x and '我上車了' in x,x)
    g.tap('[data-board]');g.evaluate('adv(300)');g.evaluate('err(3)');g.wait_for_timeout(50);x=live(g);ok('board estimate','推估' in x and 'BL20/Phra' not in x,x);print(x[:110])
    # 手動不會被同位置覆蓋
    g=new();fx(g,P('BL20'));dest(g,'BL34');fx(g,P('BL20'))
    for _ in range(3):g.tap('[data-st="1"]')
    fx(g,P('BL20'),120);ok('manual holds','BL23' in live(g),live(g));fx(g,P('BL26'),200);ok('manual releases','BL26' in live(g),live(g))
    # 拒絕定位
    g=new({'bkk-from':'','bkk-to':''});g.evaluate('err(1)');dest(g,'BL29');
    if vis(g,'ov'):g.fill('#q','BL15');g.press('#q','Enter')
    else:g.tap('#bfrom');g.fill('#q','BL15');g.press('#q','Enter')
    g.wait_for_timeout(100);ok('denied has board','我上車了' in live(g),live(g));g.tap('[data-board]');g.wait_for_timeout(50);ok('board from start','BL15' in live(g),live(g))
    # 誤差大的首次定位
    g=new({'bkk-to':'s'+str(0)});g.evaluate("localStorage.clear()");g=new();fx(g,P('E3'),1500);dest(g,'BL29');fx(g,P('BL22'),20);ok('origin corrected','素坤逸' in g.inner_text('#bfrom') or '阿索' in g.inner_text('#bfrom'),g.inner_text('#bfrom'))
    # 遠方雜訊
    fx(g,(25.03,121.5));ok('glitch ignored',g.query_selector('#live') is not None and live(g)!='' ,live(g))
    # 純走路、到站
    g=new();fx(g,P('E4'));dest(g,'BL22');ok('walk only',live(g)=='' and '走路就到' in g.inner_text('#res'),live(g))
    g=new();fx(g,P('BL20'));dest(g,'BL22');fx(g,P('BL20'));
    for q in(M('BL20','BL21',.5),P('BL21'),M('BL21','BL22',.5)):g.evaluate('adv(50)');fx(g,q)
    x=live(g);ok('next stop alert','下一站就要下車' in x and g.query_selector('.live.al') is not None,x);g.screenshot(path=SHOTS+'/1.png');fx(g,P('BL22'));fx(g,(P('BL22')[0],P('BL22')[1]-.0035));ok('arrived latch','到了' in live(g),live(g))
    # 收藏與壞資料
    fav=json.dumps([{'id':'a1','n':'酒店','i':'hotel','c':'BL29'},{'id':'b1','n':'x','i':'star','c':'constructor'},{'id':'c1','n':'y','i':'star','c':'BL1','la':'"><img src=x onerror=alert(1)>','lo':1}],ensure_ascii=False)
    for bad in({'bkk-to':'constructor'},{'bkk-rec':'constructor,s1'},{'bkk-trip':'{"a":1}','bkk-from':'s1'},{'bkk-fav':fav}):
        g=new(bad);ok('bad '+list(bad)[0],vis(g,'home'));g.tap('#bto');g.wait_for_timeout(60);ok(' search',g.inner_text('#ls')!='');
    g=new({'bkk-fav':json.dumps([{'id':'a1','n':'酒店','i':'hotel','c':'BL29'}],ensure_ascii=False)});fx(g,P('BL15'));g.tap('[data-f=fa1]');g.wait_for_timeout(100);fx(g,P('BL15'));g.tap('[data-st="1"]');ok('fav route','酒店' in g.inner_text('#bto'),g.inner_text('#bto'))
    # 替代下車站
    g=new();fx(g,P('CEN'));dest(g,'恰圖恰週末市集');ok('alt N8','N8' in g.inner_text('#bto'),g.inner_text('#bto'));dest(g,'朱拉隆功大學');print(g.inner_text('#bto').replace('\n','/'),g.inner_text('#res')[:60].replace('\n','/'))
    g.tap('nav [data-v=vm]');g.wait_for_timeout(100);g.go_back();g.wait_for_timeout(150);ok('map back',vis(g,'vr'))
    # 版面
    for w,h,cs in((320,640,'light'),(390,844,'dark'),(844,390,'light')):
        g=new(viewport={'width':w,'height':h},color_scheme=cs);fx(g,P('A6'));dest(g,'PP2');fx(g,P('A6'));ok(f'{w} no overflow',g.evaluate('document.documentElement.scrollWidth')<=w);g.screenshot(path=SHOTS+f'/v{w}.png');
        if w==390:g.evaluate("scrollTo(0,document.querySelector('.tot').offsetTop-20)");g.wait_for_timeout(100);g.screenshot(path=SHOTS+'/v390b.png')
        if w==844:
            g.tap('nav [data-v=vm]');g.wait_for_timeout(200);bx=g.locator('#map').bounding_box();
            g.evaluate("(()=>{const t=document.querySelector('#map text')||0})()");g.touchscreen.tap(bx['x']+bx['width']/2,bx['y']+bx['height']/2);g.wait_for_timeout(200);g.screenshot(path=SHOTS+'/v844m.png')
