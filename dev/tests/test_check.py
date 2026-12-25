import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
# 上車前確認月台
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')]
body='''
    noon="adv((36-(Date.now()/36e5+7)%24)%24*3600)"
    def go(a,c,**k):g=new(**k);g.evaluate(noon);fx(g,P(a));dest(g,c);return g
    def op(g,n=0):g.locator('[data-pfc]').nth(n).tap();g.wait_for_timeout(120);return[x.replace('\\n',' ') for x in g.locator('.pk').all_inner_texts()]
    R=lambda g:(g.evaluate("document.querySelector('#pkr').className"),g.inner_text('#pkr'))
    # 使用者走錯過的實例：Sam Yan 到 Lat Phrao，去程 2 號在上層，回程 1 號
    g=go('BL27','BL15');ok('floor on card','上層（B2）' in g.inner_text('.flr'),g.inner_text('.flr'));k=op(g);print(k);ok('sign','2' in g.inner_text('.sgn') and 'Tha Phra' in g.inner_text('.sgn') and 'Bang Sue' in g.inner_text('.sgn'))
    g.tap('[data-pk="0"]');g.wait_for_timeout(400);x=R(g);print(x);ok('wrong side',x[0]=='n' and 'Hua Lamphong' in x[1] and '往上走' in x[1] and '2 號月台' in x[1],x);g.screenshot(path=SHOTS+'/pk1.png')
    g.tap('[data-pk="1"]');g.wait_for_timeout(100);x=R(g);ok('right side',x[0]=='y' and 'Si Lom' in x[1],x);g.wait_for_timeout(400);g.screenshot(path=SHOTS+'/pk2.png')
    g.tap('[data-pk="x"]');x=R(g);ok('unsure',x[0]=='q' and 'ลาดพร้าว' in x[1] and '可以上車' not in x[1],x);g.go_back();g.wait_for_timeout(250);ok('back closes',not vis(g,'sh') and vis(g,'res'))
    g=go('BL15','BL27');ok('no floor',not g.query_selector('.flr'));op(g);g.tap('[data-pk="0"]');x=R(g);ok('return trip',x[0]=='y' and 'Ratchadaphisek' in x[1],x);g.tap('[data-pk="1"]');x=R(g);ok('return wrong',x[0]=='n' and '1 號月台' in x[1] and '不用出站' in x[1],x)
    # Tha Phra 有兩個方向都寫 Lak Song，要分得出來
    g=go('BL1','BL5');k=op(g);print(k);ok('BL1 three',len(k)==4 and sum('Lak Song' in x for x in k)==2,k);g.tap('[data-pk="0"]');ok('BL1 1 wrong',R(g)[0]=='n',R(g));g.tap('[data-pk="2"]');ok('BL1 3-4 right',R(g)[0]=='y',R(g))
    # 沒查證過月台號碼的車站不能出現號碼；端點站只有一個方向
    g=go('N5','CEN');k=op(g);ok('no numbers','號月台' not in g.inner_text('#sh'),k);g.tap('[data-pk="x"]');ok('no numbers 2','號月台' not in g.inner_text('#pkr'))
    g=go('BL38','BL27');ok('terminus',len(op(g))==2)
    # 每條線、每個方向都剛好一個正確答案，且下一站和路線一致
    for a,c in(('A1','A8'),('YL1','YL23'),('PP1','PP16'),('PK5','PK10'),('G1','G3'),('W1','S12'),('S12','W1'),('CEN','E4'),('BL10','BL38'),('BL1','BL31'),('PP16','PP1'),('BL15','E9')):
        g=go(a,c)
        for n in range(g.locator('[data-pfc]').count()):
            nk=len(op(g,n))-1;s=0
            for i in range(nk):g.tap(f'[data-pk="{i}"]');s+=R(g)[0]=='y'
            ok(f'{a}{c}#{n}',s==1,s);g.tap('#sh [data-x]');g.wait_for_timeout(80)
    g=go('BL27','BL15',viewport={'width':320,'height':568});op(g);g.tap('[data-pk="0"]');ok('320',g.evaluate("document.querySelector('#sh>div').scrollWidth<=innerWidth&&document.documentElement.scrollWidth<=320"));g.wait_for_timeout(400);g.screenshot(path=SHOTS+'/pk3.png')
'''
exec(compile(head+body,'check','exec'))
