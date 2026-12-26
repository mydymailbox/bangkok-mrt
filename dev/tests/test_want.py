import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
# 想去清單：愛心加入與移除、重新開啟後還在、從清單搭車過去、壞資料、不能儲存的瀏覽器、不外傳
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')].replace('8139','8141')
body='''
    W=lambda g:g.evaluate("localStorage['bkk-want']||''")
    at=lambda g,i,q='#pl':g.get_attribute(f'{q} [data-wt="{i}"]','aria-pressed')
    g=new();fx(g,P('BL22'));ok('home hidden when empty',g.inner_text('#wt')=='')
    urls=[];g.on('request',lambda r:urls.append(r.url+(r.post_data or '')))
    g.tap('nav [data-v=vs]');g.tap('#cats [data-k="想去"]');ok('empty','清單還是空的' in g.inner_text('#pl'));g.screenshot(path=SHOTS+'/want-empty.png');g.tap('[data-wbr]');ok('browse',g.locator('#pl .sc').count()>90)
    ids=[int(x) for x in g.eval_on_selector_all('#pl .sc','e=>e.slice(0,3).map(x=>x.dataset.s)')]
    # 按愛心不會打開介紹；加入的順序是後加的在前面
    for i in ids:g.tap(f'#pl [data-wt="{i}"]')
    ok('heart only',not vis(g,'sh'));ok('saved',json.loads(W(g))==[f'p{i}' for i in reversed(ids)],W(g));ok('toast','已加入' in g.inner_text('#tst'));g.evaluate('scrollTo(0,0)');g.screenshot(path=SHOTS+'/want-hearts.png')
    # 重新開啟後還在，首頁看得到
    g.wait_for_timeout(300);g.reload();g.wait_for_timeout(200);fx(g,P('BL22'));x=g.inner_text('#wt');ok('home list','想去清單' in x and '全部 3 個' in x and '站下車' in x,x);g.evaluate("document.querySelector('#wt').scrollIntoView({block:'center'})");g.screenshot(path=SHOTS+'/want-home.png')
    g.tap('[data-wall]');g.wait_for_timeout(100);ok('list',g.locator('#pl .sc').count()==3 and g.locator('#pl .wgo').count()==3 and '從 Sukhumvit 搭車約' in g.inner_text('#pl'),g.inner_text('#pl'));ok('top',g.evaluate('scrollY')==0);g.screenshot(path=SHOTS+'/want-list.png')
    # 移除後卡片先留著，可以按回來；離開再回來才不見
    i=ids[0];g.tap(f'#pl [data-wt="{i}"]');ok('removed',f'p{i}' not in json.loads(W(g)) and at(g,i)=='false' and g.locator('#pl .sc').count()==3);g.tap(f'#pl [data-wt="{i}"]');ok('undo',at(g,i)=='true' and len(json.loads(W(g)))==3)
    g.tap(f'#pl [data-wt="{i}"]');g.tap('#cats [data-k="附近"]');g.tap('#cats [data-k="想去"]');ok('gone',g.locator('#pl .sc').count()==2)
    # 介紹卡和清單同步
    i=ids[1];g.tap(f'#pl .sc[data-s="{i}"]');ok('sheet on','已加入想去清單' in g.inner_text('#sh .act'));g.screenshot(path=SHOTS+'/want-sheet.png');g.tap('#sh [data-wt]');ok('sheet off','已加入' not in g.inner_text('#sh .act') and at(g,i)=='false');g.tap('#sh [data-wt]');g.tap('#sh [data-x]')
    # 搭車過去，路線頁也有愛心
    g.tap(f'[data-wgo="{i}"]');g.wait_for_timeout(200);ok('route',vis(g,'res') and vis(g,'vr') and g.is_visible('.tot'));ok('route heart',at(g,i,'#res')=='true');g.evaluate("document.querySelector('#res .wb').scrollIntoView({block:'center'})");g.screenshot(path=SHOTS+'/want-route.png')
    ok('not sent',not[u for u in urls if 'localhost' in u and '?' in u] and not[u for u in urls if 'bkk-want' in u],urls[:5])
    # 沒定位、沒選起點：搭車過去會先問起點
    g=new({'bkk-want':'["p2"]'});g.evaluate('err(1)');g.wait_for_timeout(50);g.tap('nav [data-v=vs]');g.tap('#cats [data-k="想去"]');ok('no start','搭車到這裡' in g.inner_text('#pl .wgo'));g.tap('.wgo');ok('asks from',vis(g,'ov'))
    # 壞資料不會出錯
    for bad in('{','{"a":1}','["p2","p2","p9999","s1",5,null,"<b>"]'):
        g=new({'bkk-want':bad});fx(g,P('E4'));n=g.locator('#wt .nc').count();ok('bad data '+bad,n==(1 if 'p2' in bad else 0),n)
    # 不能儲存的瀏覽器：會說明
    c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);g=c.new_page();g.set_default_timeout(4000);g.route('**/*googleapis*',lambda r:r.abort());g.on('pageerror',lambda e:print('ERR',e));g.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new Error('no')}})");g.goto(U);g.wait_for_timeout(200)
    g.tap('nav [data-v=vs]');g.tap('#cats [data-k="全部"]');g.locator('#pl [data-wt]').nth(0).tap();ok('no storage','不允許儲存' in g.inner_text('#tst'))
    # 全部都加進去也不會慢，最窄的螢幕放得下
    for lang in('zh','en','th'):
        n=g.evaluate("document.querySelectorAll('#pl .sc').length");g=new({'bkk-want':json.dumps([f'p{i}' for i in range(n)]),'bkk-lang':lang},viewport={'width':320,'height':568});fx(g,P('BL22'));g.tap('nav [data-v=vs]');g.tap('#cats [data-k="想去"]');t=g.evaluate("(()=>{const t=performance.now();document.querySelector('#cats [data-k=\\"想去\\"]').click();return performance.now()-t})()");print('ms',round(t));ok('fast',t<1500,t);ok('fits 320 '+lang,g.evaluate('document.documentElement.scrollWidth')<=320 and g.evaluate("[...document.querySelectorAll('.wgo')].every(e=>e.scrollWidth<=e.clientWidth+1)"));g.screenshot(path=SHOTS+f'/want-320{lang}.png')
'''
exec(compile(head+body,'want','exec'))
