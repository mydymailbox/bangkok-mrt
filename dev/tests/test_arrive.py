import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
# 幾點前要到（倒推出發時間）、今天有沒有開
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')]
body='''
    SET=lambda g,iso:g.evaluate(f"(()=>{{const w=Date.parse('{iso}+07:00');adv((w-Date.now())/1000)}})()")
    def go(a,d,iso,st=None,**k):g=new(st,**k);SET(g,iso);g.reload();g.wait_for_timeout(200);fx(g,P(a));dest(g,d);return g
    W=lambda g,t=350:g.wait_for_timeout(t)
    def by(g,t,n=0,b='.dpb'):
        g.tap(b);W(g);g.tap('[data-dm="1"]');W(g,80);g.locator('[data-dn]').nth(n).tap();g.fill('#dpi',t);g.tap('[data-dgo]');W(g)
    R=lambda g:g.inner_text('#res').replace('\\n','/')
    M=lambda s:int(s[:2])*60+int(s[3:5])
    def times(g):x=g.inner_text('.tot');a=re.search(r'最晚 (\\d\\d:\\d\\d) 出發',x);e=re.search(r'約 (\\d\\d:\\d\\d) 到站',x);return(M(a[1]),M(e[1])) if a and e else (x,)
    import re
    # 機場：路線頁有按鈕，倒推的時間到得了、又不會早太多
    g=go('E4','A1','2026-12-28T10:00');ok('fly button','趕飛機' in R(g));g.evaluate('scrollTo(0,0)');g.screenshot(path=SHOTS+'/arr-fly.png');g.tap('.fly');W(g);ok('opens arrive','幾點前要到站' in g.inner_text('#sh') and '3 小時' in g.inner_text('#sh'));g.screenshot(path=SHOTS+'/arr-sheet.png')
    g.fill('#dpi','15:00');g.tap('[data-dgo]');W(g);t=times(g);ok('back timed',len(t)==2 and 0<=900-t[1]<=20,t);ok('note','15:00 前到站' in R(g) and '趕飛機' not in R(g));g.evaluate('scrollTo(0,0)');g.screenshot(path=SHOTS+'/arr-route.png');print(g.inner_text('.tot').replace('\\n','/'))
    # 再打開會記得、換目的地會重算、改回現在
    g.tap('.dpb');W(g);ok('remembers',g.input_value('#dpi')=='15:00' and g.get_attribute('[data-dm="1"]','aria-pressed')=='true');g.tap('[data-dnow]');W(g);ok('now','現在出發' in R(g) and '前到站' not in R(g))
    g=go('E4','BL29','2026-12-28T10:00');ok('no fly',not g.locator('.fly').count());by(g,'14:00');t=times(g);ok('normal',len(t)==2 and 0<=840-t[1]<=15,t);g.tap('#swap');W(g);t=times(g);ok('swap recalcs',len(t)==2 and 0<=840-t[1]<=15,t)
    ok('not stored','14:00' not in g.evaluate('JSON.stringify(localStorage)'))
    # 來不及、已經過了、明天
    by(g,'10:05');ok('too late','來不及' in g.inner_text('#dpe') and vis(g,'sh'),g.inner_text('#dpe'));g.fill('#dpi','09:00');g.tap('[data-dgo]');ok('past','已經過了' in g.inner_text('#dpe'));g.locator('[data-dn]').nth(1).tap();g.tap('[data-dgo]');W(g);ok('tomorrow','明天最晚 08:' in R(g),R(g)[:150])
    # 首班車前、末班車附近
    by(g,'05:30',1);ok('before first','還沒開始營運' in R(g),R(g)[:200]);by(g,'23:50',1);ok('late evening','最晚' in g.inner_text('.dpb') and len(times(g))==2,R(g)[:200])
    # 倒推的時間過了：提醒並改成現在
    by(g,'11:00',0);ok('set','最晚 10:' in R(g));g.evaluate('adv(7200);draw()');ok('expired','現在出發' in R(g) and '改成現在出發' in g.inner_text('#tst'),g.inner_text('#tst'))
    # 換回選出發時間
    by(g,'18:00',0);g.tap('.dpb');W(g);g.tap('[data-dm="0"]');W(g,80);g.fill('#dpi','17:00');g.tap('[data-dgo]');W(g);ok('leave mode','17:00 出發' in R(g) and '最晚 17' not in g.inner_text('.dpb') and '前到站' not in R(g))
    # 今天有沒有開
    def place(g,q):g.tap('#bto');g.fill('#q',q);g.press('#q','Enter');W(g,250)
    for iso,q,w in(('2026-12-29T10:00','恰圖恰週末市集',1),('2027-01-02T10:00','恰圖恰週末市集',0),('2026-12-28T10:00','暹羅博物館',1),('2026-12-29T10:00','暹羅博物館',0),('2026-12-29T10:00','曼谷國家博物館',1),('2026-12-30T10:00','曼谷國家博物館',0),('2026-12-30T10:00','Dib',1),('2026-12-29T10:00','詩里拉',1),('2027-01-02T10:00','兒童探索',1),('2027-01-05T10:00','兒童探索',0),('2026-12-28T10:00','臥佛寺',0)):
        g=new();SET(g,iso);g.reload();W(g,200);fx(g,P('E4'));place(g,q);x=R(g);ok(f'open? {q} {iso[:10]}',('今天可能沒開' in x.split('站附近景點')[0])==bool(w),x[:260])
        if q[0]=='恰' and w:
            g.evaluate('scrollTo(0,0)');g.screenshot(path=SHOTS+'/open-closed.png');g.tap('.dpb');W(g);g.locator('[data-dn]').nth(4).tap();g.fill('#dpi','10:00');g.tap('[data-dgo]');W(g);ok('saturday fine','沒開' not in R(g).split('站附近景點')[0],R(g)[:200]);g.tap('.dpb');W(g);g.locator('[data-dn]').nth(1).tap();g.tap('[data-dgo]');W(g);ok('tomorrow closed','明天可能沒開' in R(g))
    # 清單和介紹也看得到；編號要對得上
    g=new();SET(g,'2026-12-28T10:00');g.reload();W(g,200);fx(g,P('BL31'));g.tap('nav [data-v=vs]');W(g);x=g.inner_text('body');ok('list tag','今天可能沒開' in x);g.screenshot(path=SHOTS+'/open-list.png')
    h=open('index.html').read()
    # 三種語言、窄手機
    for l in('zh','en','th'):
        for w in(320,390):
            g=go('E4','A1','2026-12-28T10:00',{'bkk-lang':l},viewport={'width':w,'height':760});fit=lambda s:g.evaluate(f"document.documentElement.scrollWidth<=innerWidth&&[...document.querySelectorAll('{s}')].every(b=>b.scrollWidth<=b.clientWidth+1)")
            ok(f'fly fits {l}{w}',fit('.fly,.tot'));g.tap('.fly');W(g);ok(f'sheet fits {l}{w}',fit('#sh>div,#sh button'));g.screenshot(path=SHOTS+f'/arr-{l}{w}.png');z=g.inner_text('#sh');g.fill('#dpi','15:00');g.tap('[data-dgo]');W(g);g.evaluate('scrollTo(0,0)');ok(f'route fits {l}{w}',fit('.tot,.dpb'));by(g,'15:00',5);g.evaluate('scrollTo(0,0)');ok(f'later day fits {l}{w}',fit('.tot,.dpb'),g.inner_text('.dpb'));z+=g.inner_text('.tot')+g.inner_text('.lt');g.screenshot(path=SHOTS+f'/arrr-{l}{w}.png');place(g,'Museum Siam');z+=g.inner_text('.late');g.screenshot(path=SHOTS+f'/openr-{l}{w}.png');print(z.replace('\\n','/')[-330:])
            if l!='zh':ok('no zh '+l,not any('\\u4e00'<=c<='\\u9fff' for c in z),z)
'''
exec(compile(head+body,'arrive','exec'))
