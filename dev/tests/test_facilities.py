import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
# 車站設施：入口、換站、沒有資料時照實說、中英文都放得下
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')]
body='''
    HAN="()=>/[\\\\u3001-\\\\u303f\\\\u3400-\\\\u9fff\\\\uff00-\\\\uffef]|undefined|NaN/.test(document.querySelector('#sh').innerText)"
    CUT="()=>{const b=document.querySelector('#sh').firstElementChild;return b.scrollWidth>b.clientWidth+1||document.documentElement.scrollWidth>innerWidth}"
    T=lambda g:g.inner_text('#sh')
    def pick(g,q):
        g.tap('#sh [data-fcp]');g.fill('#q',q);g.press('#q','Enter');g.wait_for_timeout(80)
    # 首頁：還沒定位先問車站；選了就顯示
    g=new();g.evaluate('err(1)');g.tap('#fac button');ok('ask station',vis(g,'ov'));g.fill('#q','Lat Phrao');g.press('#q','Enter');g.wait_for_timeout(80);x=T(g);print(x.replace('\\\\n','/'));ok('locker exit',x.count('4 號出口')==2)
    ok('not set as destination',not vis(g,'res'))
    # 查不到的要說不確定，並指到最近確定有廁所和能寄行李的站，不能整頁空白
    pick(g,'RN02');x=T(g);ok('unknown is said','不確定' in x and '最近確定有廁所' in x and '最近可以寄行李' in x,x);ok('red lift',g.locator('#sh .fct .s2').count()==1);g.screenshot(path=SHOTS+'/fac0.png');g.tap('#sh .fr >> nth=0');g.wait_for_timeout(80);ok('nearest toilet',g.locator('#sh .fct .s2').count()>=1,T(g))
    # 有定位時直接看最近的站；
    g=new();fx(g,P('E4'));ok('home shows station','Asok' in g.inner_text('#fac') and g.locator('#fac em').count()==3);g.screenshot(path=SHOTS+'/fach.png');g.tap('#fac button');g.wait_for_timeout(80);x=T(g);ok('near',all(k in x for k in('E4','Terminal 21','自助寄物櫃')),x);ok('counter once',x.count('Terminal 21')==1);g.screenshot(path=SHOTS+'/fac.png')
    g.tap('#sh [data-x]')
    # 路線頁：目的地的按鈕，視窗裡可換到路線上其他站
    dest(g,'BL15');q='#res [data-fcs]';ok('route button','Lat Phrao' in g.inner_text(q));g.locator(q).scroll_into_view_if_needed();g.screenshot(path=SHOTS+'/facq.png');g.tap(q);g.wait_for_timeout(80);n=g.locator('.fcr button').count();ok('route stations',n>1,n);g.locator('.fcr button').first.tap();g.wait_for_timeout(80);ok('switch',g.get_attribute('.fcr button >> nth=0','aria-pressed')=='true');g.screenshot(path=SHOTS+'/facr.png')
    N=json.loads(__import__('subprocess').run(['node','-e',"process.argv[2]='index.html';console.log(require('./dev/tests/dump.js').G.length)"],capture_output=True,text=True).stdout)
    # 每一站，三種語言，最窄寬度
    for l in('zh','en','th'):
        g=new({'bkk-lang':l},viewport={'width':320,'height':700});bad=g.evaluate("([H,C,en,N])=>{const h=eval(H),c=eval(C),o=[],b=document.createElement('button');document.body.append(b);let i=0;for(;i<N;i++){b.dataset.fcs=i;document.querySelector('#sh .bd')?.remove();b.click();const t=document.querySelector('#sh .bd')?.innerText;if(!t)break;const n=t.split('\\\\n')[2];if(en?h():/undefined|NaN/.test(t))o.push(n+' text');if(c())o.push(n+' wide')}b.remove();return[i,...o]}",[HAN,CUT,l!='zh',N]);n=bad.pop(0);ok('station count',n==N,n);ok('all stations '+l,not bad,bad[:5]);g.screenshot(path=SHOTS+f'/fac{l}.png')
    b.close()
'''
exec(compile(head+body,'t','exec'))
