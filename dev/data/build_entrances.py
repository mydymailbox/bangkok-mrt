# 由 OpenStreetMap 出入口節點產生 entrances.json。輸入檔（Overpass 查詢 node[railway=subway_entrance]）沒有收進 repo，不能直接執行。
import json,glob,re,math,html,collections,subprocess
d=json.load(open(glob.glob('/tmp/claude-tool-results/*/mcp-Firecrawl-blob-1798206207436*')[0]))['rawHtml']
t=html.unescape(re.sub(r'<[^>]+>','',d));E=json.loads(t[t.index('{'):t.rindex('}')+1])['elements'];print(len(E),E[0],collections.Counter(k for e in E for k in e.get('tags',{})).most_common(14))
M=json.loads(subprocess.run(['node','-e',"process.argv[2]='base12.html';const m=require('./dump.js');console.log(JSON.stringify({S:m.S,GI:m.GI,G:m.G.map(g=>[g.en,g.th])}))"],capture_output=True,text=True).stdout);S=M['S'];GI=M['GI']
D=lambda a,b,c:math.hypot((S[c][3]-a)*111.2,(S[c][4]-b)*108.1)
under=set(['BL%d'%i for i in range(11,32)])
out=[];seen=collections.defaultdict(list)
for e in E:
    g=e.get('tags',{});r=(g.get('ref') or g.get('local_ref') or '').strip();q=sorted((D(e['lat'],e['lon'],c),c) for c in S)[:3]
    if q[0][0]>.32:continue
    c=q[0][1];txt=' '.join(v for k,v in g.items())
    # 兩站很近時（如 Asok / Sukhumvit），看標籤裡的營運商或站名
    if q[1][0]<.33 and GI[q[1][1]]!=GI[c]:
        cand=[c for d,c in q if d<.35];mrt='MRT' in txt or 'รถไฟฟ้ามหานคร' in txt;bts='BTS' in txt or 'บีทีเอส' in txt
        named=[x for x in cand if S[x][1].lower() in txt.lower() or S[x][2] in txt]
        if named:c=named[0]
        elif mrt!=bts:
            k=[x for x in cand if (re.match('BL|PP|YL|PK',x) is not None)==mrt];
            if not k:continue
            c=k[0]
        else:continue   # 分不清就不用
    if not re.fullmatch(r'[0-9]{1,2}[A-Za-z]?|[A-Z]',r):r=''
    if any(abs(a-e['lat'])<4e-5 and abs(b-e['lon'])<4e-5 for a,b in seen[c]):continue
    seen[c].append((e['lat'],e['lon']));out.append([round(e['lat'],5),round(e['lon'],5),r,c])
# 同一站出口編號重複代表歸屬有疑問：重複者去掉編號
cnt=collections.Counter((GI[o[3]],o[2]) for o in out if o[2])
for o in out:
    if o[2] and cnt[(GI[o[3]],o[2])]>1:o[2]=''
print(len(out),'站數',len({GI[o[3]] for o in out}),'有編號',sum(1 for o in out if o[2]))
bl=[c for c in S if c.startswith('BL')];print('藍線缺',[c for c in bl if GI[c] not in {GI[o[3]] for o in out}])
for c in('BL15','BL22','E4','BL20','BL29','BL31','CEN'):print(c,[(o[2],round(D(o[0],o[1],c)*1000)) for o in out if o[3]==c])
json.dump(out,open('en.json','w'))
