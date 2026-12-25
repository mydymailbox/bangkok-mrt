import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')]
body='''
    vb=lambda g:g.evaluate("document.querySelector('#tt').getAttribute('visibility')")
    tr=lambda g:g.evaluate("document.querySelector('#tt').getAttribute('transform')")
    # 沒路線，在站旁
    g=new(color_scheme='dark');fx(g,(P('BL20')[0]-.0015,P('BL20')[1]-.0005));g.tap('nav [data-v=vm]');g.wait_for_timeout(300);ok('no train w/o route',vb(g)=='hidden');g.screenshot(path=SHOTS+'/1.png');ok('theme dark',g.evaluate("document.querySelector('meta[name=theme-color]').content")!='#ff8f5e')
    g.tap('nav [data-v=vr]');g.wait_for_timeout(100);ok('theme hero',g.evaluate("document.querySelector('meta[name=theme-color]').content")==g.evaluate("getComputedStyle(document.querySelector('#hero')).getPropertyValue('--s0').trim()"))
    dest(g,'BL15');fx(g,P('BL20'));g.wait_for_timeout(200);g.evaluate('adv(30)');fx(g,M('BL20','BL19',.4));g.evaluate('adv(10)');fx(g,M('BL20','BL19',.55));g.wait_for_timeout(700)
    p=lambda:float(g.evaluate("document.querySelector('.trk').style.getPropertyValue('--p')"))
    a=p();g.evaluate('adv(8)');g.wait_for_timeout(2500);b_=p();ok('card moves between fixes',b_>a,(a,b_));g.screenshot(path=SHOTS+'/2.png')
    g.tap('nav [data-v=vm]');g.wait_for_timeout(500);ok('train shown',vb(g)=='visible');a=tr(g);g.evaluate('adv(6)');g.wait_for_timeout(1500);b_=tr(g);ok('map moves',a!=b_,a);print(a,b_);g.screenshot(path=SHOTS+'/3.png')
    # 收不到訊號時繼續前進，過站
    for _ in range(6):g.evaluate('adv(20)');g.wait_for_timeout(250)
    g.wait_for_timeout(1500);t=g.inner_text('#ml');print(t);ok('text in sync','BL18' in t or 'BL17' in t,t);g.screenshot(path=SHOTS+'/4.png')
    g.tap('#fo');g.wait_for_timeout(500);x=g.evaluate("(()=>{const r=document.querySelector('#tt').getBoundingClientRect(),m=document.querySelector('#map').getBoundingClientRect();return [r.x+r.width/2-m.x-m.width/2,r.y+r.height/2-m.y-m.height/2]})()");ok('follow centers train',abs(x[0])<25 and abs(x[1])<25,x)
    g.go_back();g.wait_for_timeout(300);ok('card back',vis(g,'live'));print(live(g)[:80])
    fx(g,P('BL15'));fx(g,P('BL15'));fx(g,P('BL15'));fx(g,P('BL15'));g.wait_for_timeout(1500);ok('arrive p=100',p()>99,p())
    # 閒置成本
    n=g.evaluate("new Promise(r=>{const t=performance.now();let c=0;const o=new PerformanceObserver(l=>c+=l.getEntries().length);try{o.observe({entryTypes:['longtask']})}catch(e){}setTimeout(()=>r(c),3000)})");ok('no long tasks',n==0,n)
    g=new(reduced_motion='reduce');fx(g,P('BL20'));dest(g,'BL15');fx(g,P('BL20'));g.tap('[data-st="1"]');g.wait_for_timeout(700);ok('reduced',float(g.evaluate("document.querySelector('.trk').style.getPropertyValue('--p')"))==20)
    # 轉車、最長路線
    g=new(viewport={'width':320,'height':640});fx(g,P('PP1'));dest(g,'E23');fx(g,P('PP1'));ok('320',g.evaluate('document.documentElement.scrollWidth')<=320);g.screenshot(path=SHOTS+'/v320.png')
'''
exec(compile(head+body,'train','exec'))
