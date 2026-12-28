import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
# 從背景切回來（iPhone 桌面版不會自己重新載入）：時間、位置、網頁版本都要更新
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')]
body='''
    import re
    HID="(()=>{let h=false;Object.defineProperty(document,'hidden',{get:()=>h,configurable:true});window.away=s=>{h=true;document.dispatchEvent(new Event('visibilitychange'));adv(s);h=false;document.dispatchEvent(new Event('visibilitychange'))}})()"
    PAGE=open('index.html').read();NEW=PAGE.replace('// 從背景切回來。','// 新版。從背景切回來。',1);assert NEW!=PAGE
    def app(st=None,ver=None,**k):
        g=new(st,service_workers='block',**k);g.add_init_script(HID);v={'h':PAGE,'n':0}
        def serve(r):
            if r.request.resource_type=='document':v['n']+=1
            r.fulfill(body=v['h'],content_type='text/html; charset=utf-8')
        g.route(re.compile('^http://localhost:8139/(index[.]html)?([?#].*)?$'),serve);g.reload();g.wait_for_timeout(200);v['n']=0;return g,v
    eta=lambda g:g.inner_text('[data-eta]')
    mm=lambda t:int(t[:2])*60+int(t[3:])
    # 離開 4 分鐘再回來：抵達時間往後 4 分鐘（以前要超過 5 分鐘才更新）
    g,v=app();fx(g,P('BL15'));dest(g,'BL29');a=eta(g);g.evaluate('away(240)');g.wait_for_timeout(100);ok('eta after 4 min',3<=(mm(eta(g))-mm(a))%1440<=6,(a,eta(g)))
    # 位置：離開很久後，拿到新位置前不說「你在」舊的那一站；起點沒自己選過就跟著換
    g,v=app();fx(g,P('BL15'));ok('near before','Lat Phrao' in g.inner_text('#nb'));dest(g,'BL29');g.evaluate('away(3600)');g.wait_for_timeout(100);x=live(g);ok('old place gone','你現在在' not in x and '離你最近' not in x,x);fx(g,P('BL22'));g.wait_for_timeout(100);ok('start follows','Sukhumvit' in g.inner_text('#bfrom'),g.inner_text('#bfrom'))
    # 自己選的起點不能被換掉
    g,v=app();fx(g,P('BL15'));dest(g,'BL29');g.tap('#bfrom');g.fill('#q','BL20');g.press('#q','Enter');g.evaluate('away(3600)');fx(g,P('BL22'));g.wait_for_timeout(100);ok('chosen start kept','Phra Ram 9' in g.inner_text('#bfrom'),g.inner_text('#bfrom'))
    # 拒絕定位的人，時間一樣要更新
    g,v=app({'bkk-from':'','bkk-to':''});g.evaluate('err(1)');dest(g,'BL29')
    if not vis(g,'ov'):g.tap('#bfrom')
    g.fill('#q','BL15');g.press('#q','Enter')
    g.wait_for_timeout(100);a=eta(g);g.evaluate('away(1200)');g.wait_for_timeout(100);ok('eta without location',18<=(mm(eta(g))-mm(a))%1440<=24,(a,eta(g)))
    # 搭車中切出去再回來，行程要接著走，不重新載入
    g,v=app();fx(g,P('BL20'));dest(g,'BL34');g.evaluate('adv(60)')
    for t in(.3,.6,.9):g.evaluate('adv(25)');fx(g,M('BL20','BL21',t))
    a=live(g);e0=eta(g);v['h']=NEW;g.evaluate('away(180)');g.wait_for_timeout(600);x=live(g);ok('ride continues','推估' in x or 'BL2' in x,(a,x));ok('no reload on ride',v['n']==0 and g.is_visible('#nw'));ok('eta fixed on ride',eta(g)==e0)
    # 新版網頁：切回來直接換；同一版不動
    g,v=app();fx(g,P('BL15'));g.evaluate('away(3600)');g.wait_for_timeout(600);ok('same version stays',v['n']==0 and not g.query_selector('#nw'))
    v['h']=NEW;g.evaluate('away(3600)');g.wait_for_timeout(1200);ok('reloads to new',v['n']==1 and '// 新版。' in g.content(),v['n']);g.evaluate('away(3600)');g.wait_for_timeout(600);ok('then stays',v['n']==1 and not g.query_selector('#nw'),v['n'])
    # 有視窗開著時只提示；按更新才換
    g,v=app();g.tap('[data-qk=last]');v['h']=NEW;g.evaluate('away(3600)');g.wait_for_timeout(600);ok('open sheet: ask',v['n']==0 and vis(g,'sh') and g.is_visible('#nw'));g.tap('#sh [data-x]');g.wait_for_timeout(400);g.screenshot(path=SHOTS+'/newver.png');ok('bar fits',g.evaluate('document.documentElement.scrollWidth')<=390);g.tap('[data-nw]');g.wait_for_timeout(800);ok('update button',v['n']==1 and not g.query_selector('#nw'))
    g,v=app({'bkk-lang':'en'});g.tap('nav [data-v=vs]');v['h']=NEW;g.evaluate('away(3600)');g.wait_for_timeout(600);ok('other tab: ask',v['n']==0 and 'new version' in g.inner_text('#nw'));g.tap('[data-nx]');ok('dismiss',not g.query_selector('#nw'))
    # 伺服器一直給不同內容也不會重複載入；離線或壞掉時沒事
    g,v=app();v['h']=NEW;g.evaluate('away(3600)');g.wait_for_timeout(1200);v['h']=NEW.replace('// 新版','// 更新版',1);g.evaluate('away(400)');g.wait_for_timeout(600);ok('no reload loop',v['n']==1 and g.is_visible('#nw'),v['n'])
    g,v=app();v['h']='<p>login</p>';g.evaluate('away(3600)');g.wait_for_timeout(600);ok('bad page ignored',v['n']==0 and not g.query_selector('#nw'))
    # iPhone 收鍵盤後畫面沒有歸位：捲 1 像素再回來，按鈕列就會貼回底部。這裡用假的 visualViewport 模擬
    VV="(()=>{const v=new EventTarget();Object.assign(v,{scale:1,offsetTop:0,height:innerHeight});Object.defineProperty(window,'visualViewport',{value:v});window.mv=[];const f=window.scrollTo.bind(window);window.scrollTo=(x,y)=>{mv.push(y);f(x,y);if(window.fixes)v.offsetTop=0}})()"
    def vp(fixes=1):
        g=new();g.add_init_script(VV);g.reload();g.wait_for_timeout(200);fx(g,P('BL15'));dest(g,'BL29');g.wait_for_timeout(300);g.evaluate(f'window.fixes={fixes};scrollTo(0,600)');g.wait_for_timeout(300);g.evaluate('mv.length=0;scrollBy(0,40)');g.wait_for_timeout(400);return g
    g=vp();ok('healthy: no nudge',g.evaluate('mv.length')==0);y=g.evaluate('scrollY');g.evaluate("visualViewport.offsetTop=350;visualViewport.dispatchEvent(new Event('scroll'))");g.wait_for_timeout(400);ok('nudge and back',g.evaluate('mv')==[y-1,y] and g.evaluate('scrollY')==y and g.evaluate('visualViewport.offsetTop')==0,g.evaluate('[mv,scrollY]'))
    g=vp(0);g.evaluate("visualViewport.offsetTop=350;visualViewport.dispatchEvent(new Event('scroll'))");g.wait_for_timeout(2500);ok('gives up',g.evaluate('mv.length')<=8,g.evaluate('mv.length'))
    g=vp();g.evaluate("visualViewport.scale=2;visualViewport.offsetTop=350;visualViewport.dispatchEvent(new Event('scroll'))");g.wait_for_timeout(400);ok('zoomed: leave alone',g.evaluate('mv.length')==0)
    g=vp();g.tap('#bto');g.evaluate("visualViewport.offsetTop=350;visualViewport.dispatchEvent(new Event('resize'))");g.wait_for_timeout(400);ok('typing: leave alone',g.evaluate('mv.length')==0);g.fill('#q','BL22');g.press('#q','Enter');g.wait_for_timeout(600);ok('fixed after search',g.evaluate('visualViewport.offsetTop')==0)
    # 整套真的跑一次：有離線存檔、網路很慢時，切回來也要換到新版
    import tempfile,shutil,time
    d=tempfile.mkdtemp();[shutil.copy(f,d) for f in('index.html','sw.js','manifest.webmanifest','icon-192.png')];slow=[0]
    class H(Q):
        def do_GET(s):
            if s.path.split('?')[0]=='/' and slow[0] and s.headers.get('Sec-Fetch-Dest')!='empty':time.sleep(4)
            super().do_GET()
    s2=http.server.ThreadingHTTPServer(('127.0.0.1',8151),functools.partial(H,directory=d));threading.Thread(target=s2.serve_forever,daemon=True).start()
    c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);g=c.new_page();g.on('pageerror',lambda e:print('ERR',e));g.route('**/*googleapis*',lambda r:r.abort());g.add_init_script(MOCK);g.add_init_script(HID);g.goto('http://localhost:8151/');g.evaluate('navigator.serviceWorker.ready');g.wait_for_timeout(800);g.reload();g.wait_for_timeout(300);ok('sw active',g.evaluate('!!navigator.serviceWorker.controller'))
    open(d+'/index.html','w').write(NEW);slow[0]=1;g.evaluate('away(3600)');g.wait_for_timeout(4000);ok('new version with sw',g.evaluate("[...document.scripts].some(s=>s.textContent.includes('// 新版。'))"));shutil.rmtree(d)
    # 一直開著：抵達時間自己往後走
    g,v=app();fx(g,P('BL15'));dest(g,'BL29');a=eta(g);g.evaluate('adv(180)');g.wait_for_timeout(15500);ok('eta ticks',2<=(mm(eta(g))-mm(a))%1440<=5,(a,eta(g)))
'''
exec(compile(head+body,'resume','exec'))
