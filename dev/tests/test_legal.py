import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
# 著作權與隱私：頁尾打得開、三種語言放得下、可以取消同意、連到的網域在 PRIVACY.md 都有寫
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')]
body='''
    import re
    pv=open('PRIVACY.md').read();NAME={'mydymailbox.github.io':'GitHub Pages','github.com':'GitHub','www.google.com':'Google 地圖','fonts.googleapis.com':'Google Fonts','fonts.gstatic.com':'Google Fonts','commons.wikimedia.org':'Wikimedia','thumb.wikimedia.org':'Wikimedia','routing.openstreetmap.de':'FOSSGIS','www.w3.org':''}
    H=set(re.findall(r'https?://([a-zA-Z0-9.-]+)',open('index.html').read()));bad=[x for x in H if x not in NAME or NAME[x] not in pv];ok('hosts in PRIVACY.md',not bad,bad)
    for l in('zh','en','th'):
        for w in(320,390):
            g=new({'bkk-lang':l,'bkk-osm':'1'},viewport={'width':w,'height':700});g.locator('#lg').scroll_into_view_if_needed();g.wait_for_timeout(100);g.screenshot(path=SHOTS+f'/legal-foot-{l}{w}.png');g.tap('#lg');g.wait_for_timeout(500);t=g.inner_text('#sh')
            ok(f'{l}{w} text',all(k in t for k in('mydymailbox','OpenStreetMap','GitHub','Google','Wikimedia')) and not re.search('undefined|NaN',t));ok(f'{l}{w} translated',l=='zh' or not re.search('[\\u3400-\\u9fff]',t))
            ok(f'{l}{w} fits',g.evaluate("(()=>{const b=document.querySelector('#sh').firstElementChild;return b.scrollWidth<=b.clientWidth+1&&document.documentElement.scrollWidth<=innerWidth})()"))
            ok(f'{l}{w} links',g.locator('#sh a[href$="/PRIVACY.md"]').count()==1 and g.locator('#sh a[href$="/LICENSE"]').count()==1);g.screenshot(path=SHOTS+f'/legal-{l}{w}.png')
    g.tap('[data-osmx]');ok('withdrawn',g.evaluate("localStorage['bkk-osm']")!='1' and g.locator('[data-osmx]').count()==0)
    g.tap('#sh [data-x]');ok('closed',not vis(g,'sh'));g.tap('#lg');ok('no button without consent',g.locator('[data-osmx]').count()==0)
    b.close()
'''
exec(compile(head+body,'legal','exec'))
