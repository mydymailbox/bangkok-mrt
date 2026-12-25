import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
# 分享路線、紀念車票
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')]
body='''
    import re
    SH="window.sent=[];navigator.share=async d=>{sent.push({text:d.text,url:d.url,files:(d.files||[]).map(f=>[f.name,f.type,f.size])})};navigator.canShare=()=>true;"
    def mk(st=None,sh=True):
        g=new(st);g.add_init_script(SH if sh else "Object.defineProperty(navigator,'share',{value:undefined});Object.defineProperty(navigator,'canShare',{value:undefined})");g.reload();g.wait_for_timeout(200);return g
    reqs=[]
    # 分享：連結不含常用車站的名稱與位置
    fav={'bkk-fav':json.dumps([{'id':'a1','n':'秘密酒店','i':'hotel','c':'BL28','la':13.7395,'lo':100.514}],ensure_ascii=False)}
    g=mk(fav);fx(g,P('BL22'));g.tap('[data-qk=hotel]');g.wait_for_timeout(100);g.tap('[data-share]');g.wait_for_timeout(100);x=g.evaluate('sent[0]');print(x);ok('share url',x['url'].endswith('#r=BL22~BL28'),x);ok('no private','秘密' not in str(x) and '13.7' not in str(x),x)
    g=mk();fx(g,P('E4'));dest(g,'大皇宮、玉佛寺');g.tap('[data-share]');g.wait_for_timeout(100);u=g.evaluate('sent[0].url');ok('spot',u.endswith('~p0'),u)
    # 打開連結：同一條路線，定位不會改掉起點，也不會蓋掉自己存的目的地
    c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);g=c.new_page();g.on('pageerror',lambda e:print('ERR',e));g.route('**/*googleapis*',lambda r:r.abort());g.route('**/*wikimedia*/**',lambda r:r.abort());g.add_init_script(MOCK);g.add_init_script("localStorage.getItem('bkk-to')||localStorage.setItem('bkk-to','s3')")
    g.goto(U+'#r='+u.split('#r=')[1]);g.wait_for_timeout(200);fx(g,P('N8'));ok('opened','Asok' in g.inner_text('#bfrom') and '大皇宮' in g.inner_text('#bto') and vis(g,'res'),g.inner_text('#ask'));ok('hash gone','#' not in g.url,g.url);ok('kept own',g.evaluate("localStorage.getItem('bkk-to')")=='s3');ok('note',g.is_visible('.shr'))
    g.tap('.shr button');fx(g,P('N8'));ok('from mine','Mo Chit' in g.inner_text('#bfrom') and not g.query_selector('.shr'),g.inner_text('#bfrom'))
    g.evaluate("location.hash='#r=A1~E4'");g.wait_for_timeout(200);ok('hashchange','Suvarnabhumi' in g.inner_text('#bfrom') and 'Asok' in g.inner_text('#bto'),g.inner_text('#ask'))
    for n,bad in enumerate(('constructor~E4','E4~p99999','E4~__proto','ZZ9~E4','<b>~E4')):
        g.goto(U+f'?n={n}#r='+bad);g.wait_for_timeout(120);ok('bad '+bad,not g.query_selector('.shr'))
    # 沒有分享功能的瀏覽器：複製或顯示連結
    g=mk(sh=False);fx(g,P('E4'));dest(g,'BL31');g.tap('[data-share]');g.wait_for_timeout(200);ok('fallback',g.is_visible('#tst') or '#r=' in g.inner_text('#sh'))
    # 車票
    g=mk();g.on('request',lambda q:reqs.append(q.url));fx(g,P('E4'));dest(g,'大皇宮、玉佛寺');reqs.clear();g.tap('.act [data-tk]');g.wait_for_selector('#tki img',timeout=8000);g.wait_for_timeout(200);g.screenshot(path=SHOTS+'/tk.png')
    ok('size',g.evaluate("(()=>{const i=document.querySelector('#tki img');return [i.naturalWidth,i.naturalHeight].join()})()")=='1080,1620');t=json.loads(g.evaluate("localStorage['bkk-tix']"));print(t);ok('stored',len(t)==1 and t[0]['a']=='BL22' and t[0]['b']=='BL31')
    # 除了頁面本來就會載入的照片，只會抓字型，而且字型用字和搭哪一段無關
    css=lambda:[q for q in reqs if 'LXGW' in q];ext=[q for q in reqs if not q.startswith(('http://localhost','data:','blob:')) and 'wikimedia.org/' not in q];one=css();ok('only fonts',all('fonts.g' in q for q in ext),ext)
    h=mk();h.on('request',lambda q:reqs.append(q.url));fx(h,P('A1'));dest(h,'N8');reqs.clear();h.tap('.act [data-tk]');h.wait_for_selector('#tki img',timeout=8000);ok('font request same',one==css() and len(one)==1,len(one))
    g.tap('[data-tks]');g.wait_for_timeout(100);ok('share file',g.evaluate('sent.slice(-1)[0].files[0][1]')=='image/png');g.tap('#sh [data-x]');g.wait_for_timeout(100);g.tap('.act [data-tk]');g.wait_for_timeout(200);ok('no duplicate',len(json.loads(g.evaluate("localStorage['bkk-tix']")))==1);g.tap('#sh [data-x]')
    g.tap('.act [data-new]');g.wait_for_timeout(100);ok('home list','素坤逸到山南猜' in g.inner_text('#tkl'),g.inner_text('#tkl'));g.reload();g.wait_for_timeout(200);g.tap('[data-tko]');g.wait_for_selector('#tki img',timeout=8000);g.tap('[data-tkd]');g.tap('[data-tkd]');g.wait_for_timeout(100);ok('deleted',g.evaluate("localStorage['bkk-tix']")=='[]' and not vis(g,'sh') and g.inner_text('#tkl')=='')
    # 到站後狀態卡上會出現
    g=mk();fx(g,P('BL22'));dest(g,'BL24')
    for k in range(2):g.tap('[data-st="1"]');g.wait_for_timeout(60)
    g.evaluate('adv(60)');g=mk();fx(g,P('BL22'));dest(g,'BL24');g.evaluate('adv(60)')
    for a_,b_ in(('BL22','BL23'),('BL23','BL24')):
        for f in(.3,.6,1):g.evaluate('adv(40)');fx(g,M(a_,b_,f))
    ok('arrive ticket','到了' in live(g) and '紀念車票' in live(g),live(g))
    # 壞資料
    g=new({'bkk-tix':'[{"id":"<x>","d":"1"},null,{"id":"a","d":"2026-12-25","t":"pm","a":"constructor","b":"E4","r":[["SK",2]]},{"id":"b","d":"2026-12-25","t":"pm","a":"E1","b":"E4","r":[["SK",3]],"p":"constructor"}]'});ok('bad tix',len(g.locator('[data-tko]').all())==1)
    g=new(viewport={'width':320,'height':640});fx(g,P('E4'));dest(g,'BL31');ok('320',g.evaluate('document.documentElement.scrollWidth')<=320)
'''
exec(compile(head+body,'share','exec'))
