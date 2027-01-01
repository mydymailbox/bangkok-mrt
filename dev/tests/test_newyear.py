import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
# 跨年夜延長營運、付款說明
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')]
body='''
    SET=lambda g,iso:g.evaluate(f"(()=>{{const w=Date.parse('{iso}+07:00');adv((w-Date.now())/1000)}})()")
    def go(a,d,iso,st=None):g=new(st);SET(g,iso);g.reload();g.wait_for_timeout(200);fx(g,P(a));dest(g,d);return g
    L=lambda g:g.locator('.late,.lt').first.inner_text().replace('\\n','/')
    # 平常日子不受影響
    x=L(go('E4','BL29','2026-12-30T14:00'));ok('normal','23:52' in x and '跨年' not in x,x)
    x=L(go('E4','BL29','2027-01-01T10:00'));ok('next day normal','23:52' in x and '跨年' not in x,x)
    # 紅線也延長；凌晨 00:30 不能說開走了，03:00 才說
    for iso,late in(('2026-12-31T17:00',0),('2027-01-01T00:30',0),('2027-01-01T03:30',1)):
        for a,d in(('BL11','RN8'),('BL11','BL12'),('E4','N8'),('E4','BL29')):
            x=L(go(a,d,iso));ok(f'{iso} {a}-{d}',('已經開走' in x)==bool(late) and (late or '跨年夜' in x),x)
    # 機場快線沒有延長公告，照平常
    x=L(go('BL21','A1','2027-01-01T00:50'));ok('airport link normal','已經開走' in x and '機場快線' in x,x)
    # 末班車頁：BTS 公告 Siam 02:45、Khu Khot 和 Kheha 02:00
    g=go('CEN','E4','2026-12-31T22:00');g.tap('[data-new]');g.wait_for_timeout(100);g.tap('[data-qk=last]');g.wait_for_timeout(300);x=g.inner_text('#sh').replace('\\n','/');print(x);ok('siam','跨年夜' in x and x.count('02:45')==4,x);g.screenshot(path=SHOTS+'/ny-last.png')
    for c,t in(('N24','02:00'),('E23','02:00'),('S12','02:22'),('W1','02:44'),('G3','02:25')):
        g=new();SET(g,'2026-12-31T22:00');g.reload();g.wait_for_timeout(200);fx(g,P(c));g.tap('[data-qk=last]');g.wait_for_timeout(100);x=g.inner_text('#sh').replace('\\n','/');ok('last '+c,t in x,x)
    # 付款
    pay=lambda g:g.inner_text('.pay')
    x=pay(go('BL11','BL12','2026-12-28T14:00'));ok('mrt cards','JCB' in x and '簽帳金融卡' in x,x)
    ok('no qr yet','QR' not in pay(go('BL11','BL12','2026-12-28T14:00')));ok('qr tickets','QR 碼' in pay(go('BL11','BL12','2027-01-01T09:00')))
    x=pay(go('YL1','YL11','2026-12-28T14:00'));ok('yellow cards','黃線' in x and 'JCB' not in x,x)
    x=pay(go('E4','N8','2026-12-28T14:00'));ok('bts before','還不能刷' in x,x)
    g=go('E4','N8','2027-01-01T09:00');x=pay(g);ok('bts after','寬閘門' in x and '陸續增加' not in x and 'EMV' in g.inner_text('.fare'),x);g.evaluate("document.querySelector('.fare').scrollIntoView({block:'center'})");g.screenshot(path=SHOTS+'/pay27.png')
    for l in('zh','en','th'):
        g=go('E4','BL29','2026-12-31T23:00',{'bkk-lang':l});ok('width '+l,g.evaluate("[...document.querySelectorAll('.fare,.lt,.late')].every(e=>e.scrollWidth<=e.clientWidth+1)"));print(L(g),'|',g.inner_text('.fare').replace('\\n','/'));g.screenshot(path=SHOTS+f'/ny-{l}.png')
'''
exec(compile(head+body,'newyear','exec'))
