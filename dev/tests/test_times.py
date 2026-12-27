import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
# 以真實時間推進模擬搭車，檢查個人校正與畫面
import re
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')]
body='''
    SET=lambda g,iso:g.evaluate(f"(()=>{{const w=Date.parse('{iso}+07:00');adv((w-Date.now())/1000)}})()")
    g=new();SET(g,'2026-12-28T14:00');fx(g,P('BL20'));dest(g,'BL29');print(g.inner_text('.tot').replace('\\n','/'),'|',g.inner_text('.lt'));ok('headway',"約每 7 分一班" in g.inner_text('#res'))
    # 真實行車比估計慢 20%
    tt=g.evaluate("0");stn=['BL%d'%i for i in range(20,30)];import json as J
    SM=J.load(open(ROOT+'/dev/data/times.json'))['SM']['BL'];g.evaluate('adv(60)');fx(g,P('BL20'))
    for i in range(20,29):
        for f in(.25,.5,.75,1):g.evaluate(f'adv({SM[i-1]*60*1.2/4})');fx(g,M('BL%d'%i,'BL%d'%(i+1),f))
    cal=J.loads(g.evaluate("localStorage.getItem('bkk-cal')")or'{}');print(cal);ok('calibrated',len(cal)>=7 and all(1.1<v[0]<1.3 for v in cal.values()),cal)
    ok('arrived','到了' in live(g),live(g));g.reload();g.wait_for_timeout(200);dest(g,'BL20') if 0 else None
    g.evaluate("localStorage.removeItem('bkk-trip')");g.reload();g.wait_for_timeout(200);SET(g,'2026-12-28T23:20');fx(g,P('BL20'));dest(g,'BL29');print(g.inner_text('.tot').replace('\\n','/'),'|',g.inner_text('.late').replace('\\n','/'));g.evaluate("document.querySelector('.tot').scrollIntoView()");g.wait_for_timeout(80);g.screenshot(path=SHOTS+'/1.png')
    ok('cal note','校正' in g.inner_text('.pay'));g.tap('[data-cal]');g.wait_for_timeout(80);ok('cal cleared',g.evaluate("localStorage.getItem('bkk-cal')")in('',None) and '已用你的' not in g.inner_text('.pay'))
    SET(g,'2026-12-29T01:30');dest(g,'BL26');print(g.inner_text('.late').replace('\\n','/'));SET(g,'2026-12-29T04:40');dest(g,'BL27');print(g.inner_text('.late').replace('\\n','/'));SET(g,'2026-12-31T23:50');dest(g,'BL26');print(g.locator('.late,.lt').first.inner_text())
    # 壞的校正資料
    g=new({'bkk-cal':'{"constructor":[1,1],"BL20-BL21":["x",1],"BL21-BL22":[9,2]}'});ok('bad cal',vis(g,'home'))
'''
exec(compile(head+body,'times','exec'))
