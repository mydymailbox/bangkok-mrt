import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
# 指路不能指錯：使用者在 Mo Chit 車站旁邊，卻被叫往 250 公尺外的反方向走（入口資料只有一個，而且位置不對）
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')].replace("args=['--no-sandbox']","args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream']")
body='''
    import re
    ORI="window.ori=(al,be,w,ca=10)=>{const e=new Event('deviceorientation');Object.assign(e,{alpha:al,beta:be,gamma:0,absolute:false,webkitCompassHeading:w,webkitCompassAccuracy:ca});dispatchEvent(e)}"
    T=lambda g:(g.inner_text('#ga'),g.inner_text('#gb'),g.inner_text('#gn'),g.inner_text('#gs'))
    hid=lambda g:g.evaluate("getComputedStyle(document.querySelector('#gw')).opacity")=='0'
    # iPhone：alpha 的零點是隨意的（這裡差 77 度），heading 是真正朝向
    def face(g,hd,be=20,ca=10,n=30,off=77):g.evaluate(ORI);g.evaluate(f"for(let i=0;i<{n};i++)ori(({off}-{hd}+720)%360,{be},{hd},{ca})");g.wait_for_timeout(100)
    def start(c,q,acc=10,d='A8'):
        g=new();fx(g,P(c),10);dest(g,d if c!='A8' else 'E4');fx(g,q,acc);g.evaluate("(()=>{const b=document.querySelector('[data-ar]');b.dataset.ar='%s';b.click()})()"%c);g.wait_for_timeout(500);return g
    met=lambda t:int(re.search(r'([0-9]+) 公尺',t).group(1)) if '公尺' in t else 0
    q=P('N8')
    # 1. Mo Chit 四周：不管站在哪一側，目標都不能比車站本身還遠
    for dy,dx in((0,0),(-.0005,-.0004),(.0006,.0004),(0,.0006),(0,-.0006),(-.001,-.0006),(.0025,.0012),(-.003,-.0012)):
        g=start('N8',(q[0]+dy,q[1]+dx));t=T(g);far=((dy*111200)**2+(dx*108000)**2)**.5;ok(f'Mo Chit {dy},{dx}',met(t[1])<=far+15,(t,far))
    # 站在車站南邊 200 公尺、面向車站（約正北偏東）：先平放校準，再直立開鏡頭，要說往前
    g=start('N8',(q[0]-.0025,q[1]-.0008));face(g,20);face(g,20,80);t=T(g);print(t);ok('faces station','往前' in t[0] or '稍微' in t[0],t);ok('arrow on',not hid(g))
    face(g,200,80);ok('back to it','後面' in T(g)[0],T(g));face(g,290,80);ok('right','右邊' in T(g)[0],T(g));ok('says turn','慢慢轉身' in T(g)[2],T(g));g.screenshot(path=SHOTS+'/ww1.png')
    # 走動後換成比較近的入口
    a=T(g)[1];fx(g,(q[0]+.0012,q[1]+.0012),10);ok('re-aim',met(T(g)[1])<120,T(g))
    # 2. 入口資料不齊的車站：靠近時不給箭頭，也不說「最近的入口」
    for c in('BL21','BL26','A6','YL11','RN1','PK14'):
        q2=P(c);g=start(c,(q2[0]+.0004,q2[1]+.0002));face(g,90);t=T(g);ok('no arrow '+c,'車站就在附近' in t[0] and hid(g) and '最近的入口' not in t[3],t)
    # 3. 羅盤靠不住：沒校準、誤差大、讀數亂跳、和走路方向相反
    far=(q[0]-.0045,q[1]-.0015)
    g=start('N8',far);face(g,20,80);ok('uncalibrated',hid(g) and '放平' in T(g)[2] and '後面' not in T(g)[0],T(g));face(g,20);ok('calibrated',not hid(g),T(g))
    face(g,20,20,45);ok('bad accuracy',hid(g) and '干擾' in T(g)[2],T(g));g.screenshot(path=SHOTS+'/ww2.png');face(g,20);ok('recovers',not hid(g),T(g))
    g=start('N8',far);face(g,20);g.evaluate("for(let i=0;i<80;i++)ori(57,20,i%2?20:120)");g.wait_for_timeout(100);ok('jumping',hid(g) and '干擾' in T(g)[2],T(g))
    WALK=lambda g,la,lo,h:(g.evaluate(f"Object.values(cbs).forEach(c=>c[0]({{coords:{{latitude:{la},longitude:{lo},accuracy:10,speed:1.3,heading:{h}}},timestamp:Date.now()}}))"),g.wait_for_timeout(30))
    g=start('N8',far);face(g,200);ok('reversed compass','後面' in T(g)[0],T(g))
    for k in range(4):WALK(g,far[0]+.0001*k,far[1]+.00003*k,18)
    ok('walking wins','往前' in T(g)[0] and '干擾' in T(g)[2],T(g));fx(g,(far[0]+.0005,far[1]),10);ok('then no arrow',hid(g),T(g))
    g=start('N8',far);face(g,20)
    for k in range(4):WALK(g,far[0]+.0001*k,far[1]+.00003*k,18)
    ok('agreeing compass kept',not hid(g) and '干擾' not in T(g)[2],T(g))
    # 直立太久沒放平：陀螺儀會偏，要重新校準
    face(g,20,80);g.evaluate('adv(250)');fx(g,far,10);face(g,20,80);ok('stale calibration',hid(g) and '放平' in T(g)[2],T(g))
    # 4. 定位比剩下的距離還不準：不給方向
    g=start('N8',(q[0]-.0018,q[1]-.0008),90);face(g,20);t=T(g);ok('vague',hid(g) and '先看現場牌子' in t[0] and '方走' not in t[0],t)
'''
exec(compile(head+body,'wrongway','exec'))
