import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
# 在車廂或站內開相機（地下誤差可達 2 公里）：畫不出線時不能只剩鏡頭畫面，要帶去「下一站」和「確認月台」；變準後自動開鏡頭
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')].replace('8139','8145').replace("args=['--no-sandbox']","args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream']")
body='''
    q=P('BL15');OLD=[]
    IP="Object.defineProperty(navigator,'userAgent',{get:()=>'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X)'})"
    def start(acc=2000,to='BL27',st=None,**k):
        while OLD:OLD.pop().close()
        g=new(st,**k);OLD.append(g);g.evaluate(IP);fx(g,q,acc);dest(g,to);g.tap('[data-ar]');g.wait_for_timeout(500);return g
    cam=lambda g:g.is_visible('#gv');T=lambda g:g.inner_text('#gd')
    fit="(()=>{const d=document.querySelector('#gd'),b=[...d.querySelectorAll('#gz button')];return d.scrollWidth<=innerWidth&&b.length==2&&b.every(x=>x.scrollWidth<=x.clientWidth&&x.getBoundingClientRect().bottom<=innerHeight)})()"
    g=start();ok('panel, no camera',not cam(g) and '我在車上' in T(g) and '我在車站裡' in T(g) and '收不到準確位置' in T(g),T(g));ok('useless buttons gone',not g.is_visible('[data-cam]') and not g.is_visible('[data-turn]') and 'Google' in T(g));ok('settings hint',"準確位置」" in T(g),T(g));g.screenshot(path=SHOTS+'/lost-zh.png')
    # 在車上：直接看下一站，之後定位一直很差也要維持
    g.tap('[data-onb]');g.wait_for_timeout(300);ok('on the train',not g.is_visible('#gd') and 'Ratchadaphisek' in live(g) and '上一站' in live(g) and '號月台上車' not in live(g),live(g));ok('live in view',g.evaluate("(()=>{const r=document.querySelector('#live').getBoundingClientRect();return r.top>=0&&r.top<innerHeight*.8})()"));g.screenshot(path=SHOTS+'/lost-live.png')
    a=live(g);fx(g,P('BL18'),2000);fx(g,P('BL19'),2100);ok('kept with bad fixes','上一站' in live(g) and 'Lat Phrao' in g.inner_text('#bfrom'),live(g));g.evaluate('adv(150)');g.wait_for_timeout(5300);ok('moves on by time',live(g)!=a and '上一站' in live(g),live(g))
    # 在站內：打開確認月台
    g=start();g.tap('[data-plat]');g.wait_for_timeout(300);ok('platform check',not g.is_visible('#gd') and '上車前確認月台' in g.inner_text('#sh') and 'Lak Song' in g.inner_text('#sh'),g.inner_text('#sh')[:200])
    # 變準後自動開鏡頭；又變差就關掉鏡頭、換回選項；當天收過準確定位就不再叫他去設定
    g=start();fx(g,(q[0]+.003,q[1]),10);g.wait_for_timeout(600);ok('camera opens by itself',cam(g) and not g.is_visible('#gz') and g.is_visible('[data-cam]'),T(g))
    fx(g,q,2000);g.wait_for_timeout(200);ok('back to panel',not cam(g) and g.is_visible('#gz') and not g.evaluate("!!document.querySelector('#gv').srcObject"),T(g));ok('no settings hint','準確位置」' not in T(g),T(g));fx(g,(q[0]+.003,q[1]),10);g.wait_for_timeout(600);ok('camera again',cam(g))
    g.tap('[data-cam]');g.wait_for_timeout(100);fx(g,(q[0]+.0031,q[1]),10);g.wait_for_timeout(400);ok('stays off when closed by hand',not cam(g))
    # 準的時候和以前一樣
    g=start(20);ok('good fix opens camera',cam(g) and not g.is_visible('#gz'))
    # 一直沒有定位
    g=new();OLD.append(g);g.evaluate('err(2)');g.evaluate("toStation('BL15','',true)");g.wait_for_timeout(400);g.evaluate('err(3)');g.wait_for_timeout(200);ok('no fix at all','收不到準確位置' in T(g) and g.is_visible('[data-pickto]') and 'NaN' not in T(g),T(g));g.tap('[data-pickto]');g.wait_for_timeout(200);ok('pick destination',g.is_visible('#ov') and not g.is_visible('#gd'))
    for la in('zh','en','th'):
        g=start(st={'bkk-lang':la} if la!='zh' else {},viewport={'width':320,'height':568});g.screenshot(path=SHOTS+f'/lost-{la}-s.png');ok('fits 320 '+la,g.evaluate(fit),g.evaluate("[...document.querySelectorAll('#gz button')].map(b=>b.getBoundingClientRect().bottom)"))
'''
exec(compile(head+body,'lost','exec'))
