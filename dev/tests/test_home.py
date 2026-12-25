import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
# 首頁：早晚換色、捷徑、散步路線、標題字型用字
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')]
body='''
    import re,urllib.parse
    SET=lambda g,iso:g.evaluate(f"(()=>{{const w=Date.parse('{iso}+07:00');adv((w-Date.now())/1000)}})()")
    def at(iso,**k):g=new(**k);SET(g,iso);fx(g,P('E4'));g.reload();g.wait_for_timeout(200);fx(g,P('E4'));g.wait_for_timeout(100);return g
    for h,t in (('07:00','am'),('12:00','day'),('17:30','pm'),('22:00','nig'),('01:00','nig')):
        g=at('2026-12-28T'+h);ok('sky '+h,g.evaluate("document.querySelector('#hero').dataset.t")==t);g.evaluate('scrollTo(0,0)');g.wait_for_timeout(1700);g.screenshot(path=SHOTS+f'/home-{h[:2]}.png')
    # 標題用到的字都有下載
    font=set(urllib.parse.unquote(re.search(r'LXGW[^"]*text=([^"]+)"',open('index.html').read())[1]))
    txt=''.join(g.locator('#home h2,#home .wk1 b,#hero h1').all_inner_texts())+'今天的車票，收好了我的車票分享路線';miss={c for c in txt if '\\u4e00'<=c<='\\u9fff'}-font-set('曼谷捷運怎麼搭');ok('font glyphs',not miss,miss)
    # 機場
    g=at('2026-12-28T14:00');g.tap('[data-qk=air]');g.wait_for_timeout(100);g.screenshot(path=SHOTS+'/air.png');g.tap('[data-air] >> nth=0');g.wait_for_timeout(150);ok('air asks dest',vis(g,'ov') and not vis(g,'sh'));g.fill('#q','E4');g.press('#q','Enter');g.wait_for_timeout(150);ok('air route','Suvarnabhumi' in g.inner_text('#bfrom') and g.is_visible('.dir'))
    # 回酒店：沒存過先請使用者存，存過直接查路線
    g=at('2026-12-28T14:00');g.tap('[data-qk=hotel]');ok('hotel form',g.input_value('#fn')=='酒店');g.tap('[data-fst]');g.fill('#q','BL22');g.press('#q','Enter');ok('name kept',g.input_value('#fn')=='酒店');g.tap('[data-fsave]');g.wait_for_timeout(100);fx(g,P('BL12'));g.tap('[data-loc]');fx(g,P('BL12'));g.tap('[data-qk=hotel]');g.wait_for_timeout(150);ok('hotel route','酒店' in g.inner_text('#bto') and g.is_visible('.dir'),g.inner_text('#ask'))
    # 末班車：兩個方向，和路線頁同一份資料；有存酒店會提醒
    g=at('2026-12-28T23:00');g.tap('[data-qk=last]');g.wait_for_timeout(100);x=g.inner_text('#sh');print(x.replace('\\n','/'));ok('last',all(k in x for k in('Asok','Sukhumvit','Lak Song','Kheha','Khu Khot')));g.screenshot(path=SHOTS+'/last.png')
    g.tap('#sh [data-lp]');g.fill('#q','CEN');g.press('#q','Enter');g.wait_for_timeout(100);x=g.inner_text('#sh');ok('last other','Bang Wa' in x and 'National Stadium' in x,x);g.tap('#sh [data-x]');g.wait_for_timeout(100);ok('from kept','Siam' not in g.inner_text('#bfrom'))
    g=new({'bkk-fav':json.dumps([{'id':'a1','n':'<i>飯店</i>','i':'hotel','c':'BL28'}],ensure_ascii=False)});SET(g,'2026-12-28T23:00');fx(g,P('E4'));g.tap('[data-qk=last]');g.wait_for_timeout(100);x=g.inner_text('#sh .late');print(x);ok('hotel last','<i>飯店</i>' in x,x)
    g=new();g.evaluate('err(1)');g.wait_for_timeout(50);g.tap('[data-qk=last]');ok('last no loc','先選車站' in g.inner_text('#sh'))
    # 散步
    n=g.evaluate("document.querySelectorAll('[data-wk]').length");ok('walks',n==5,n);g.tap('#sh [data-x]')
    for i in range(n):
        g.locator('[data-wk]').nth(i).tap();g.wait_for_timeout(80);x=g.inner_text('#sh');print(x.split('\\n')[0:2],len(g.locator('.wl li').all()));ok('stops',len(g.locator('.wl li').all())>=3 and 'undefined' not in x and 'NaN' not in x,x)
        if i<2:g.screenshot(path=SHOTS+f'/walk{i}.png')
        g.tap('#sh [data-x]')
    g=at('2026-12-28T14:00');g.locator('[data-wk]').nth(0).tap();g.locator('.wl button').nth(1).tap();g.wait_for_timeout(100);ok('stop detail','暹羅博物館' in g.inner_text('#sh'));g.tap('#sh [data-x]');g.locator('[data-wk]').nth(0).tap();g.tap('[data-st0]');g.wait_for_timeout(150);ok('walk route','Sanam Chai' in g.inner_text('#bto') and g.is_visible('.dir'))
    for w,h in((320,568),(390,664),(844,390)):
        g=at('2026-12-28T17:30',viewport={'width':w,'height':h});ok(f'{w} fits',g.evaluate('document.documentElement.scrollWidth')<=w);g.evaluate('scrollTo(0,0)');g.wait_for_timeout(1700);g.screenshot(path=SHOTS+f'/home-w{w}.png')
        if w<400:ok(f'{w} ask visible',g.evaluate("document.querySelector('#bto').getBoundingClientRect().bottom<document.querySelector('nav').getBoundingClientRect().top"))
'''
exec(compile(head+body,'home','exec'))
