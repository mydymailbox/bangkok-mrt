import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')].replace("args=['--no-sandbox']","args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream']")
body='''
    ORI="window.ori=(al,be=20,ga=0,w)=>{const e=new Event(w===undefined?'deviceorientationabsolute':'deviceorientation');Object.assign(e,{alpha:al,beta:be,gamma:ga,absolute:w===undefined});if(w!==undefined)e.webkitCompassHeading=w;dispatchEvent(e)}"
    def spin(g,*a):
        g.evaluate(ORI)
        for _ in range(30):g.evaluate(f"ori({','.join(map(str,a))})")
        g.wait_for_timeout(120)
    T=lambda g:(g.inner_text('#ga'),g.inner_text('#gb'),g.inner_text('#gn'))
    st=P('N12');ENT=json.load(open(ROOT+'/dev/data/entrances.json'));cc=[e for e in ENT if e[3]=='N12'];st=(cc[0][0],cc[0][1]) if cc else st
    print('入口',cc)
    # 目標在正北
    g=new();fx(g,(st[0]-.003,st[1]),15);g.tap('[data-gs]');g.wait_for_timeout(100);print(T(g))
    if 1:
        spin(g,0);a=T(g);ok('north=ahead','往前' in a[0] or '稍微' in a[0],a);print(a);g.wait_for_timeout(300);g.screenshot(path=SHOTS+'/1.png')
        spin(g,90);print('面向西',T(g)[0]);spin(g,270);print('面向東',T(g)[0]);spin(g,180);print('面向南',T(g)[0])
        spin(g,0,90);print('直立面北',T(g)[0]);spin(g,270,85);print('直立面東',T(g)[0]);spin(g,0,60,10);print('斜拿面北',T(g)[0])
    # 鏡頭
    g.tap('[data-cam]');g.wait_for_timeout(900);ok('camera on',g.evaluate("!!document.querySelector('#gv').srcObject")and 'cam' in g.evaluate("document.querySelector('#gd').className"));spin(g,20,80);g.wait_for_timeout(300);g.screenshot(path=SHOTS+'/2.png')
    # 指引線：面向目的地才畫，背對或定位不準時不畫
    GRN="(()=>{const c=document.querySelector('#gl'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=0;i<d.length;i+=4)if(d[i+3]>90&&d[i+1]>200&&d[i]<150)n++;return n})()"
    spin(g,0,75);g.wait_for_timeout(200);n=g.evaluate(GRN);ok('line ahead',n>2000,n);ok('arrow hidden','ar' in g.evaluate("document.querySelector('#gd').className").split());g.screenshot(path=SHOTS+'/ar1.png')
    spin(g,180,75);g.wait_for_timeout(200);n=g.evaluate(GRN);ok('no line behind',n==0,n);ok('arrow back','ar' not in g.evaluate("document.querySelector('#gd').className").split())
    spin(g,0,75);fx(g,(st[0]-.003,st[1]),90);g.wait_for_timeout(100);ok('no line when vague',g.evaluate(GRN)==0 and '先不畫' in T(g)[2],T(g));spin(g,0,5);fx(g,(st[0]-.003,st[1]),10);g.wait_for_timeout(100);ok('hold up hint','拿直' in T(g)[2],T(g))
    # 路口轉彎：先徵求同意，之前不得連線
    calls=[];S2=(st[0]-.003,st[1])
    def h(r):
        calls.append(r.request.url);W=lambda la,lo,m,t:{'maneuver':{'location':[lo,la],'modifier':m,'type':t}}
        r.fulfill(json={'code':'Ok','routes':[{'distance':420,'geometry':{'coordinates':[[S2[1],S2[0]],[S2[1]+.001,S2[0]],[S2[1]+.001,st[0]],[st[1],st[0]]]},'legs':[{'steps':[W(S2[0],S2[1],'','depart'),W(S2[0],S2[1]+.001,'left','turn'),W(st[0],st[1]+.001,'left','turn'),W(st[0],st[1],'','arrive')]}]}]},headers={'Access-Control-Allow-Origin':'*'})
    g.route('**/routing.openstreetmap.de/**',h);g.tap('[data-turn]');g.wait_for_timeout(200);ok('ask first',g.is_visible('#gq') and not calls);g.screenshot(path=SHOTS+'/3.png');g.tap('[data-yes]');g.wait_for_timeout(400);spin(g,0,20);print(T(g),len(calls));ok('turn',"後左轉" in T(g)[1],T(g));ok('right side','右' in T(g)[0],T(g));g.wait_for_timeout(300);g.screenshot(path=SHOTS+'/4.png')
    spin(g,275,75);g.wait_for_timeout(250);n=g.evaluate(GRN);ok('route line',n>1000,n);g.screenshot(path=SHOTS+'/ar2.png');spin(g,0,20)
    fx(g,(S2[0],S2[1]+.00095),10);print('過第一個路口',T(g));ok('advance','直走' in T(g)[0] or '前' in T(g)[0],T(g))
    fx(g,(S2[0]+.001,S2[1]+.004),10);ok('throttle',len(calls)==1);g.evaluate('adv(40)');fx(g,(S2[0]+.001,S2[1]+.004),10);g.wait_for_timeout(200);ok('reroute',len(calls)==2,len(calls))
    fx(g,st,10);print('抵達',T(g));ok('there','車站就在附近' in T(g)[0],T(g))
    g.go_back();g.wait_for_timeout(250);ok('back closes',not vis(g,'gd'));ok('camera off',g.evaluate("!document.querySelector('#gv').srcObject"))
    # 服務失敗、沒有羅盤
    g=new();fx(g,(st[0]-.003,st[1]),15);g.route('**/routing.openstreetmap.de/**',lambda r:r.abort());g.tap('[data-gs]');g.tap('[data-turn]');g.tap('[data-yes]');g.wait_for_timeout(300);print(T(g));ok('fallback','查不到' in T(g)[2]);ok('cardinal','往' in T(g)[0] and '方走' in T(g)[0],T(g))
    # iPhone 權限流程與羅盤
    c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);g=c.new_page();g.on('pageerror',lambda e:print('ERR',e));g.route('**/*googleapis*',lambda r:r.abort());g.route('**/*wikimedia*/**',lambda r:r.abort());g.add_init_script(MOCK);g.add_init_script("window.asked=0;DeviceOrientationEvent.requestPermission=()=>{asked++;return Promise.resolve('granted')}");g.goto(U);g.wait_for_timeout(200);fx(g,(st[0]-.003,st[1]),15);g.tap('[data-gs]');g.wait_for_timeout(100);ok('ios asked',g.evaluate('asked')==1)
    spin(g,123,20,0,0);print('iOS 平放面北',T(g)[0]);ok('ios north','左' not in T(g)[0] and '右邊' not in T(g)[0],T(g));spin(g,33,20,0,90);print('iOS 平放面東',T(g)[0]);spin(g,123,88,0,180);print('iOS 直立面北（羅盤值翻轉）',T(g)[0]);ok('ios upright','左' not in T(g)[0] and '回' not in T(g)[0],T(g))
    c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,permissions=['camera']);g=c.new_page();g.route('**/*googleapis*',lambda r:r.abort());g.route('**/*wikimedia*/**',lambda r:r.abort());g.add_init_script(MOCK);g.add_init_script("DeviceOrientationEvent.requestPermission=()=>Promise.resolve('granted')");g.goto(U);g.wait_for_timeout(200);fx(g,(st[0]-.003,st[1]),15);g.tap('[data-gs]');g.tap('[data-cam]');g.wait_for_timeout(700);spin(g,123,80,0,0);ok('ios lay flat first','放平' in T(g)[2] and g.evaluate(GRN)==0,T(g));spin(g,123,20,0,0);spin(g,123,80,0,180);g.wait_for_timeout(150);ok('ios line',g.evaluate(GRN)>2000,T(g))
    # 路線頁直接開鏡頭：從 Lat Phrao 到 Chatuchak（使用者找不到入口的例子）
    for ios in(0,1):
        c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);g=c.new_page();g.on('pageerror',lambda e:print('ERR',e));g.route('**/*googleapis*',lambda r:r.abort());g.route('**/*wikimedia*/**',lambda r:r.abort());g.add_init_script(MOCK)
        g.add_init_script("window.log=[];{const m=navigator.mediaDevices,f=m.getUserMedia.bind(m);m.getUserMedia=c=>{log.push('cam');return f(c)}}"+("DeviceOrientationEvent.requestPermission=()=>{log.push('ask');return new Promise(r=>setTimeout(()=>{log.push('ok');r('granted')},150))}" if ios else "delete DeviceOrientationEvent.requestPermission"))
        g.goto(U);g.wait_for_timeout(200);q=P('BL15');fx(g,(q[0]-.0015,q[1]),10);dest(g,'RN2');e=g.locator('[data-ar]');ok("button",e.count()==1 and "Lat Phrao" in e.inner_text(),e.inner_text());y=e.bounding_box();ok('before card',y['y']<g.locator('.ride').first.bounding_box()['y'])
        g.screenshot(path=SHOTS+'/arb.png');e.tap();g.wait_for_timeout(900);ok('one tap camera','cam' in g.evaluate("document.querySelector('#gd').className").split() and 'Lat Phrao' in g.inner_text('#gt'),g.evaluate('log'));ok('order',g.evaluate('log')==(['ask','ok','cam'] if ios else ['cam']),g.evaluate('log'))
        fx(g,(q[0]-.0015,q[1]),10);n=0
        for al in range(0,360,20):
            spin(g,al,75);n=max(n,g.evaluate(GRN))
        ok('line from result',n>1000,(n,T(g)))
        E1=min((e for e in ENT if e[3]in('BL15','YL1')),key=lambda e:(e[0]-q[0]+.0015)**2+(e[1]-q[1])**2);fx(g,(E1[0],E1[1]),10);ok('near',('附近' in T(g)[0]) and '2 號月台' in T(g)[1] and '不用再畫線' in T(g)[2],T(g))
        g.go_back();g.wait_for_timeout(250);ok('closed, back on route',not vis(g,'gd') and vis(g,'res') and g.evaluate("!document.querySelector('#gv').srcObject"))
    # 不給用鏡頭：說明原因，箭頭照樣能用；問權限時關掉，鏡頭不能留著開
    g=new();fx(g,(q[0]-.0015,q[1]),10);dest(g,'RN2');g.evaluate("void(navigator.mediaDevices.getUserMedia=()=>Promise.reject(new Error('no')))");g.tap('[data-ar]');g.wait_for_timeout(200);ok('denied',vis(g,'gd') and '箭頭一樣可以用' in T(g)[2],T(g))
    g=new();fx(g,(q[0]-.0015,q[1]),10);dest(g,'RN2');g.evaluate("(()=>{const m=navigator.mediaDevices,f=m.getUserMedia.bind(m);m.getUserMedia=async c=>{await new Promise(r=>setTimeout(r,300));return window.st=await f(c)}})()");g.tap('[data-ar]');g.wait_for_timeout(50);g.tap('[data-gc]');g.wait_for_timeout(900);ok('closed early',g.evaluate("!!window.st&&st.getTracks().every(t=>t.readyState==='ended')"))
    # 鏡頭剛開、畫面還沒播出來就關掉，不能出錯，鏡頭也要關（頁面錯誤會印 ERR）
    g=new();fx(g,(q[0]-.0015,q[1]),10);dest(g,'RN2');g.evaluate("(()=>{const m=navigator.mediaDevices,f=m.getUserMedia.bind(m);m.getUserMedia=async c=>window.st=await f(c);HTMLMediaElement.prototype.play=()=>new Promise(r=>setTimeout(r,600))})()");g.tap('[data-ar]');g.wait_for_function('window.st');g.evaluate("document.querySelector('[data-gc]').click()");g.wait_for_timeout(900);ok('closed while starting',g.evaluate("st.getTracks().every(t=>t.readyState==='ended')&&!document.querySelector('#gd').classList.contains('cam')"))
    # 景點、常用
    g=new({'bkk-fav':json.dumps([{'id':'a1','n':'酒店','i':'hotel','c':'BL28','la':13.7395,'lo':100.514}],ensure_ascii=False)});fx(g,P('BL28'));dest(g,'金佛寺');g.tap('#res [data-gp]');ok('spot',vis(g,'gd') and '金佛寺' in g.inner_text('#gt'));g.tap('[data-gc]');g.wait_for_timeout(200);ok('closed',not vis(g,'gd'));dest(g,'酒店');g.tap('#res [data-gf]');ok('fav','酒店' in g.inner_text('#gt'))
    for w,hh in((320,568),(844,390)):
        g=new(viewport={'width':w,'height':hh});fx(g,(st[0]-.003,st[1]),15);g.tap('[data-gs]');spin(g,30);g.wait_for_timeout(200);ok(f'{w} fits',g.evaluate("(()=>{const r=document.querySelector('#gx').getBoundingClientRect(),h=document.querySelector('.gh').getBoundingClientRect();return r.bottom<=innerHeight&&h.top>=0&&document.documentElement.scrollWidth<=innerWidth})()"));g.screenshot(path=SHOTS+f'/v{w}.png')
'''
exec(compile(head+body,'guide','exec'))
