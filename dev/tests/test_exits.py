import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
# 下車後從幾號出口出去
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')]
body='''
    import re
    noon="adv((36-(Date.now()/36e5+7)%24)%24*3600)"
    h=open(ROOT+'/index.html').read()
    # 資料表：景點編號、車站代號都存在，且名稱沒有對錯
    q="""process.argv[2]='index.html';const m=require('./dev/tests/dump.js'),h=require('fs').readFileSync('index.html','utf8'),a=h.indexOf('const XT='),s=h.slice(a,h.indexOf('// 出口編號在 EN',a)).trim().replace(/,$/,'');console.log(JSON.stringify({...new Function(s+';return{XT,XF}')(),P:m.P.map(p=>[p.zh,p.note||''])}))"""
    J=json.loads(__import__('subprocess').run(['node','-e',q],capture_output=True,text=True).stdout);XT=J['XT'];XF=J['XF'];N=J['P']
    ok('stations exist',all(c in S for v in XT.values() for c in v));ok('format',all(re.fullmatch(r'(W|\\d[AB]?(/\\d[AB]?)*)(\\|[^|]+\\|[^|]+\\|[^|]+)?',x) for v in XT.values() for x in v.values()))
    for i,n in((0,'大皇宮'),(4,'龍蓮寺'),(16,'恰圖恰週末'),(24,'花市'),(42,'Samyan'),(49,'王權'),(62,'詩麗吉國際'),(84,'帕希瑪哈泰'),(99,'Seacon Bangkae'),(121,'蘇帕甲'),(137,'空軍'),(150,'Rama 9'),(151,'ICONSIAM'),(154,'Samyan'),(160,'One Bangkok'),(173,'ICONSIAM'),(218,'CentralWorld'),(223,'Ladprao'),(235,'Rama 9'),(236,'Rama 9'),(237,'Terminal 21'),(252,'Ladprao')):ok(f'index {i}',n in N[i][0],N[i][0])
    # 介紹裡手寫的出口要和資料表一致
    for i,(n,t) in enumerate(N):
        m=re.match(r'(\\d) 號出口',t)
        if m:ok('note agrees '+n,m[1] in XT[str(i)].values(),(t,XT.get(str(i))))
    fr=lambda c:'BL15' if c!='BL15' else 'BL22'
    def go(a,q,st=None,**k):
        g=new(st,**k);g.evaluate(noon);g.goto(U+f'?n={abs(hash(q))}#r={a}~{q}');g.wait_for_timeout(150);return g
    xo=lambda g:g.inner_text('.xo') if g.query_selector('.xo') else ''
    g=go('BL15','p0');ok('Grand Palace',('從 1 號出口出去' in xo(g)),xo(g));g.locator('.xo').scroll_into_view_if_needed();g.screenshot(path=SHOTS+'/exit1.png')
    g=go('BL27','p19');ok('Jodd Fairs',('4 號出口' in xo(g)) and g.inner_text('#res').count('4 號出口')==1,xo(g))
    g=go('BL15','p7');ok('by distance','1 號出口' in xo(g) and '地圖距離' in xo(g),xo(g))
    g=go('BL15','p31');ok('walkway','空橋' in xo(g),xo(g))
    g=go('BL15','p23');ok('incomplete data gives no number','出口地圖' in xo(g) and not re.search(r'\\d 號出口',xo(g)),xo(g))
    g=go('BL15','p21');ok('far away: silent',xo(g)=='',xo(g))
    g=go('BL15','BL31');ok('plain station: silent',xo(g)=='')
    g=go('BL31','p0');ok('already there','1 號出口' in xo(g),xo(g))
    # 常用地點：有記位置才推算，只在手機算
    f=[{'id':'a1','n':'酒店','i':'hotel','c':'BL20','la':13.7585,'lo':100.5662}];rq=[]
    g=new({'bkk-fav':json.dumps(f),'bkk-from':'s'+str(0),'bkk-to':'fa1'});g.on('request',lambda r:rq.append(r.url));g.reload();g.wait_for_timeout(300);ok('saved place',' 號出口' in xo(g),xo(g));ok('nothing sent',not any('13.75' in u or '100.56' in u for u in rq),rq)
    del f[0]['la'],f[0]['lo'];g=new({'bkk-fav':json.dumps(f),'bkk-from':'s0','bkk-to':'fa1'});ok('saved without location: silent',xo(g)=='' and vis(g,'res'),xo(g))
    # 快到站和到站時，搭車卡也要說
    g=new();g.evaluate(noon);fx(g,P('BL20'));dest(g,'花市');fx(g,P('BL20'));ok('not before the end','出口' not in live(g),live(g))
    for _ in range(40):
        if '下一站 ›' and g.locator('[data-st="1"]').is_disabled():break
        g.locator('[data-st="1"]').tap();g.wait_for_timeout(15)
    x=live(g);ok('on arrival','4 號出口' in x and '下車' in x,x);ok('spoken','4 號出口' in g.inner_text('#say') or '4 號出口' in g.evaluate("document.querySelector('#say').textContent"));g.evaluate('scrollTo(0,0)');g.screenshot(path=SHOTS+'/exit2.png')
    # 英文與窄畫面：全部有資料的目的地都能正常顯示
    g=new({'bkk-lang':'en'},viewport={'width':320,'height':640});g.evaluate(noon);bad=[]
    for i in list(XT)+list(XF):
        c=next(iter(XT[str(XF.get(i,i))]));g.goto(U+f'?n={i}#r={c}~p{i}');g.wait_for_timeout(60);t=xo(g)
        if not re.search('Exit \\\\d|walkway',t) or re.search('[\\u3400-\\u9fff]|undefined',t) or g.evaluate("document.documentElement.scrollWidth>320||[...document.querySelectorAll('.xo i')].some(e=>e.scrollWidth>41)"):bad.append((i,N[int(i)][0],t))
    ok('all destinations in English',not bad,bad);g.goto(U+'?n=z#r=BL16~p41');g.wait_for_timeout(100);g.locator('.xo').scroll_into_view_if_needed();g.screenshot(path=SHOTS+'/exit3.png')
'''
exec(compile(head+body,'exits','exec'))
