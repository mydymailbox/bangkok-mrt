import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
# 站名列表標出目前到哪一站、搭車卡寫剩幾分鐘，兩者和推估的位置要一致
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')]
body='''
    import re
    w=lambda g,t=80:g.wait_for_timeout(t)
    cur=lambda g:g.evaluate("[...document.querySelectorAll('.stops .cur')].map(e=>e.dataset.at+'|'+e.textContent)")
    code=lambda g:g.inner_text('#live .t>b .code')
    lf=lambda g:g.inner_text('#live .lf') if g.query_selector('#live .lf') else ''
    num=lambda g:int((re.findall('[0-9]+',lf(g)) or [0])[0])
    adv=lambda g,s:(g.evaluate(f'adv({s});err(3)'),w(g,1200))
    def ride(a='BL29',z='BL15',lang='zh',**k):
        g=new({'bkk-lang':lang},**k);fx(g,P(a),1200);dest(g,z);return g
    g=ride();ok('nothing before boarding',cur(g)==[] and '約' not in lf(g),cur(g))
    g.tap('.mid summary');w(g);ok('start button in list',g.is_visible('[data-bd]'))
    x=g.evaluate("(()=>{const r=[...document.querySelectorAll('.mid li>:last-child')].map(e=>e.getBoundingClientRect().right);return Math.max(...r)-Math.min(...r)})()");ok('codes line up',x<1,x)
    g.screenshot(path=SHOTS+'/list0.png')
    y=g.evaluate("document.querySelector('.stops').getBoundingClientRect().top");g.tap('[data-bd]');w(g);y2=g.evaluate("document.querySelector('.stops').getBoundingClientRect().top")
    ok('list stays put',abs(y-y2)<3 and g.evaluate("document.querySelector('.mid details').open"),(y,y2));ok('start button gone',not g.is_visible('[data-bd]'))
    ok('total is labelled','全程' in g.inner_text('.tot') and not g.is_visible('.tot .dpb') and not g.is_visible('.arb'),g.inner_text('.tot'))
    n0=num(g);eta=g.inner_text('[data-eta]');ok('minutes at start',20<=n0<=30,lf(g))
    adv(g,600);c=cur(g);ok('one row, same as card',len(c)==1 and code(g) in c[0] and '推估' in c[0],(c,live(g)));ok('list still open',g.evaluate("document.querySelector('.mid details').open"))
    ok('minutes count down',abs(n0-10-num(g))<=1,(n0,num(g)));ok('same arrival',g.inner_text('[data-eta]')==eta and eta in g.inner_text('.la'),(eta,g.inner_text('[data-eta]'),g.inner_text('.la')))
    ok('passed rows dimmed',g.evaluate("[...document.querySelectorAll('.stops .sp,.stops li')].findIndex(e=>e.classList.contains('cur'))===document.querySelectorAll('.stops .dn').length"))
    g.screenshot(path=SHOTS+'/list1.png',full_page=True)
    # 關掉再展開，看得到目前這一站
    g.tap('.mid summary');w(g);g.evaluate("scrollTo(0,document.querySelector('.mid summary').getBoundingClientRect().top+scrollY-700)");g.tap('.mid summary');w(g,200);ok('current row in view',g.evaluate("(()=>{const r=document.querySelector('li.cur').getBoundingClientRect();return r.top>=0&&r.bottom<innerHeight-60})()"))
    # 按上一站、下一站：列表和分鐘跟著變，之後繼續倒數
    a=num(g);g.tap('[data-st="1"]');g.tap('[data-st="1"]');w(g);b1=num(g);ok('next: fewer minutes',b1<a and code(g) in cur(g)[0],(a,b1,cur(g)))
    adv(g,120);ok('keeps going after correction',abs(b1-2-num(g))<=1 and code(g) in cur(g)[0],(b1,num(g),live(g)))
    g.tap('[data-st="-1"]');w(g);ok('previous: row follows',code(g) in cur(g)[0],(cur(g),live(g)))
    g.evaluate('adv(20)');g.reload();w(g,300);ok('after reopening',len(cur(g))==1 and code(g) in cur(g)[0] and num(g)>0,(cur(g),lf(g)))
    adv(g,1500);ok('arrived',not g.query_selector('.lf') and 'BL15' in cur(g)[0],(cur(g),live(g)))
    # 轉車：分鐘是到轉車站，抵達時間是到最後一站
    g=ride('BL29','E9');g.tap('[data-board]');w(g);r=g.inner_text('.la');adv(g,120);ok('transfer',len(cur(g))==1 and num(g)>0 and '轉車' in g.inner_text('.go') and g.inner_text('.la')==r,(r,live(g)))
    adv(g,3000);k=num(g);ok('waits at the transfer',not g.query_selector('.lf') and len(cur(g))==1,(live(g),cur(g)));
    if g.query_selector('[data-board]'):g.tap('[data-board]');w(g);ok('second train',num(g)>0 and len(cur(g))==1,(live(g),cur(g)))
    # 定位很準時也一樣
    g=new();fx(g,P('BL21'));dest(g,'BL29');g.evaluate('adv(60)');fx(g,M('BL21','BL22',.6));w(g);ok('accurate fix',len(cur(g))==1 and code(g) in cur(g)[0] and '推估' not in cur(g)[0],(cur(g),live(g)))
    for lang,pat in(('en','about'),('th','ประมาณ')):
        g=ride(lang=lang,viewport={'width':320,'height':700});g.tap('[data-board]');adv(g,1080);g.tap('.mid summary');w(g);ok(lang,pat in lf(g) and g.evaluate("document.documentElement.scrollWidth<=innerWidth"),lf(g));g.screenshot(path=SHOTS+f'/list-{lang}.png',full_page=True)
    g=ride(color_scheme='dark');g.tap('[data-board]');adv(g,1200);g.tap('.mid summary');w(g,300);g.screenshot(path=SHOTS+'/list-dark.png',full_page=True)
    b.close()
'''
exec(compile(head+body,'test_onlist','exec'))
