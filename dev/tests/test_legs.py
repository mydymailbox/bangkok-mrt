import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
# 結果頁的路線色條：每一段都有線名和站數，走路有分鐘，窄螢幕和英文版都不會切字
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')]
body='''
    BAD="""()=>[...document.querySelectorAll('.strip span,.strip b')].filter(e=>{const r=e.getBoundingClientRect();return !e.innerText.trim()||r.left<0||r.right>innerWidth||e.scrollWidth>e.clientWidth+1}).map(e=>e.innerText)"""
    for lang in('zh','en','th'):
        for W in(320,390):
            for a,c in(('N12','RN02'),('BL22','BL23'),('PP1','YL15'),('MT2','G3'),('A1','RW6'),('MT2','A1'),('W1','RN10'),('BL33','BL5')):
                g=new({'bkk-lang':lang},viewport={'width':W,'height':844});fx(g,P(a));dest(g,c);n=f'{lang} {W} {a}-{c}'
                t=[x.replace('\\n',' ') for x in g.locator('.strip span').all_inner_texts()];x=g.evaluate(BAD);ok('readable '+n,t and not x,x);ok('page width '+n,g.evaluate('document.documentElement.scrollWidth')<=W)
                ok('every ride '+n,g.locator('.strip .l').count()==g.locator('.ride').count(),t);ok('share '+n,g.is_visible('[data-share]'))
                h=g.evaluate("document.querySelector('.strip').offsetHeight");print(n,h,t);g.screenshot(path=SHOTS+f'/legs-{lang}-{W}-{a}.png')
                if a=='N12'and lang=='zh':ok('names '+n,[x.split()[0] for x in g.locator('.strip .l').all_inner_texts()]==['素坤逸線','藍線','深紅線'],t)
    # 快到末班車：提醒框和分享按鈕並排，不會超出畫面；深色模式截圖
    for t in('23:00','23:40'):
        g=new(viewport={'width':390,'height':844},color_scheme='dark');g.evaluate(f"(()=>{{const w=Date.parse('2026-12-28T{t}+07:00');adv((w-Date.now())/1000)}})()");fx(g,P('N12'));dest(g,'RN02');ok('late '+t,g.locator('.sr .late').count()==1 and g.is_visible('[data-share]') and g.evaluate('document.documentElement.scrollWidth')<=390);g.screenshot(path=SHOTS+f'/legs-late-{t[:2]}{t[3:]}.png')
    g=new(viewport={'width':390,'height':844},color_scheme='dark',device_scale_factor=2);g.evaluate("adv((Date.parse('2026-12-28T11:51+07:00')-Date.now())/1000)");fx(g,P('N12'));dest(g,'RN02');g.screenshot(path=SHOTS+'/legs-dark.png')
'''
exec(compile(head+body,'t','exec'))
