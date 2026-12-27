import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
# 選出發時間、搜尋的別名與找不到時的出路
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')]
body='''
    SET=lambda g,iso:g.evaluate(f"(()=>{{const w=Date.parse('{iso}+07:00');adv((w-Date.now())/1000)}})()")
    def go(a,d,iso,st=None,**k):g=new(st,**k);SET(g,iso);g.reload();g.wait_for_timeout(200);fx(g,P(a));dest(g,d);return g
    def pick(g,t,n=None):
        g.tap('[data-dep]');g.wait_for_timeout(350)
        if n is not None:g.locator('[data-dn]').nth(n).tap()
        g.fill('#dpi',t);g.tap('[data-dgo]');g.wait_for_timeout(350)
    R=lambda g:g.inner_text('#res').replace('\\n','/')
    g=go('E4','BL29','2026-12-28T14:00');ok('default now','現在出發' in g.inner_text('[data-dep]'));m0=g.inner_text('.tot b');g.tap('[data-dep]');g.wait_for_timeout(400);ok('8 days',g.locator('[data-dn]').count()==8);print(g.inner_text('.dps').replace('\\n',' '));g.screenshot(path=SHOTS+'/dep-sheet.png');g.go_back();g.wait_for_timeout(300);ok('back closes',not vis(g,'sh') and vis(g,'res'))
    # 明天早上：到站時間跟著變，沒有「現在」
    pick(g,'09:00',1);x=R(g);ok('tomorrow','明天 09:00 出發' in x and '現在出發' not in x and '約 09:2' in x,x[:200]);g.evaluate('scrollTo(0,0)');g.screenshot(path=SHOTS+'/dep-route.png')
    # 尖峰班距和平常不同，要用選的時間
    pick(g,'18:00',0);a=g.inner_text('.dir');pick(g,'14:00',0) if 0 else None;ok('peak headway','每 7 分' not in a,a)
    # 過去的時間要擋；凌晨算明天
    g.tap('[data-dep]');g.wait_for_timeout(350);g.locator('[data-dn]').nth(0).tap();g.fill('#dpi','08:00');g.tap('[data-dgo]');ok('past refused',g.is_visible('#dpe') and vis(g,'sh'));g.fill('#dpi','');g.tap('[data-dgo]');ok('empty refused','先選時間' in g.inner_text('#dpe'));g.fill('#dpi','00:20');g.tap('[data-dgo]');g.wait_for_timeout(350);x=R(g);ok('after midnight','明天 00:20' in x and '可能沒有車' in x,x[:200])
    # 跨年夜、BTS 刷卡都看選的時間
    pick(g,'23:30',3);x=R(g);ok('nye picked','跨年夜' in x,x[:250])
    g=go('E4','N8','2026-12-28T14:00');pick(g,'10:00',4);ok('bts pay picked','EMV' in g.inner_text('.fare') and '寬閘門' in g.inner_text('.pay'),g.inner_text('.fare'));pick(g,'10:00',2);ok('bts pay before','EMV' not in g.inner_text('.fare'))
    # 首班車前、改回現在、時間過了自動恢復、換目的地後回首頁會清掉、不存進手機
    pick(g,'04:40',1);ok('before first','還沒開始營運' in R(g),R(g)[:200]);g.tap('[data-dep]');g.wait_for_timeout(350);g.tap('[data-dnow]');g.wait_for_timeout(350);ok('now again','現在出發' in g.inner_text('[data-dep]'))
    pick(g,'15:00',0);ok('later today','今天 15:00' in R(g));ok('not stored','15:00' not in g.evaluate('JSON.stringify(localStorage)') and not any('dep' in k for k in g.evaluate('Object.keys(localStorage)')))
    g.evaluate('adv(7200);draw()');ok('expired',"現在出發" in g.inner_text('[data-dep]'));pick(g,'20:00',1);g.tap('[data-new]');g.wait_for_timeout(200);dest(g,'BL29');ok('cleared by new search','現在出發' in g.inner_text('[data-dep]'))
    # 三種語言、窄手機放得下
    for l in('zh','en','th'):
        for w in(320,390):
            g=go('E4','N12','2026-12-28T14:00',{'bkk-lang':l},viewport={'width':w,'height':760});g.tap('[data-dep]');g.wait_for_timeout(400);ok(f'sheet fits {l}{w}',g.evaluate("(()=>{const d=document.querySelector('#sh>div');return d.scrollWidth<=d.clientWidth&&[...d.querySelectorAll('button')].every(b=>b.scrollWidth<=b.clientWidth+1)})()"));g.screenshot(path=SHOTS+f'/dep-{l}{w}.png');g.locator('[data-dn]').nth(5).tap();g.tap('[data-dgo]');g.wait_for_timeout(350);g.evaluate('scrollTo(0,0)')
            ok(f'row fits {l}{w}',g.evaluate("document.documentElement.scrollWidth<=innerWidth&&[...document.querySelectorAll('.tot,.dpb')].every(b=>b.scrollWidth<=b.clientWidth+1)"));print(g.inner_text('.tot').replace('\\n','/'));g.screenshot(path=SHOTS+f'/depr-{l}{w}.png')
            if l!='zh':t=g.inner_text('.tot');ok('no zh '+l,not any('\\u4e00'<=c<='\\u9fff' for c in t),t)
    # 搜尋
    g=new();fx(g,P('E4'));g.tap('#bto')
    for q,w in(('札都甲','恰圖恰'),('東巴士站','東部巴士站'),('北站','北部巴士站'),('中央車站','Krung Thep Aphiwat'),('大城','轉火車'),('Ayutthaya','轉火車'),('ayut','轉火車'),('清迈','轉火車'),('hua hin','轉火車'),('芭達雅','東部巴士站'),('E4','Asok'),('Hua Lamphong','BL28')):
        g.fill('#q',q);x=g.inner_text('#ls').replace('\\n','/');ok('find '+q,w in x.split('RN01')[0]+x[:160],x[:160])
    g.fill('#q','按摩');h=g.get_attribute('#ls a','href');ok('maps link','google.com/maps/search' in h and '%E6%8C%89%E6%91%A9' in h,h);g.wait_for_timeout(100);g.screenshot(path=SHOTS+'/nohit.png')
    g.fill('#q','<img src=x onerror=alert(1)>"');ok('escaped',g.locator('#ls img').count()==0)
    g.fill('#q','大城');g.wait_for_timeout(50);g.screenshot(path=SHOTS+'/out.png');g.press('#q','Enter');g.wait_for_timeout(200);ok('out route','Krung Thep Aphiwat' in g.inner_text('#bto') and g.is_visible('.dir'))
    g.tap('#bfrom');g.fill('#q','大城');ok('not as start',g.locator('#ls .row').count()==0 and g.locator('#ls a').count()==0)
'''
exec(compile(head+body,'depart','exec'))
