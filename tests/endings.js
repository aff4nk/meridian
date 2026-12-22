const fs=require('fs');let js=fs.readFileSync(require('path').join(__dirname,'..','build','game.js'),'utf8').split('\nload();mountScene();render();')[0];
const el=()=>({style:{},classList:{add(){},remove(){}},set innerHTML(v){},set textContent(v){}});
global.document={querySelector:()=>el(),querySelectorAll:()=>[],addEventListener(){},documentElement:null};global.localStorage={getItem:()=>null,setItem(){}};global.addEventListener=()=>{};global.scrollTo=()=>{};
eval(js+`;const bad=[],ex={off:{},wreck:{},sank:{}};let reef=0;
for(let d=0;d<480;d++){const R=routeFor(d);for(const n of [0,1,2]){G={day:d,from:R.from,dest:R.dest,res:[0,1,2,3,4].map(i=>({o:i<n?'ok':'miss'})),sum:{},qs:[]};
 const E=endInfo();ex[E.o.id][E.place]=(ex[E.o.id][E.place]||0)+1;if(E.place.startsWith('a reef'))reef++;
 if(!E.place||E.place===R.from||E.place===R.dest)bad.push(d+' '+n+' '+E.place);
 if(E.o.id==='off'&&GEO[E.place]){const g=GEO[E.place],a=GEO[R.from];if(gcd(g,a)<60)bad.push('offnear '+d+' '+R.from+'->'+E.place)}}}
console.log('bad',bad.length,bad.slice(0,10));console.log('reef',reef);
for(const k in ex)console.log(k,Object.keys(ex[k]).length,Object.entries(ex[k]).sort((a,b)=>b[1]-a[1]).slice(0,14).map(x=>x[0]+':'+x[1]).join(', '));
for(let d=6;d<16;d++){const R=routeFor(d);const o=[];for(const n of [0,1,2]){G={day:d,from:R.from,dest:R.dest,res:[0,1,2,3,4].map(i=>({o:i<n?'ok':'miss'})),sum:{},qs:[]};const E=endInfo();o.push(E.head)}console.log(d,R.from+'→'+R.dest,'|',o.join(' | '))}`)
