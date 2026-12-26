import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
# 像 App 的部分：放到手機桌面的教學、視窗往下滑關閉、換頁動畫
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')]
body='''
    IP='Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/27.0 Mobile/15E148 Safari/604.1'
    EN={'bkk-lang':'en'}
    def drag(g,y0,y1,x0=195,x1=None,ms=16,steps=12,hold=0):
        s=g.context.new_cdp_session(g);x1=x0 if x1 is None else x1;T=lambda t,p:s.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':p})
        T('touchStart',[{'x':x0,'y':y0}])
        for i in range(1,steps+1):T('touchMove',[{'x':x0+(x1-x0)*i/steps,'y':y0+(y1-y0)*i/steps}]);g.wait_for_timeout(ms)
        g.wait_for_timeout(hold);T('touchEnd',[]);g.wait_for_timeout(450)
    top=lambda g,i:g.evaluate(f"document.querySelector('#{i}>div').getBoundingClientRect().top")
    # 教學
    g=new(user_agent=IP);g.evaluate('scrollTo(0,0)');g.wait_for_timeout(300);g.screenshot(path=SHOTS+'/ins-home.png');ok('card',g.is_visible('[data-ins]'));g.tap('[data-ins]');g.wait_for_timeout(400);x=g.inner_text('#sh');ok('ios steps',all(k in x for k in('分享','加入主畫面','打開為網頁 App','加入')) and '安裝並建立捷徑' not in x,x);g.screenshot(path=SHOTS+'/ins-ios.png')
    ok('ios selected',g.get_attribute('[data-inst=i]','aria-pressed')=='true');g.tap('[data-inst=a]');g.wait_for_timeout(100);x=g.inner_text('#sh');ok('android steps','安裝並建立捷徑' in x and 'Safari' not in x,x);g.screenshot(path=SHOTS+'/ins-android.png')
    g.go_back();g.wait_for_timeout(400);ok('back closes',not vis(g,'sh'))
    g.tap('[data-insx]');ok('dismissed',not g.query_selector('.ins') and g.locator('.insl').count()==1);g.reload();g.wait_for_timeout(200);ok('stays dismissed',not g.query_selector('.ins'));g.tap('.insl');g.wait_for_timeout(100);ok('still reachable','加入主畫面' in g.inner_text('#sh'))
    g=new();g.tap('[data-ins]');g.wait_for_timeout(100);ok('android default',g.get_attribute('[data-inst=a]','aria-pressed')=='true')
    g.evaluate("(()=>{const e=new Event('beforeinstallprompt',{cancelable:true});e.prompt=async()=>{window.asked=1};dispatchEvent(e);window.pd=e.defaultPrevented})()");g.wait_for_timeout(50);g.screenshot(path=SHOTS+'/ins-prompt.png');g.tap('[data-insgo]');g.wait_for_timeout(350);ok('native install',g.evaluate('window.asked===1&&pd') and not vis(g,'sh'))
    g.evaluate("dispatchEvent(new Event('appinstalled'))");ok('installed',not g.query_selector('.ins') and '已放到手機桌面' in g.inner_text('#tst'))
    g=new(user_agent=IP+' Line/15.0');g.tap('[data-ins]');ok('in-app browser','用瀏覽器開啟' in g.inner_text('#sh'))
    g=new(is_mobile=False,has_touch=False,viewport={'width':1200,'height':800});ok('not on desktop',not g.query_selector('.ins') and g.locator('.insl').count()==0)
    # 從桌面打開時不再出現；英文版裝好後仍是英文
    c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);g=c.new_page();g.set_default_timeout(4000);g.add_init_script(MOCK+";Object.defineProperty(navigator,'standalone',{value:true})");g.goto(U);g.wait_for_timeout(200);ok('hidden when installed',not g.query_selector('.ins') and g.locator('.insl').count()==0)
    m=json.load(open('manifest.webmanifest'));e=json.load(open('manifest.en.webmanifest'));ok('manifests',m['id']==e['id'] and m['icons']==e['icons'] and e['start_url']=='./?lang=en');e=json.load(open('manifest.th.webmanifest'));ok('th manifest file',m['id']==e['id'] and m['icons']==e['icons'] and e['start_url']=='./?lang=th')
    g=new();ok('zh manifest',g.evaluate("document.querySelector('link[rel=manifest]').href").endswith('/manifest.webmanifest'));g=new(EN,user_agent=IP);ok('en manifest',g.evaluate("document.querySelector('link[rel=manifest]').href").endswith('/manifest.en.webmanifest'))
    for v,k in((390,'390'),(320,'320')):
        for t in('i','a'):
            for st in(None,EN,{'bkk-lang':'th'}):
                g=new(st,user_agent=IP,viewport={'width':v,'height':700});g.tap('[data-ins]');g.tap(f'[data-inst={t}]');g.wait_for_timeout(350);n=f'{k} {t} '+(st['bkk-lang'] if st else 'zh');ok('fits '+n,g.evaluate("(()=>{const d=document.querySelector('#sh>div');return d.scrollWidth<=d.clientWidth&&[...d.querySelectorAll('.mk')].every(m=>m.scrollWidth<=m.clientWidth+1)})()"))
                x=g.inner_text('#sh');ok('english '+n,not st or not any('\\u3000'<=q<='\\u9fff' for q in x),x)
                if st:g.screenshot(path=SHOTS+f'/ins-{st['bkk-lang']}{k}{t}.png')
    # 往下滑關閉
    g=new();fx(g,P('BL15'));g.tap('[data-qk=last]');g.wait_for_timeout(400);y=top(g,'sh')
    drag(g,y+30,y+80,hold=150);ok('short drag stays',vis(g,'sh') and abs(top(g,'sh')-y)<2,top(g,'sh'))
    drag(g,y+60,y+62,20,300);ok('sideways stays',vis(g,'sh') and abs(top(g,'sh')-y)<2)
    drag(g,y+30,y+330);ok('drag closes',not vis(g,'sh') and not g.evaluate("document.querySelector('#sh>div').style.translate"));g.wait_for_timeout(200);ok('hist after drag',g.evaluate('history.state&&history.state.d||0')==0)
    g.tap('[data-qk=last]');g.wait_for_timeout(400);ok('opens again in place',abs(top(g,'sh')-y)<2,(top(g,'sh'),y));drag(g,y+30,y+130,ms=0,steps=2);ok('flick closes',not vis(g,'sh'))
    # 內容捲動過時，往下滑是捲回去
    g=new(viewport={'width':390,'height':560});g.locator('[data-wk]').nth(0).tap();g.wait_for_timeout(400);drag(g,450,250);s=g.evaluate("document.querySelector('#sh>div').scrollTop");ok('scrolls',s>50,s);drag(g,250,330);ok('scroll back first',vis(g,'sh') and g.evaluate("document.querySelector('#sh>div').scrollTop")<s)
    # 常用車站：沒存的名稱不會滑掉
    g=new();g.tap('[data-qk=hotel]');g.wait_for_timeout(400);y=top(g,'fs');g.fill('#fn','我的飯店');drag(g,y+30,y+330);ok('draft kept',vis(g,'fs') and g.input_value('#fn')=='我的飯店' and '還沒儲存' in g.inner_text('#tst'));g.fill('#fn','');drag(g,y+30,y+330);ok('empty closes',not vis(g,'fs'))
    # 動畫真的有播；關掉動態效果時不播
    g=new();g.tap('[data-qk=last]');g.wait_for_timeout(60);a=top(g,'sh');g.wait_for_timeout(400);z=top(g,'sh');ok('slides in',a>z+5,(a,z));g.evaluate("document.querySelector('#sh').hidden=true");g.wait_for_timeout(60);ok('slides out',g.is_visible('#sh') and top(g,'sh')>z);ok('taps pass through',g.evaluate("!document.elementFromPoint(195,40).closest('#sh')"));g.wait_for_timeout(350);ok('gone',not g.is_visible('#sh'))
    n="document.getElementById('vs').getAnimations().length";g.evaluate("document.querySelector('nav [data-v=vs]').click()");ok('tab slides',g.evaluate(n)==1);g.wait_for_timeout(400);ok('tab settled',g.evaluate(n)==0)
    g=new(reduced_motion='reduce');g.tap('[data-qk=last]');a=top(g,'sh');g.wait_for_timeout(300);ok('reduced sheet',abs(a-top(g,'sh'))<1);g.tap('#sh [data-x]');ok('reduced close',not g.is_visible('#sh'));g.evaluate("document.querySelector('nav [data-v=vs]').click()");ok('reduced tab',g.evaluate(n)==0)
    # 選完車站要收起鍵盤
    g=new();fx(g,P('BL15'));dest(g,'BL29');g.wait_for_timeout(50);ok('keyboard gone',g.evaluate("document.activeElement.id")!='q')
'''
exec(compile(head+body,'app','exec'))
