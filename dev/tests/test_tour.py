import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
# 新手帶領：從第一次打開走到完成，三種語言、不同手機大小、關閉和重看
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')].replace('if(!sessionStorage.tour)','if(0)').replace('8139','8145')
body='''
    gs=lambda g:(g.wait_for_timeout(700),g.evaluate("document.querySelector('#tr').hidden?0:+document.body.dataset.tour"))[1]
    # 亮框的地方看得到、沒被帶領條擋住
    SEL={1:'#bfrom',2:'#bto',3:'.ride .dir',4:'.ride .pfc',5:'#live'}
    def step(g,n,tag):
        x=gs(g);ok(f'{tag} step {n}',x==n,x)
        r=g.evaluate("s=>{const e=document.querySelector(s),o=e.getBoundingClientRect(),t=document.querySelector('#tr').getBoundingClientRect(),n=document.querySelector('nav').getBoundingClientRect();return[o.top,o.bottom,t.top,t.bottom,n.top,t.right,innerWidth,document.documentElement.scrollWidth]}",SEL[n])
        ok(f'{tag} step {n} visible',r[0]>=0 and r[3]<=r[4] and r[5]<=r[6] and r[7]<=r[6] and (r[1]<=r[2] or r[0]<=20),r)
        ok(f'{tag} step {n} not half the screen',r[3]-r[2]<190,r);g.screenshot(path=SHOTS+f'/tour-{tag}-{n}.png')
    def walk(tag,lang=None,**k):
        g=new({'bkk-lang':lang} if lang else None,**k);step(g,1,tag);fx(g,P('BL27'));step(g,2,tag);t=g.inner_text('#tr');ok(tag+' start named',('สามย่าน' if lang=='th' else 'Sam Yan') in t,t)
        g.tap('[data-trg]');g.wait_for_timeout(400);ok(tag+' hint',g.is_visible('.trh') and not g.is_visible('#tr'));g.screenshot(path=SHOTS+f'/tour-{tag}-list.png')
        g.fill('#q','BL15');g.press('#q','Enter');step(g,3,tag);t=g.inner_text('#tr');ok(tag+' platform',' 2' in t,t)
        g.tap('[data-trg]');step(g,4,tag);g.tap('[data-trg]');g.wait_for_timeout(400);ok(tag+' check opens',vis(g,'sh') and not g.is_visible('#tr'));g.tap('#sh [data-x]');step(g,5,tag)
        g.tap('[data-trg]');ok(tag+' done',gs(g)==0 and g.evaluate("localStorage['bkk-tour']")=='1' and not g.evaluate("'tour'in document.body.dataset"));return g
    g=walk('zh');g.reload();g.wait_for_timeout(300);ok('not again',gs(g)==0)
    # 重看
    fx(g,P('BL27'));g.tap('#cto');g.wait_for_timeout(300);g.tap('#how');ok('again',gs(g)==2);ok('how hidden while on',not g.is_visible('#how'))
    g.tap('nav [data-v=vm]');ok('not on map',gs(g)==0);g.tap('nav [data-v=vr]');ok('back',gs(g)==2)
    g.tap('[data-trx]');ok('closed',gs(g)==0 and g.is_visible('#tst'));g.reload();ok('stays closed',gs(g)==0)
    walk('en','en');walk('th','th');walk('small',viewport={'width':320,'height':568});walk('small-th','th',viewport={'width':320,'height':568});walk('se',viewport={'width':375,'height':553});walk('land',viewport={'width':844,'height':390});walk('dark',color_scheme='dark')
    # 用過的人不會突然看到；重新整理後接著走；拒絕定位、人不在曼谷也走得完
    g=new({'bkk-rec':'s14'});ok('old user',gs(g)==0)
    for tag,go in (('deny',lambda g:g.evaluate('err(1)')),('far',lambda g:[fx(g,(25.03,121.56)) for _ in range(3)])):
        g=new();go(g);step(g,1,tag);g.tap('[data-trg]');g.fill('#q','BL27');g.press('#q','Enter');step(g,2,tag);g.reload();go(g);ok(tag+' resumes',gs(g)==2,gs(g));g.tap('#bto');g.fill('#q','E4');g.press('#q','Enter');ok(tag+' route',gs(g)==3);g.tap('[data-trg]');gs(g);g.tap('.pfc');g.wait_for_timeout(200);g.tap('#sh [data-x]');ok(tag+' last',gs(g)==5);g.screenshot(path=SHOTS+f'/tour-{tag}-5.png')
    # 收到分享連結的新手直接從看路線開始；不用搭車的路線不顯示
    g=new();g.evaluate("location.hash='r=BL27~BL15'");ok('shared',gs(g)==3)
    g=new();fx(g,P('BL27'));dest(g,'BL27');ok('same station',gs(g)==0)
'''
exec(compile(head+body,'tour','exec'))
