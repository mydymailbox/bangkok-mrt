import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
# 票價、付款方式、第一個畫面看得到月台與方向、路網圖英文站名
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')]
body='''
    SET=lambda g,iso:g.evaluate(f"(()=>{{const w=Date.parse('{iso}+07:00');adv((w-Date.now())/1000)}})()")
    F=lambda g:[x.replace('\\n',' ') for x in g.locator('.fare').all_inner_texts()]
    def go(a,c,day='2026-12-28T14:00',**k):
        g=new(**k);SET(g,day);fx(g,P(a));dest(g,c);return g
    for a,c,want in (('BL22','BL23',['17 泰銖']),('BL22','BL31',['37 泰銖']),('BL11','BL29',['44 泰銖']),('A1','A8',['45 泰銖']),('A1','A6',['35 泰銖']),('N8','E9',['17–47 泰銖']),('N24','E4',['17–65 泰銖']),('W1','E4',['17–47 泰銖']),('PP1','PP5',['14–42 泰銖'])):
        x=F(go(a,c));ok(a+c,len(x)==len(want) and all(w in y for w,y in zip(want,x)),x)
    # 要出站的轉乘算兩張票
    x=F(go('A1','BL29'));print(x);ok('two tickets',len(x)==2,x)
    # BTS 付款說明依日期切換
    x=F(go('N8','E4'));ok('bts 2026','單程票' in x[0] and '信用卡' not in x[0],x)
    g=go('N8','E4','2027-01-02T14:00');x=F(g);ok('bts 2027','信用卡' in x[0],x);ok('no stale','還不能刷' not in g.inner_text('.pay'))
    # 第一個畫面：月台、方向、付款都在導覽列上方
    for a,c in (('E4','大皇宮、玉佛寺'),('BL22','BL31'),('A1','A8')):
        g=go(a,c);y=g.evaluate("(()=>{const n=document.querySelector('nav').getBoundingClientRect().top;return [document.querySelector('.dir').getBoundingClientRect().bottom,document.querySelector('.fare').getBoundingClientRect().bottom,n]})()");print(a,c,y);ok('first screen '+a,max(y[:2])<=y[2],y);g.screenshot(path=SHOTS+f'/fare-{a}.png')
    # 狀態卡：出發前在下面，按下一站後移到最上面並看得到
    g=go('BL22','BL31');ok('live below',g.evaluate("document.querySelector('.tot').getBoundingClientRect().top<document.querySelector('#live').getBoundingClientRect().top"))
    g.tap('[data-st="1"]');g.wait_for_timeout(100);ok('live on top',g.evaluate("(()=>{const l=document.querySelector('#live').getBoundingClientRect();return l.bottom<document.querySelector('.tot').getBoundingClientRect().top+30&&l.top>=0&&l.bottom<innerHeight})()"));g.tap('[data-st="-1"]');ok('one live',g.evaluate("document.querySelectorAll('#live').length")==1)
    # 用位置判斷已出發，也會移到最上面
    g=go('BL22','BL31');g.evaluate('adv(60)');fx(g,M('BL22','BL23',.6));g.evaluate('adv(40)');fx(g,P('BL23'));ok('gps on top',g.evaluate("document.querySelector('#res').firstElementChild.id")=='live')
    g=go('BL22','BL31',viewport={'width':320,'height':640});ok('320',g.evaluate('document.documentElement.scrollWidth')<=320)
    # 路網圖
    g=go('BL22','BL31');g.tap('nav [data-v=vm]');g.wait_for_timeout(200);t=g.locator('#map svg.g text').all_text_contents();ok('map en',any('Sanam Chai' in x and '山南猜' in x for x in t),t);g.screenshot(path=SHOTS+'/fare-map.png')
    g=new();fx(g,P('E4'));g.tap('nav [data-v=vm]');g.wait_for_timeout(300);t=g.locator('#map svg.g text').all_text_contents();print(len(t),t[:3]);ok('map labels',len(t)>=10 and any('Asok' in x for x in t),t);g.screenshot(path=SHOTS+'/fare-map0.png')
'''
exec(compile(head+body,'fare','exec'))
