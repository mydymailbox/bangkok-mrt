import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
# 定位很不準（室內誤差可達 2000 公尺）：首頁和起點清單不能說「你在這一站」「離你最近」或走路幾分鐘，變準後自動恢復
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')].replace('8139','8144')
body='''
    q=P('N9');nb=lambda g:g.inner_text('#nb');ls=lambda g:g.inner_text('#ls')
    W={'zh':('可能在這附近','2.0 公里','最近','現在在','定位不準'),'en':('may be near here','2.0 km','Nearest',"You are at",'ough location'),'th':('อาจอยู่แถวนี้','2.0 กม.','ใกล้คุณที่สุด','คุณอยู่ที่','ไม่แม่นยำ')}
    for la,(may,err,nr,at,rg) in W.items():
        g=new({} if la=='zh' else {'bkk-lang':la},viewport={'width':320,'height':700});fx(g,q,2000);t=nb(g)
        ok(la+' home',may in t and err in t and nr not in t and at not in t,t);ok(la+' three stations, no minutes',len(g.query_selector_all('#nb .oth button'))==3 and not g.query_selector('#nb .sign') and not g.query_selector('#nb [data-gs]'),t)
        ok(la+' fits',g.evaluate('document.documentElement.scrollWidth')==320);ok(la+' start label',{'zh':'估計','en':'guess','th':'คาดเดา'}[la] in g.inner_text('#bfrom'));g.evaluate("document.querySelector('#nb').scrollIntoView()");g.evaluate('scrollBy(0,-20)');g.wait_for_timeout(100);g.screenshot(path=SHOTS+f'/rough-{la}.png')
        g.tap('#bfrom');g.wait_for_timeout(150);t=ls(g);ok(la+' list',may in t and nr not in t and g.eval_on_selector_all('#ls [data-aw]','e=>e.every(x=>!x.textContent)'),t[:200])
        fx(g,q,15);t=ls(g);ok(la+' list recovers',nr in t and may not in t and g.eval_on_selector_all('#ls [data-aw]','e=>e.length==3&&e.every(x=>x.textContent)'),t[:200])
        g.tap('#bk');t=nb(g);ok(la+' label recovers','（' not in g.inner_text('#bfrom') and '(' not in g.inner_text('#bfrom'));ok(la+' home recovers',may not in t and at in t and g.query_selector('#nb .sign') is not None,t)
        g.wait_for_timeout(150);fx(g,q,2000);ok(la+' rough again',may in nb(g),nb(g))
    # 界線：150 公尺照舊
    g=new();fx(g,q,150);ok('150 m is fine','現在在' in nb(g),nb(g))
    # 猜的起點要提醒；定位證實或自己選了就不提醒
    res=lambda g:g.inner_text('#res')
    g=new();fx(g,q,2000);dest(g,'BL29');ok('guessed start','起點是估計的' in res(g),res(g)[:200]);g.screenshot(path=SHOTS+'/rough-route.png')
    fx(g,q,15);ok('confirmed','起點是估計的' not in res(g),res(g)[:200])
    g=new();fx(g,q,2000);dest(g,'BL29');fx(g,P('BL20'),15);ok('start corrected','起點是估計的' not in res(g) and '拉瑪九' in g.inner_text('#bfrom'),g.inner_text('#bfrom'))
    g=new();fx(g,q,2000);dest(g,'BL29');g.tap('#res [data-ef]');g.wait_for_timeout(150);ok('opens start list',g.is_visible('#ov'));g.fill('#q','N8');g.press('#q','Enter');g.wait_for_timeout(150);ok('chosen start','起點是估計的' not in res(g) and 'Mo Chit' in g.inner_text('#bfrom'),res(g)[:200])
    # 末班車和設施：先請他確認；自己選過起點就用選的
    g.evaluate('lastSheet()');ok('uses chosen','Mo Chit' in g.inner_text('#sh') and '請先確認' not in g.inner_text('#sh'),g.inner_text('#sh')[:200])
    g=new();fx(g,q,2000);g.evaluate('lastSheet()');ok('last trains ask','請先確認' in g.inner_text('#sh'));g.evaluate('facSheet()');ok('facilities ask','請先確認' in g.inner_text('#sh'))
    fx(g,q,15);g.evaluate('lastSheet()');ok('no ask when good','請先確認' not in g.inner_text('#sh'))
'''
exec(compile(head+body,'rough','exec'))
