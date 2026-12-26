import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
# 英文版：中文是預設、切換會記住、英文畫面沒有漏翻的中文、手機寬度放得下
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')]
body='''
    # 畫面上（含 aria-label、alt、placeholder）還有中文或 undefined 的地方；切換按鈕本來就寫中文
    HAN="""()=>{const o=new Set(),bad=/[\\\\u3001-\\\\u303f\\\\u3400-\\\\u9fff\\\\uff00-\\\\uffef]|undefined|NaN/,w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const e=n.parentElement;if(e.closest('script,style,#lng'))continue;if(bad.test(n.data))o.add(n.data.trim().slice(0,60))}
     for(const e of document.querySelectorAll('[aria-label],[alt],[placeholder]'))if(!e.closest('#lng'))for(const a of['aria-label','alt','placeholder'])if(bad.test(e.getAttribute(a)||''))o.add(a+'='+e.getAttribute(a));return[...o].slice(0,8)}"""
    # 字被切掉或超出畫面的按鈕與卡片
    CUT="""()=>{const o=[];if(document.documentElement.scrollWidth>innerWidth)o.push('page '+document.documentElement.scrollWidth);for(const e of document.querySelectorAll('button,.dir,.fare,.tot,.live,.late,.lb2,.wh,.seg,h2,.sp,.opp'))if(e.offsetWidth&&e.scrollWidth>e.clientWidth+1&&e.id!=='train')o.push((e.className||e.id)+': '+e.innerText.slice(0,40).replace(/\\\\n/g,'/')+' '+e.scrollWidth+'>'+e.clientWidth);return o.slice(0,6)}"""
    def chk(g,n):
        g.wait_for_timeout(60);h=g.evaluate(HAN);ok('no Chinese: '+n,not h,h);h=g.evaluate(CUT);ok('fits: '+n,not h,h)
    EN={'bkk-lang':'en'}
    # 預設中文，按一下換英文並記住，再按回中文；路線要留著
    g=new();ok('default zh',g.evaluate('document.documentElement.lang')=='zh-Hant' and '想去哪裡' in g.inner_text('h1') and g.inner_text('#lng [aria-pressed=true]')=='中文')
    fx(g,P('E4'));dest(g,'BL31');g.tap('#lng [data-lg=en]');g.wait_for_timeout(300);fx(g,P('E4'));ok('switch',g.evaluate("document.documentElement.lang+localStorage['bkk-lang']")=='enen' and 'Sanam Chai' in g.inner_text('#bto') and vis(g,'res'),g.inner_text('#ask'));ok('title','Bangkok by Train' in g.title())
    g.reload();g.wait_for_timeout(200);ok('remembered',g.inner_text('#lng [aria-pressed=true]')=='EN');g.tap('#lng [data-lg=zh]');g.wait_for_timeout(300);ok('back to zh','三塘' in g.inner_text('#bto') or '要去' in g.inner_text('#bto'),g.inner_text('#bto'));ok('zh kept',g.evaluate("localStorage['bkk-lang']")=='zh')
    # 英文連結：沒選過語言才生效
    g.goto(U+'?lang=en');g.wait_for_timeout(200);ok('own choice wins',g.evaluate('document.documentElement.lang')=='zh-Hant')
    g=new();g.evaluate('localStorage.clear()');g.goto(U+'?lang=en');g.wait_for_timeout(200);ok('?lang=en',g.evaluate('document.documentElement.lang')=='en' and g.is_visible('h1'));g.goto(U);g.wait_for_timeout(200);ok('?lang=en kept',g.evaluate('document.documentElement.lang')=='en')
    # 分享來的路線換語言後還在
    g=new();g.goto(U+'?n=1#r=A1~E4');g.wait_for_timeout(200);g.tap('#lng [data-lg=en]');g.wait_for_timeout(300);ok('shared kept','Suvarnabhumi' in g.inner_text('#bfrom') and g.inner_text('.shr span')=='A route shared with you',g.inner_text('#ask'))
    # 不能儲存的瀏覽器：還是能切換
    c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);g=c.new_page();g.route('**/*googleapis*',lambda r:r.abort());g.on('pageerror',lambda e:print('ERR',e));g.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new Error('no')}})");g.goto(U);g.wait_for_timeout(200)
    g.tap('#lng [data-lg=en]');g.wait_for_timeout(300);ok('no storage en',g.evaluate('document.documentElement.lang')=='en');g.tap('#lng [data-lg=zh]');g.wait_for_timeout(300);ok('no storage zh',g.evaluate('document.documentElement.lang')=='zh-Hant')
    # 每個畫面，最窄與一般寬度
    for W in(320,390):
        w=f' {W}';v={'viewport':{'width':W,'height':760}}
        g=new(EN,**v);chk(g,'home waiting'+w)
        for code,n in((1,'deny'),(2,'fail')):
            g.evaluate(f'err({code})');chk(g,'home '+n+w)
        g=new(EN,**v);fx(g,(25.03,121.5));fx(g,(25.03,121.5));chk(g,'home far'+w)
        g=new(EN,**v);fx(g,(13.7389,100.5601));chk(g,'home'+w);g.screenshot(path=SHOTS+f'/en{W}.png',full_page=True)
        g.tap('#bto');chk(g,'search'+w);g.fill('#q','zzzzqq');chk(g,'no result'+w)
        for q,e in(('暹羅','Siam'),('Asok','Asok'),('สยาม','Siam'),('黎明寺','Wat Arun'),('Golden Mount','Wat Saket')):
            g.fill('#q',q);g.wait_for_timeout(40);ok('search '+q,e in g.inner_text('#ls .row'),g.inner_text('#ls'))
        chk(g,'results'+w);g.tap('#bk')
        for i in range(5):g.tap(f'[data-wk="{i}"]');chk(g,f'walk {i}'+w);g.tap('#sh [data-x]')
        g.tap('[data-qk=air]');chk(g,'airport'+w);g.tap('#sh [data-x]');g.tap('[data-qk=last]');chk(g,'last trains'+w);g.tap('#sh [data-x]')
        g.tap('[data-qk=hotel]');ok('hotel name',g.input_value('#fn')=='Hotel');chk(g,'save place'+w);g.fill('#fn','');g.tap('[data-fsave]');chk(g,'save error'+w);g.fill('#fn','Hotel');g.tap('[data-fsave]');g.wait_for_timeout(60);chk(g,'saved'+w)
        g.tap('[data-fman]');chk(g,'edit places'+w);g.tap('#fs [data-fx]')
        g.evaluate("document.querySelector('[data-gs]')?.click()");chk(g,'guide'+w);g.evaluate("document.querySelector('[data-turn]')?.click()");chk(g,'guide consent'+w);g.evaluate("document.querySelector('[data-gc]').click()")
        g.tap('nav [data-v=vm]');g.wait_for_timeout(150);chk(g,'map'+w);g.tap('nav [data-v=vs]')
        for k in range(g.locator('#cats button').count()):g.locator('#cats button').nth(k).tap();chk(g,f'places {k}'+w)
        n=g.locator('#pl .sc').count();ok('all places',n>140,n);bad=[]
        for k in(0,1):g.locator('#pl [data-wt]').nth(k).tap()
        chk(g,'wish saved'+w);g.tap('#cats [data-k="想去"]');ok('wish list'+w,g.locator('#pl .wgo').count()==2);chk(g,'wish list'+w);g.tap('nav [data-v=vr]');chk(g,'home wish list'+w);g.tap('nav [data-v=vs]');g.tap('#cats [data-k="全部"]')
        # 每一張介紹卡（景點；美食另外看）
        bad=g.evaluate("(H=>{const f=eval(H),o=[];for(const e of document.querySelectorAll('#pl .sc')){e.click();const h=f();if(h.length)o.push(h);document.querySelector('#sh [data-x]').click()}return o.slice(0,4)})("+json.dumps(HAN)+")");ok('place cards'+w,not bad,bad)
        g.goto(U+'?n=2#food',wait_until='domcontentloaded');g.wait_for_timeout(250);chk(g,'food'+w);bad=g.evaluate("(H=>{const f=eval(H),o=[];for(const e of document.querySelectorAll('#pl .sc')){e.click();const h=f();if(h.length)o.push(h);document.querySelector('#sh [data-x]').click()}return o.slice(0,4)})("+json.dumps(HAN)+")");ok('food cards'+w,not bad,bad)
        # 路線：各線、走路、轉車、景點、同站
        for a_,q in(('E4','Sanam Chai'),('A1','Asok'),('RN10','Bang Wa'),('BL1','Itsaraphap'),('PP1','YL15'),('MT2','Khlong San'),('W1','Grand Palace'),('BL22','Asok'),('N9','Lat Phrao'),('BL33','BL5'),('E23','Queen Sirikit National'),('PK1','RN8'),('S2','Terminal 21'),('BL25','BL31'),('BL26','BL20')):
            g=new({**EN,'bkk-from':'s0'},**v);fx(g,P(a_));dest(g,q);chk(g,f'route {a_} {q}'+w)
            for i in range(g.locator('.pfc').count()):
                g.locator('.pfc').nth(i).tap();chk(g,f'platform check {a_} {i}'+w)
                for k in range(g.locator('.pk').count()):g.locator('.pk').nth(k).tap();chk(g,f'platform answer {a_} {i}.{k}'+w)
                g.tap('#sh [data-x]')
            if a_=='E4':
                g.screenshot(path=SHOTS+f'/enr{W}.png',full_page=True)
                for k in range(12):
                    e=g.query_selector('[data-st="1"]:not([disabled])')
                    if not e:break
                    e.tap();chk(g,f'ride {k}'+w)
                g.tap('.act [data-tk]');g.wait_for_selector('#tki img',timeout=8000);chk(g,'ticket'+w);g.screenshot(path=SHOTS+f'/ent{W}.png');g.tap('#sh [data-x]');g.tap('.act [data-new]');chk(g,'my tickets'+w)
    # 搭車中的定位訊息：估計、坐過站、方向錯
    g=new(EN);fx(g,P('BL22'));dest(g,'BL31');g.evaluate('adv(60)')
    for f in(.3,.6,1):g.evaluate('adv(40)');fx(g,M('BL22','BL23',f));g.wait_for_timeout(420);chk(g,'riding')
    for k in range(4):g.evaluate('adv(90)');fx(g,P('BL23'),2000,90);g.wait_for_timeout(800);chk(g,'estimate')
    g=new(EN);fx(g,P('BL22'));dest(g,'BL31');g.evaluate('adv(60)')
    for a_,b_ in(('BL22','BL21'),('BL21','BL20')):
        for f in(.3,.6,1):g.evaluate('adv(40)');fx(g,M(a_,b_,f))
    ok('wrong way','wrong way' in g.inner_text('#live'),live(g));chk(g,'wrong way')
    # 首頁問候：四個時段都要是英文
    for h_ in(7,12,17,22):
        g=new(EN);g.add_init_script("{const D=Date.now.bind(Date),o=Date.parse('2026-12-28T%02d:30+07:00')-D();Date.now=()=>D()+o}"%h_);g.reload();g.wait_for_timeout(200);chk(g,f'greeting {h_}');ok(f'greeting text {h_}','Bangkok.' in g.inner_text('#hi'),g.inner_text('#hi'))
    # 分享文字
    g=new(EN);g.add_init_script("window.sent=[];navigator.share=async d=>{sent.push(d)}");g.reload();g.wait_for_timeout(200);fx(g,P('BL22'));dest(g,'BL28');g.tap('[data-share]');g.wait_for_timeout(100);x=g.evaluate('sent[0]');print(x);ok('share text',x['url'].endswith('?lang=en#r=BL22~BL28') and x['text'].startswith('Sukhumvit to Hua Lamphong, about'),x)
    # 資料要齊：P 每一項都有英文名稱、介紹；有提醒的都翻了
    import subprocess
    r=subprocess.run(['node','-e',"process.argv[2]='index.html';const z=require('./dev/tests/dump.js').P;const h=require('fs').readFileSync('index.html','utf8'),x=h.match(/const XE=`([^`]*)`/)[1].split('\\\\n').map(l=>l.split('|'));const b=[];z.forEach((p,i)=>{if(!x[i]||!x[i][0]||!x[i][1]||!!p.note!==!!x[i][2])b.push(i)});const D=h.match(/const DI=(\\\\{.*\\\\});/)[1],E=h.match(/const DE=(\\\\{.*\\\\});/)[1];for(const k in JSON.parse(D))if(JSON.parse(D)[k][1]&&!JSON.parse(E)[k])b.push(k);console.log(x.length===z.length,JSON.stringify(b))"],capture_output=True,text=True);ok('data complete',r.stdout.strip()=='true []',r.stdout+r.stderr[-300:])
'''
exec(compile(head+body,'english','exec'))
