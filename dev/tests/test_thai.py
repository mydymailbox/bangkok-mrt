import os,subprocess
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
# 泰文版：每句都有泰文、切換會記住、畫面沒有中文、手機寬度放得下。逐頁檢查沿用 test_english.py 的同一段
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')]
en=open(ROOT+'/dev/tests/test_english.py').read();i=en.index("body='''")+5;en=eval(en[i:en.rindex("'''")+3])
def sw(s,a,b):
    assert s.count(a),a
    return s.replace(a,b)
tools=en[:en.index("    EN={")];pages=en[en.index('    # 每個畫面'):en.index('    # 首頁問候')]
for a,b in(("('黎明寺','Wat Arun')","('黎明寺','วัดอรุณ')"),("('Golden Mount','Wat Saket')","('Golden Mount','ภูเขาทอง'),('วัดแจ้ง','วัดอรุณ'),('ลาดพร้าว','Lat Phrao')"),("=='Hotel'","=='โรงแรม'"),("'wrong way' in","'ผิดทาง' in"),("SHOTS+f'/en","SHOTS+f'/th")):pages=sw(pages,a,b)
body=tools+'''
    EN={'bkk-lang':'th'};LG='document.documentElement.lang'
    r=subprocess.run(['node','dev/tests/missing_thai.js'],capture_output=True,text=True);ok('all strings have Thai',r.stdout.strip()=='true []',r.stdout+r.stderr[-300:])
    # 從中文切換、記住、再換成英文；路線要留著
    g=new();ok('no saved language',g.evaluate(LG)=='zh-Hant');fx(g,P('E4'));dest(g,'BL31');g.tap('#lng [data-lg=th]');g.wait_for_timeout(300);fx(g,P('E4'))
    ok('switch',g.evaluate(LG+"+localStorage['bkk-lang']")=='thth' and 'สนามไชย' in g.inner_text('#bto') and vis(g,'res'),g.inner_text('#ask'));ok('title','รถไฟฟ้ากรุงเทพฯ' in g.title() and g.get_attribute('link[rel=manifest]','href')=='manifest.th.webmanifest')
    g.reload();g.wait_for_timeout(200);ok('remembered',g.inner_text('#lng [aria-pressed=true]')=='ไทย');g.tap('#lng [data-lg=en]');g.wait_for_timeout(300);ok('to English',g.evaluate(LG)=='en' and 'Sanam Chai' in g.inner_text('#bto'))
    # 泰文連結：沒選過語言才生效
    g.goto(U+'?lang=th');g.wait_for_timeout(200);ok('own choice wins',g.evaluate(LG)=='en')
    g=new();g.evaluate('localStorage.clear()');g.goto(U+'?lang=th');g.wait_for_timeout(200);ok('?lang=th',g.evaluate(LG)=='th' and g.is_visible('h1'))
    # 不能儲存的瀏覽器：還是能切換
    c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);g=c.new_page();g.route('**/*googleapis*',lambda r:r.abort());g.on('pageerror',lambda e:print('ERR',e));g.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new Error('no')}})");g.goto(U);g.wait_for_timeout(200)
    g.tap('#lng [data-lg=th]');g.wait_for_timeout(300);ok('no storage th',g.evaluate(LG)=='th');g.tap('#lng [data-lg=en]');g.wait_for_timeout(300);ok('no storage en',g.evaluate(LG)=='en')
    # 結果頁：泰文站名在前、英文在下，常用車站也是泰文
    g=new({**EN,'bkk-fav':json.dumps([{'id':'a1','n':'Hotel','c':'BL22','i':'hotel'}])});fx(g,P('BL22'));dest(g,'BL28');t=g.inner_text('#res');ok('names',all(x in t for x in('สุขุมวิท','หัวลำโพง','Hua Lamphong','หลักสอง','Lak Song')),t[:300])
    # 分享文字
    g=new(EN);g.add_init_script("window.sent=[];navigator.share=async d=>{sent.push(d)}");g.reload();g.wait_for_timeout(200);fx(g,P('BL22'));dest(g,'BL28');g.tap('[data-share]');g.wait_for_timeout(100);x=g.evaluate('sent[0]');ok('share text',x['url'].endswith('?lang=th#r=BL22~BL28') and x['text'].startswith('จาก สุขุมวิท ไป หัวลำโพง ประมาณ'),x)
    for h_ in(7,12,17,22):
        g=new(EN);g.add_init_script("{const D=Date.now.bind(Date),o=Date.parse('2026-12-28T%02d:30+07:00')-D();Date.now=()=>D()+o}"%h_);g.reload();g.wait_for_timeout(200);chk(g,f'greeting {h_}');ok(f'greeting text {h_}','กรุงเทพฯ' in g.inner_text('#hi'),g.inner_text('#hi'))
'''+pages
exec(compile(head+body,'thai','exec'))
