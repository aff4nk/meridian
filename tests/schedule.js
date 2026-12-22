const fs=require('fs');const f=process.argv[2]||require('path').join(__dirname,'..','build','game.js');let js=fs.readFileSync(f,'utf8').split('\nload();mountScene();render();')[0];
const el=()=>({style:{},classList:{add(){},remove(){}},set innerHTML(v){},set textContent(v){}});
global.document={querySelector:()=>el(),querySelectorAll:()=>[],addEventListener(){}};global.localStorage={getItem:()=>null,setItem(){}};global.addEventListener=()=>{};global.scrollTo=()=>{};
eval(js+`;const WN2=s=>' '+norm(s).replace(/[^a-z0-9]+/g,' ').trim()+' ';
let leak=0,ex=[];const days=[];for(let d=0;d<400;d++)days.push(pickDaily(d));
for(let d=2;d<400;d++)for(const q of days[d])for(let e=Math.max(0,d-20);e<d;e++)for(const o of days[e]){const a=q.names.map(WN2).filter(s=>s.length>=5),b=o.names.map(WN2).filter(s=>s.length>=5);if(a.some(s=>WN2(o.q).includes(s))||b.some(s=>WN2(q.q).includes(s))){leak++;if(ex.length<6)ex.push(d+':'+q.ans+' / '+e+':'+o.ans)}}
const seen={};let first=null,gaps=[];for(let d=0;d<400;d++)for(const q of days[d]){if(seen[q.ans]!==undefined){gaps.push(d-seen[q.ans]);if(first===null)first=d}seen[q.ans]=d}
gaps.sort((a,b)=>a-b);const lv={};for(let d=2;d<366;d++)days[d].forEach(q=>lv[q.L]=(lv[q.L]||0)+1);
let bad=0;for(let d=0;d<400;d++){const qs=days[d];if(new Set(qs.map(q=>q.c)).size<5||qs.filter(isCountry).length>2)bad++}
console.log('crossLeaks20',leak,ex,'firstRepeatDay',first,'minGap',gaps[0],'p10',gaps[Math.floor(gaps.length*.1)],'median',gaps[Math.floor(gaps.length/2)],'levels',JSON.stringify(lv),'badDays',bad)`)
