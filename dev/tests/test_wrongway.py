import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
# 指路不能指錯：目標不能是 250 公尺外的反方向（入口資料只有一個，而且位置不對）
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')].replace("args=['--no-sandbox']","args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream']")
body='''
    import re
    ORI="window.ori=(al,be,w,ca=10)=>{const e=new Event('deviceorientation');Object.assign(e,{alpha:al,beta:be,gamma:0,absolute:false,webkitCompassHeading:w,webkitCompassAccuracy:ca});dispatchEvent(e)}"
    T=lambda g:(g.inner_text('#ga'),g.inner_text('#gb'),g.inner_text('#gn'),g.inner_text('#gs'))
    hid=lambda g:g.evaluate("getComputedStyle(document.querySelector('#gw')).opacity")=='0'
    # 畫面在下一次重繪才更新，電腦忙的時候固定等 100 毫秒不夠
    painted=lambda g:g.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>setTimeout(r,50))))')
    # iPhone：alpha 的零點是隨意的（這裡差 77 度），heading 是真正朝向
    def face(g,hd,be=20,ca=10,n=30,off=77):g.evaluate(ORI);g.evaluate(f"for(let i=0;i<{n};i++)ori(({off}-{hd}+720)%360,{be},{hd},{ca})");painted(g)
    OLD=[]
    def start(c,q,acc=10,d='A8'):
        while OLD:OLD.pop().close() # 每頁都開著鏡頭，不關會拖慢整台電腦
        g=new();OLD.append(g);fx(g,P(c),10);dest(g,d if c!='A8' else 'E4');fx(g,q,acc);g.evaluate("(()=>{const b=document.querySelector('[data-ar]');b.dataset.ar='%s';b.click()})()"%c);g.wait_for_timeout(500);return g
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
    g=start('N8',far);face(g,20);g.evaluate("for(let i=0;i<80;i++)ori(57,20,i%2?20:120)");painted(g);ok('jumping',hid(g) and '干擾' in T(g)[2],T(g))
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
    # 5. 在商場裡（誤差 2000 公尺）：不說距離、不說到了、不說最近的入口，定位變準後自動出現
    w=P('N9')
    for dy in(.0009,.0001):
        g=start('N9',(w[0]+dy,w[1]),2000,'N24');face(g,180,80);t=T(g);ok(f'mall {dy}',not g.is_visible('#gw') and '鏡頭還沒開' in t[0] and 'BTS' in t[2] and '公尺' not in t[1] and '到戶外' in t[1] and '最近的入口' not in t[3],t)
    ok('hint is iPhone only','準確位置' not in t[2],t)
    # iPhone 才提示「準確位置」；三種語言在最小的螢幕都要放得下
    IP="Object.defineProperty(navigator,'userAgent',{get:()=>'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X)'})"
    for lang,word in(('zh','準確位置'),('en','Precise Location'),('th','ตำแหน่งที่ตั้งจริง')):
        i=new({} if lang=='zh' else {'bkk-lang':lang});i.evaluate(IP);fx(i,(w[0]+.0009,w[1]),2000);dest(i,'N24');i.evaluate("(()=>{const b=document.querySelector('[data-ar]');b.dataset.ar='N9';b.click()})()");i.wait_for_timeout(500);ok('hint '+lang,word in T(i)[2] and 'BTS' in T(i)[2] and 'Safari' in T(i)[2],T(i))
        i.screenshot(path=SHOTS+f'/ww-{lang}.png')
        i.set_viewport_size({'width':320,'height':568});i.wait_for_timeout(150);i.screenshot(path=SHOTS+f'/ww-{lang}-s.png')
        ok('fits 320 '+lang,i.evaluate("(()=>{const f=document.querySelector('#ga').getBoundingClientRect(),h=document.querySelector('.gh').getBoundingClientRect(),x=document.querySelector('#gx').getBoundingClientRect();const d=document.querySelector('#gd');return (x.bottom<=innerHeight+1||d.scrollHeight>d.clientHeight&&getComputedStyle(d).overflowY=='auto')&&f.top>=h.bottom&&d.scrollWidth<=innerWidth})()"));i.close()
    # 定位不準時按「顯示路口轉彎」：不能用錯的起點查路線，變準後才查
    hits=[];g.route('**/routing.openstreetmap.de/**',lambda r:(hits.append(1),r.abort()));g.evaluate("localStorage.setItem('bkk-osm','1');document.querySelector('[data-turn]').click()");g.wait_for_timeout(200);ok('no route from bad fix',not hits and '自動查路線' in T(g)[2],T(g))
    fx(g,(w[0]+.0015,w[1]),10);g.wait_for_timeout(300);ok('route once accurate',len(hits)==1,hits)
    g=start('N9',(w[0]+.0009,w[1]),2000,'N24');fx(g,(w[0]+.0025,w[1]),10);face(g,180);face(g,180,80);t=T(g);ok('comes back by itself',not hid(g) and ('往前' in t[0] or '稍微' in t[0]) and '公尺' in t[1] and '最近的入口' in t[3],t)
    ok('line drawn',g.evaluate("document.querySelector('#gd').classList.contains('ar')"),t)
'''
exec(compile(head+body,'wrongway','exec'))
