import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')]
body='''
    for a,c in(('BL22','BL15'),('BL12','BL15'),('BL15','BL29'),('BL1','BL5'),('BL1','BL31'),('BL30','BL37'),('CEN','E4'),('N5','CEN'),('PK5','PK10')):
        g=new();fx(g,P(a));dest(g,c);print(a,c,'|',[x.replace('\\n',' ') for x in g.locator('.dir').all_inner_texts()],[x.replace('\\n',' ') for x in g.locator('.opp').all_inner_texts()],[x for x in g.locator('.chk').all_inner_texts()])
    g=new(viewport={'width':320,'height':844});fx(g,P('BL22'));dest(g,'BL15');ok('320',g.evaluate('document.documentElement.scrollWidth')<=320)
    g=new();fx(g,P('BL22'));dest(g,'BL15');fx(g,P('BL22'));print(live(g));g.evaluate("scrollTo(0,document.querySelector('.tot').offsetTop-10)");g.wait_for_timeout(80);g.screenshot(path=SHOTS+'/1.png')
    g.evaluate('adv(60)');fx(g,M('BL22','BL23',.5));fx(g,M('BL22','BL23',.55));x=live(g);ok('wrong way',"搭錯方向" in x,x);print(x);g.evaluate('scrollTo(0,0)');g.wait_for_timeout(80);g.screenshot(path=SHOTS+'/2.png')
    g.evaluate('adv(200)');fx(g,P('BL22'));fx(g,M('BL22','BL21',.6));fx(g,M('BL22','BL21',.7));ok('recovered','搭錯' not in live(g) and 'BL21' in live(g),live(g))
    # 走路去車站（還沒到站）不誤報
    g=new();fx(g,M('BL22','BL23',.6));dest(g,'BL15');fx(g,M('BL22','BL23',.55));ok('no false','搭錯' not in live(g),live(g))
    # 全部路線正確方向都不誤報
    n=0
    for a,c in(('BL10','BL38'),('BL1','BL31'),('BL29','BL3'),('N24','E23'),('W1','S12'),('A1','A8'),('YL1','YL23'),('BL15','E9'),('PP1','BL22')):
        g=new();g.evaluate('adv((36-(Date.now()/36e5+7)%24)%24*3600)');fx(g,P(a));dest(g,c)  # 撥到曼谷中午，深夜會因末班車改走別條路
        path=g.evaluate("0");R=json.loads(__import__('subprocess').run(['node','-e',"process.argv[2]='index.html';const m=require('./dev/tests/dump.js');const r=m.route(m.GI['%s'],m.GI['%s'],3);console.log(JSON.stringify(r.legs.filter(l=>l.ride).map(l=>l.stops)))"%(a,c)],capture_output=True,text=True).stdout)
        for leg in R:
            for u,v in zip(leg,leg[1:]):
                for t in(0,.3,.6,.9):g.evaluate('adv(35)');fx(g,M(u,v,t),30);n+='搭錯' in live(g)
        ok(a+c,'到了' in live(g) or n==0,live(g))
    ok('no false on rides',n==0,n)
'''
exec(compile(head+body,'platforms','exec'))
