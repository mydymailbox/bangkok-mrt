import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
# 快到站提醒：前一站整個畫面提醒一次，開了響鈴會出聲
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')]
body='''
    SPY="window.beeps=0;(()=>{const s=OscillatorNode.prototype.start;OscillatorNode.prototype.start=function(t){beeps++;return s.call(this,t)}})()"
    def ride(a,d,st=None,**k):
        g=new(st,**k);g.add_init_script(SPY);g.reload();g.wait_for_timeout(200);fx(g,P(a));dest(g,d);g.evaluate('adv(60);err(3)');g.wait_for_timeout(100);return g
    up=lambda g:g.is_visible('#ra');w=lambda g,t=120:g.wait_for_timeout(t)
    def go(g,n=60,s=20,stop=True):
        for _ in range(n):
            g.evaluate(f'adv({s});err(3)');w(g,20)
            if stop and up(g):w(g,350);return True
        return up(g)
    def tog(g):g.tap('[data-ring]');w(g,350);g.tap('[data-rgt=set]');w(g,350)
    # 沒開響鈴：只有畫面
    g=ride('BL20','BL29');g.tap('[data-board]');w(g);ok('not at start',not up(g));ok('shown before stop',go(g));x=g.inner_text('#ra').replace('\\n','/');print(x);ok('says get off','下一站下車' in x and 'BL29' in x and '推估' in x,x);ok('card agrees','下一站就要下車' in live(g),live(g));ok('silent when off',g.evaluate('beeps')==0);g.screenshot(path=SHOTS+'/ring.png')
    g.tap('[data-raok]');w(g);ok('dismissed',not up(g));g.evaluate('adv(5);err(3)');w(g);ok('only once',not up(g))
    # 沒按知道了：到站就自動收起
    g=ride('BL20','BL29');g.tap('[data-board]');go(g);go(g,20,20,False);ok('closes on arrival',not up(g) and '到了' in live(g),live(g))
    # 開響鈴：先試響一次、會記住、上車後背景響鈴在播、快到站時響
    g=ride('BL20','BL29');tog(g);w(g,600);n=g.evaluate('beeps');ok('sample',n==2,n);ok('on',g.get_attribute('[data-ring]','aria-pressed')=='true' and g.evaluate("localStorage['bkk-ring']")=='1');print(g.inner_text('#tst'))
    g.screenshot(path=SHOTS+'/ring-on.png');g.tap('[data-board]');w(g,400);ok('bg playing','可鎖螢幕' in live(g),live(g));go(g);w(g,900);ok('rings once',g.evaluate('beeps') in(n,n+6),g.evaluate('beeps'));g.reload();w(g,300);ok('kept',g.evaluate("localStorage['bkk-ring']")=='1');
    if up(g):g.tap('[data-raok]')
    w(g);tog(g);ok('off again',g.evaluate("localStorage.getItem('bkk-ring')") in('',None) and g.get_attribute('[data-ring]','aria-pressed')=='false')
    # 轉車：每段各提醒一次
    g=ride('BL27','A1');g.tap('[data-board]');go(g);x=g.inner_text('#ra').replace('\\n','/');ok('transfer','下一站轉車' in x and 'BL21' in x,x);g.tap('[data-raok]');go(g,40,20,False)
    hb=g.query_selector('[data-board]')
    if hb:g.tap('[data-board]');w(g)
    ok('second leg',go(g) and '下一站下車' in g.inner_text('#ra') and 'A1' in g.inner_text('#ra'),live(g))
    # 只搭一站不跳；手動改站不跳
    g=ride('BL20','BL21');g.tap('[data-board]');w(g);ok('one stop ride',not up(g) and not go(g,8))
    g=ride('BL20','BL29');g.tap('[data-board]')
    for _ in range(8):g.tap('[data-st="1"]');w(g,30)
    ok('manual step quiet',not up(g) and '下一站' in live(g),live(g))
    # 沒有聲音功能的手機
    g=new();g.add_init_script("delete window.AudioContext;delete window.webkitAudioContext");g.reload();w(g,200);fx(g,P('BL20'));dest(g,'BL29');g.evaluate('adv(60);err(3)');w(g);tog(g);ok('no audio','沒辦法出聲' in g.inner_text('#tst'),g.inner_text('#tst'))
    # 三種語言、窄手機
    for l in('zh','en','th'):
        for wd in(320,390):
            g=ride('BL12','BL23',{'bkk-lang':l},viewport={'width':wd,'height':568});ok(f'buttons fit {l}{wd}',g.evaluate("[...document.querySelectorAll('.adj button')].every(b=>b.scrollWidth<=b.clientWidth+1)"));g.locator('[data-ring]').scroll_into_view_if_needed();g.screenshot(path=SHOTS+f'/ringb-{l}{wd}.png');g.tap('[data-board]');ok(f'overlay up {l}{wd}',go(g,150));ok(f'overlay fits {l}{wd}',g.evaluate("(()=>{const r=document.querySelector('#ra');return r.scrollWidth<=r.clientWidth&&r.scrollHeight<=r.clientHeight})()"));g.screenshot(path=SHOTS+f'/ring-{l}{wd}.png')
            if l!='zh':t=g.inner_text('#ra')+g.inner_text('.live');ok('no zh '+l,not any('\\u4e00'<=c<='\\u9fff' for c in t),t)
'''
exec(compile(head+body,'ring','exec'))
