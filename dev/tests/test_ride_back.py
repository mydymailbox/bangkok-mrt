import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
# 按了「我上車了」之後離開再回來（切到別的 App，或 iPhone 把網頁關掉重開）：要接著顯示搭車畫面，不用再按一次
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')]
body='''
    HID="(()=>{let h=false;Object.defineProperty(document,'hidden',{get:()=>h,configurable:true});window.away=s=>{h=true;document.dispatchEvent(new Event('visibilitychange'));adv(s);h=false;document.dispatchEvent(new Event('visibilitychange'))}})()"
    def app(st=None):g=new(st);g.add_init_script(HID);g.reload();g.wait_for_timeout(200);return g
    on=lambda g:'推估' in live(g) and '我上車了' not in live(g)
    trip=lambda g:g.evaluate("localStorage.getItem('bkk-trip')")
    w=lambda g,t=80:g.wait_for_timeout(t)
    def ride(to='BL29',at='BL21',acc=1200):  # 起點是網頁用不準的位置自己選的
        g=app();fx(g,P(at),acc);dest(g,to);assert '我上車了' in live(g),live(g);g.tap('[data-board]');w(g);return g
    def restart(g,s):g.evaluate(f'adv({s})');g.reload();w(g,250)
    # 切到別的 App 再回來，回來時定位不準、換一個不準的位置、或完全沒有定位
    g=ride();g.evaluate('away(300)');w(g);ok('back: rough',on(g),live(g));fx(g,P('BL24'),1500);fx(g,P('BL23'),900);ok('back: other rough place',on(g) and 'Phetchaburi' in g.inner_text('#bfrom'),live(g));g.evaluate('err(3)');w(g);ok('back: no location',on(g),live(g))
    # 地鐵裡手機偶爾給「很準」但差很遠的位置，不能因此中斷
    for _ in range(3):fx(g,P('BL12'),40)
    ok('back: wrong accurate fix',on(g),live(g))
    # 真的離開了路線：連續一段時間都在別的地方，就不再說在搭車
    for _ in range(8):g.evaluate('adv(20)');fx(g,P('BL12'),20)
    ok('really elsewhere','不在這條路線上' in live(g) and not trip(g),live(g))
    # 網頁被關掉重開：同一趟、同一個上車時間
    g=ride();a=g.inner_text('[data-eta]');restart(g,300);x=live(g);ok('restart: same ride',on(g) and 'Phetchaburi' in g.inner_text('#bfrom') and 'Wat Mangkon' in g.inner_text('#bto'),x);ok('restart: moved on','BL21' not in x.split('//')[0],x);ok('restart: eta kept',g.inner_text('[data-eta]')==a,(a,g.inner_text('[data-eta]')));r=g.evaluate("document.querySelector('#live').getBoundingClientRect().top");ok('ride card in view',0<=r<500,r);g.screenshot(path=SHOTS+'/rideback.png')
    fx(g,P('BL27'),1200);ok('restart: rough fix',on(g) and 'Phetchaburi' in g.inner_text('#bfrom'),live(g))
    # 推估從原本的上車時間算，跟沒離開過一樣
    h=ride();h.evaluate('adv(300);err(3)');w(h);ok('same as never left',live(h).split('/')[1]==x.split('/')[1],(x,live(h)));restart(g,240);y=live(g);ok('second restart',on(g) and y.split('/')[1]!=x.split('/')[1],y)
    # 還在月台等車、定位很準：等 6 分鐘後車開走、收不到定位，不用再按一次
    g=app();fx(g,P('BL21'));dest(g,'BL29');
    if g.query_selector('[data-board]') is None:g.evaluate('adv(60);err(3)');w(g)
    if g.query_selector('[data-board]'):
        g.tap('[data-board]')
        for _ in range(12):g.evaluate('adv(30)');fx(g,P('BL21'))
        g.evaluate('away(200)');w(g);ok('waited on platform',on(g),live(g))
    # 途中用按鈕校正站名後離開：從校正的那一站繼續走
    g=ride();g.evaluate('adv(120);err(3)');w(g)
    while 'Lumphini' not in live(g):g.tap('[data-st="1"]')
    g.evaluate('away(300)');w(g);x=live(g);ok('corrected then away',on(g) and not any(s in x for s in('Phetchaburi','Sukhumvit','Khlong Toei')),x)
    g=ride();g.tap('[data-st="1"]');g.tap('[data-st="1"]');restart(g,30);ok('corrected then restart',on(g) and 'BL21' not in live(g).split('//')[0],live(g))
    # 早就該到了：不再顯示搭車中
    g=ride();g.evaluate('away(5400)');w(g);ok('long away: over',not on(g) and '到了' not in live(g) and not trip(g),live(g))
    g=ride();restart(g,5400);ok('long restart: over',not on(g) and '到了' not in live(g),live(g))
    # 剛到：回來看到已到站，之後就結束
    g=ride();g.evaluate('away(1500)');w(g);x=live(g);ok('just arrived','到了' in x or 'Wat Mangkon' in x,x)
    # 改路線或重新開始就清掉，重開不會跑回舊的那一趟
    g=ride();g.tap('#bfrom');g.fill('#q','BL15');g.press('#q','Enter');w(g);ok('changed start clears',not trip(g),trip(g));restart(g,60);ok('no old ride',not on(g) and 'Lat Phrao' in g.inner_text('#bfrom'),live(g))
    # 途中改目的地，之後重開仍在搭車
    g=ride();g.evaluate('adv(200);err(3)');w(g);dest(g,'BL31');w(g);x=live(g);restart(g,60);ok('changed end keeps ride',on(g) and 'Sanam Chai' in g.inner_text('#bto'),(x,live(g)))
    # 要轉車、過了尖峰時間建議路線不同，也接得回來
    g=ride('N8');k=trip(g);restart(g,200);ok('transfer route',on(g),(k,live(g)))
    # 上車時間等只存在手機
    ok('saved locally only',g.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('bkk-')).length>0"))
    b.close()
'''
exec(compile(head+body,'test_ride_back','exec'))
