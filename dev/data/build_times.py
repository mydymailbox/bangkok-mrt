# 由各站末班車時刻算出 times.json。輸入 T.json（從 transit.source.in.th 各站頁整理）與中間檔沒有收進 repo，留著說明算法，不能直接執行。
import json,re,subprocess,math
S,L=(lambda d:(d['S'],d['L']))(json.loads(subprocess.run(['node','-e',"process.argv[2]='../base10.html';const m=require('../dump.js');const L={};for(const l in m.L)L[l]=m.L[l][6];console.log(JSON.stringify({S:m.S,L}))"],capture_output=True,text=True).stdout))
D=lambda a,b:math.hypot((S[a][3]-S[b][3])*111.2,(S[a][4]-S[b][4])*108.1)
h=lambda t:(lambda a,b:(a+24 if a<4 else a)*60+b)(*map(int,t.split(':')))
T=json.load(open('T.json'));norm=lambda c:re.sub(r'([A-Z]+)0+(\d)',r'\1\2',c)
# 藍線：每站兩方向末班
up,dn={},{}
for c,s in T.items():
    if not c.startswith('BL'):continue
    c=norm(c)
    for blk in s.split('### ')[1:]:
        if 'ต่อสาย' in blk[:30]:continue
        rt=blk.split('- ขบวนแรก')[0]
        i=blk.find('ขบวนสุดท้าย');ts=[h(x) for x in re.findall(r'(\d\d:\d\d)',blk[i:])]
        if not ts:continue
        v=min(ts)
        if c=='BL1':
            if 'ชานชาลา 1' in blk[:14]:up['BL1b']=v
            elif 'ชานชาลา 2' in blk[:14]:dn['BL1b']=v
            else:up['BL1']=v
        else:(dn if 'ชานชาลา 2' in blk[:14] else up)[c]=v
bl=['BL1']+[f'BL{i}' for i in range(2,33)]+['BL1b']+[f'BL{i}' for i in range(33,39)]
print(L['BL']==[x.replace('b','') for x in bl],len(bl));print('up',[up.get(c) for c in bl]);print('dn',[dn.get(c) for c in bl])
raw=lambda a,b:.45+D(a,b)*1.1/38*60   # 距離模型：停站加速固定成本＋距離
def fit(codes,anch):  # anch: [(idx,累積分鐘)]，每段錨點間按距離模型分配
    m=[raw(codes[i].replace('b',''),codes[i+1].replace('b','')) for i in range(len(codes)-1)];out=m[:]
    for (i,a),(j,b) in zip(anch,anch[1:]):
        k=(b-a)/sum(m[i:j])
        for x in range(i,j):out[x]=m[x]*k
    return out
# 藍線：兩方向平均，再與距離模型各半以抵銷四捨五入
n=len(bl);dT=[]
for i in range(n-1):
    v=[]
    a,b=bl[i],bl[i+1]
    if a in up and b in up:v.append(up[b]-up[a])
    if a in dn and b in dn:v.append(dn[a]-dn[b])
    dT.append(sum(v)/len(v) if v else 2)
an=[0];[an.append(an[-1]+x) for x in dT]
f=fit(bl,[(i,an[i]) for i in range(0,n,5)]+([] if (n-1)%5==0 else [(n-1,an[-1])]))
SM={'BL':[(x+y)/2 for x,y in zip(f,dT)]}
ix=lambda l,c:L[l].index(c)
def seg(l,pts):
    p=sorted((ix(l,c),t) for c,t in pts);SM[l]=fit(L[l],p)
