import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));SHOTS='/tmp/bkk-shots';os.makedirs(SHOTS,exist_ok=True);os.chdir(ROOT)
# 背景響鈴：整段聲音檔的響鈴時間要對，鎖定畫面有資訊，中斷後會重新啟動。真機能不能在鎖螢幕後繼續播，這裡測不到
src=open(ROOT+'/dev/tests/test_tracking.py').read();head=src[:src.index('    # 返回鍵')]
body='''
    SPY="window.wavs=[];(()=>{const c=URL.createObjectURL.bind(URL);URL.createObjectURL=b=>{if(b.type==='audio/wav')wavs.push(b);return c(b)};const A=window.Audio;window.Audio=function(){return window.AU=new A()}})()"
    RUNS="(async()=>{const d=new DataView(await wavs[wavs.length-1].arrayBuffer()),n=d.byteLength-44,o=[];let l=-9e9;for(let i=0;i<n;i++)if(Math.abs(d.getUint8(44+i)-128)>40){if(i-l>16000)o.push(Math.round(i/800)/10);l=i}return{o,len:n/8000,hdr:d.getUint32(40,true)===n&&d.getUint32(24,true)===8000}})()"
    w=lambda g,t=300:g.wait_for_timeout(t);title=lambda g:g.evaluate("navigator.mediaSession.metadata&&navigator.mediaSession.metadata.title")
    def ride(a,d,st=None,**k):
        g=new(st,**k);g.add_init_script(SPY);g.reload();w(g,200);fx(g,P(a));dest(g,d);g.evaluate('adv(60);err(3)');w(g,100);return g
    HIDE="v=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>v});document.dispatchEvent(new Event('visibilitychange'))}"
    # 開著響鈴上車：聲音在播，響兩次，時間和畫面的剩餘時間對得上
    g=ride('BL20','BL29',{'bkk-ring':'1'});ok('waits for boarding',g.evaluate('wavs.length')==0);g.tap('[data-board]');w(g,500);r=g.evaluate(RUNS);import re;m=int(re.search(r'約 (\\d+) 分鐘',live(g))[1]);print(r,m,title(g))
    ok('header',r['hdr']);ok('two alarms',len(r['o'])==2,r);ok('before arrival',(m-6)*60<r['o'][0]<(m-1)*60 and r['o'][0]<r['o'][1]<m*60,(r,m));ok('playing',not g.evaluate('AU.paused') and g.evaluate("navigator.audioSession?navigator.audioSession.type:'playback'")=='playback');ok('lock screen','響鈴' in title(g) and 'Wat Mangkon' in title(g),title(g));ok('label','可鎖螢幕' in live(g));g.locator('[data-ring]').scroll_into_view_if_needed();g.screenshot(path=SHOTS+'/bg-on.png')
    # 時間沒跑掉就不重做；跑掉一點用跳的；定位說早到了就重排
    n=g.evaluate('wavs.length');g.evaluate('adv(120);err(3)');w(g,400);ok('no rebuild',g.evaluate('wavs.length')==n);ok('seeks',115<g.evaluate('AU.currentTime')<130,g.evaluate('AU.currentTime'));fx(g,P('BL23'));g.evaluate('adv(8)');fx(g,P('BL23'));w(g,600);ok('replans on fix',g.evaluate('wavs.length')>n and g.evaluate(RUNS)['o'][0]<r['o'][0]-120,g.evaluate(RUNS))
    # 在背景不重做；被別的 App 停掉，回來會接著播，跳到對的位置
    n=g.evaluate('wavs.length');g.evaluate(HIDE,True);g.evaluate('AU.pause();adv(30)');w(g,300);ok('bg untouched',g.evaluate('wavs.length')==n and g.evaluate('AU.paused'));g.evaluate(HIDE,False);w(g,600);ok('resumes',not g.evaluate('AU.paused') and g.evaluate('AU.currentTime')>25,g.evaluate('AU.currentTime'))
    # 手機不讓播：按鈕改成點一下啟動；點了就好
    g.evaluate("window._p=HTMLMediaElement.prototype.play;HTMLMediaElement.prototype.play=()=>Promise.reject(new Error('x'));AU.pause()");w(g,400);g.evaluate('adv(6);err(3)');w(g,400);ok('asks for a tap','點一下啟動響鈴' in live(g),live(g));g.evaluate("HTMLMediaElement.prototype.play=_p;0");g.tap('[data-ring]');w(g,500);ok('starts on tap',not g.evaluate('AU.paused'));x=g.inner_text('#sh');ok('timer tip','現在設' in x and '1 分鐘後響' not in x,x);g.screenshot(path=SHOTS+'/bg-sheet.png')
    g.tap('[data-rgt=set]');w(g,400);ok('off stops',g.evaluate('AU.paused') and not title(g));ok('no replay',g.evaluate("adv(10);err(3);AU.paused"))
    # 知道了：這一站不再響；換乘兩段各響兩次
    g=ride('BL27','A1',{'bkk-ring':'1'});g.tap('[data-board]');w(g,400);r=g.evaluate(RUNS);ok('transfer alarms',len(r['o'])==4,r);ok('transfer title','轉車' in title(g),title(g))
    for _ in range(40):
        g.evaluate('adv(20);err(3)');w(g,30)
        if g.is_visible('#ra'):break
    g.tap('[data-raok]');w(g,400);r=g.evaluate(RUNS);ok('first leg silenced',len(r['o'])==2 and '下車' in title(g),(r,title(g)))
    g.tap('[data-new]') if g.locator('[data-new]').count() else None;w(g,400);ok('ends with trip',g.evaluate('AU.paused'))
    # 到站後結束，不會再響
    g=ride('BL20','BL22',{'bkk-ring':'1'});g.tap('[data-board]');w(g,400);n=0
    for _ in range(30):g.evaluate('adv(15);err(3)');w(g,20)
    ok('stops on arrival','到了' in live(g) and g.evaluate('AU.paused'),live(g))
    # 首頁：在家試 1 分鐘
    g=new();g.add_init_script(SPY);g.reload();w(g);g.tap('[data-qk=ring]');w(g,350);g.screenshot(path=SHOTS+'/bg-home.png');g.tap('[data-rgt=test]');w(g,500);r=g.evaluate(RUNS);ok('test at 60s',len(r['o'])==1 and 59.5<r['o'][0]<60.6,r);ok('test text','可以鎖螢幕' in g.inner_text('#rgs') and '試響鈴' in title(g),g.inner_text('#rgs'));g.screenshot(path=SHOTS+'/bg-test.png')
    g.evaluate(HIDE,True);g.evaluate('AU.currentTime=20');w(g,200);g.evaluate('AU.pause()');g.evaluate(HIDE,False);w(g,200);ok('reports cut',re.search('第 2\\\\d 秒被手機停掉',g.inner_text('#rgs')),g.inner_text('#rgs'))
    g.tap('[data-rgt=test]');w(g,300);g.evaluate('AU.currentTime=AU.duration-.3');w(g,900);ok('reports done','播完了' in g.inner_text('#rgs'),g.inner_text('#rgs'));ok('ring stays off',g.evaluate("localStorage['bkk-ring']||''")=='')
    for l in('zh','en','th'):
        for wd in(320,390):
            g=ride('BL12','BL23',{'bkk-lang':l,'bkk-ring':'1'},viewport={'width':wd,'height':640});g.tap('[data-board]');w(g,400);ok(f'label fits {l}{wd}',g.evaluate("[...document.querySelectorAll('.adj button')].every(b=>b.scrollWidth<=b.clientWidth+1)"));z=live(g)+str(title(g));g.tap('[data-ring]');w(g,350);ok(f'sheet fits {l}{wd}',g.evaluate("(()=>{const d=document.querySelector('#sh>div');return d.scrollWidth<=d.clientWidth&&[...d.querySelectorAll('button')].every(b=>b.scrollWidth<=b.clientWidth+1)})()"));z+=g.inner_text('#sh');g.screenshot(path=SHOTS+f'/bgs-{l}{wd}.png')
            if l!='zh':ok('no zh '+l,not any('\\u4e00'<=c<='\\u9fff' for c in z),z)
            g=new({'bkk-lang':l},viewport={'width':wd,'height':640});w(g);ok(f'home fits {l}{wd}',g.evaluate("[...document.querySelectorAll('.qs button')].every(b=>b.scrollWidth<=b.clientWidth+1)&&document.documentElement.scrollWidth<=innerWidth"));g.screenshot(path=SHOTS+f'/bgh-{l}{wd}.png')
'''
exec(compile(head+body,'bg','exec'))
