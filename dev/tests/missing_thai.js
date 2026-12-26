// 找出 index.html 裡缺泰文的地方：_() 沒有第三個字串、data-e／data-l 沒有配 data-th／data-lh、景點與菜名沒有泰文
const h=require('fs').readFileSync('index.html','utf8'),js=h.slice(h.lastIndexOf('<script>')+8,h.lastIndexOf('</script>')),bad=[];
// 從左括號後面讀到對應的右括號，回傳各個參數；字串與樣板字串裡的括號和逗號不算
function str(i){const q=js[i++];for(;js[i]!==q;i++){if(js[i]==='\\')i++;else if(q==='`'&&js[i]==='$'&&js[i+1]==='{')i=code(i+2,'}')[0]}return i}
function code(i,end){const a=[];let s=i,d=0;for(;;i++){const c=js[i];if(c==="'"||c==='"'||c==='`')i=str(i);else if('([{'.includes(c))d++;else if(!d&&c===end){a.push(js.slice(s,i));return[i,a]}else if(')]}'.includes(c))d--;else if(!d&&c===','){a.push(js.slice(s,i));s=i+1}}}
const letters=s=>/[A-Za-z]{2}/.test(s.replace(/\$\{(?:[^{}]|\{[^{}]*\})*\}/g,'').replace(/<[^>]*>/g,''));let n=0;
for(const m of js.matchAll(/(?<![\w$.])_\((?=['"`])/g)){const a=code(m.index+2,')')[1];n++;if(a.length<3&&letters(a[1]||''))bad.push(a[1].slice(0,60))}
for(const[x,y]of[['data-e','data-th'],['data-l','data-lh']])for(const m of h.slice(0,h.lastIndexOf('<script>')).matchAll(new RegExp(x+'="[^"]*"(?! '+y+'=")','g')))bad.push(m[0].slice(0,60));
const T=k=>js.match(new RegExp('const '+k+'=`([^`]*)`'))[1].split('\n').map(l=>l.split('|')),E=T('XE'),H=T('XH');
if(E.length!==H.length)bad.push(`XE ${E.length} XH ${H.length}`);E.forEach((e,i)=>{const t=H[i]||[];if(!t[0]||!/[ก-๙]/.test(t[1]||'')||!e[2]!==!t[2])bad.push('XH '+i+' '+e[0])});
const J=k=>JSON.parse(js.match(new RegExp('const '+k+'=(\\{.*\\});'))[1]),D=J('DE'),DT=J('DT');for(const k in D)if(!DT[k])bad.push('DT '+k);
console.log(n>500,JSON.stringify(bad));