print({l:(L[l][0],L[l][-1]) for l in L})
seg('PP',[('PP1',0),('PP2',2),('PP6',11),('PP11',22),('PP15',33),('PP16',35)])
seg('SK',[('N24',0),('N17',13),('N8',30.5),('N3',39),('CEN',44),('E4',51),('E9',60),('E15',72),('E23',89)])
seg('SL',[('W1',0),('CEN',2),('S2',7),('S6',14.5),('S12',25.5)])
seg('YL',[('YL1',0),('YL11',21),('YL23',47)]);seg('PK',[('PK1',0),('PK10',19.5),('PK16',31),('PK30',60)])
seg('RN',[('RN1',0),('RN10',23.5)]);seg('RW',[('RW1',0),('RW6',16)]);seg('AR',[('A1',0),('A8',26)])
SM['GL']=[2.5,1.5];SM['MT']=[2.9,2.1]
SM={l:[round(x,1) for x in v] for l,v in SM.items()};print({l:round(sum(v),1) for l,v in SM.items()});print(SM['BL']);print(SM['SK']);assert all(len(SM[l])==len(L[l])-1 for l in L)
# 末班車：每班列出錨點 [車站索引, 分鐘]
def tr(l,pts):return [[ix(l,c),h(t)] for c,t in pts]
LT={'BL':[[[i,up[c]] for i,c in enumerate(bl) if c in up]+[[n-1,up['BL37']+2]],[[i,dn[c]] for i,c in reversed(list(enumerate(bl))) if c in dn and c!='BL1']+[[0,dn['BL2']+2]]],
'PP':[tr('PP',[('PP1','22:56'),('PP2','22:58'),('PP6','23:07'),('PP11','23:18'),('PP15','23:29'),('PP16','23:31')]),tr('PP',[('PP16','23:35'),('PP15','23:37'),('PP11','23:48'),('PP6','23:59'),('PP2','00:08'),('PP1','00:10')])],
'SK':[tr('SK',[('N24','23:15'),('N17','23:28'),('N8','23:46'),('N3','23:54'),('CEN','00:02'),('E4','00:09'),('E9','00:18'),('E15','00:30'),('E23','00:47')]),tr('SK',[('N24','23:30'),('N17','23:43'),('N8','00:00'),('N3','00:08'),('CEN','00:15'),('E4','00:21'),('E9','00:31'),('E15','00:43')]),tr('SK',[('N24','00:00'),('N17','00:13'),('N9','00:28')]),
 tr('SK',[('E23','23:15'),('E15','23:32'),('E9','23:44'),('E4','23:53'),('CEN','00:02'),('N3','00:07'),('N8','00:16'),('N17','00:33'),('N24','00:46')]),tr('SK',[('E23','23:30'),('E15','23:47'),('E9','23:58'),('E4','00:08'),('CEN','00:15'),('N3','00:21'),('N8','00:29'),('N9','00:32')]),tr('SK',[('E23','00:00'),('E15','00:17')])],
'SL':[tr('SL',[('W1','00:13'),('CEN','00:15'),('S2','00:20'),('S6','00:27'),('S12','00:38')]),tr('SL',[('S12','23:50'),('S6','00:01'),('S2','00:09'),('CEN','00:14'),('W1','00:17')]),tr('SL',[('S12','00:00'),('S7','00:09')])],
'GL':[tr('GL',[('G1','00:08'),('G3','00:12')]),tr('GL',[('G3','00:14'),('G1','00:18')])],
'YL':[tr('YL',[('YL1','00:00'),('YL11','00:21'),('YL23','00:47')]),tr('YL',[('YL23','00:00'),('YL11','00:26'),('YL1','00:47')])],
'PK':[tr('PK',[('PK1','00:00'),('PK10','00:19'),('PK16','00:31'),('PK30','01:00')]),tr('PK',[('PK30','00:00'),('PK16','00:29'),('PK10','00:40'),('PK1','01:00')])],
'MT':[tr('MT',[('PK10','00:00'),('MT2','00:05')]),tr('MT',[('MT2','00:00'),('PK10','00:05')])],
'RN':[tr('RN',[('RN1','00:00'),('RN10','00:23')]),tr('RN',[('RN10','00:00'),('RN1','00:24')])],
'RW':[tr('RW',[('RW1','00:00'),('RW6','00:16')]),tr('RW',[('RW6','00:00'),('RW1','00:16')])],
'AR':[tr('AR',[('A1','00:00'),('A8','00:26')]),tr('AR',[('A8','00:00'),('A1','00:26')])]}
json.dump({'SM':SM,'LT':LT},open('tt.json','w'),separators=(',',':'));print(len(open('tt.json').read()))
