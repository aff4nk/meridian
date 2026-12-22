const fs=require('fs');let js=fs.readFileSync(require('path').join(__dirname,'..','build','game.js'),'utf8').split('\nload();mountScene();render();')[0];
const el=()=>({style:{},classList:{add(){},remove(){}},set innerHTML(v){},set textContent(v){}});
global.document={querySelector:()=>el(),querySelectorAll:()=>[],addEventListener(){}};global.localStorage={getItem:()=>null,setItem(){}};global.addEventListener=()=>{};global.scrollTo=()=>{};
eval(js+`;
const nq=QS.slice(-(+process.env.NEWN||60)),bad=[];
nq.forEach(q=>{if(!q.cl)bad.push('no clue '+q.ans);
 q.names.forEach(n=>{const g=gradeWhy(n,q);if(g.o!=='ok')bad.push('alt not ok: '+n+' for '+q.ans+' -> '+g.o)});
 if(q.ans.length>=6){const t=q.ans.slice(0,-2)+q.ans.slice(-1)+q.ans.slice(-2,-1);const g=gradeWhy(t,q);if(g.o==='miss')bad.push('typo missed: '+t+' for '+q.ans)}
 (q.half||[]).forEach(h=>{const g=gradeWhy(h,q);if(g.o!=='near')bad.push('near-miss not nudged: '+h+' for '+q.ans+' -> '+g.o+(g.kind?'/'+g.kind:''))})});
nq.forEach(q=>QS.forEach(r=>{if(q!==r){const g=gradeWhy(r.ans,q);if(g.o==='ok')bad.push('cross-accept: '+r.ans+' accepted for '+q.ans);const g2=gradeWhy(q.ans,r);if(g2.o==='ok')bad.push('cross-accept: '+q.ans+' accepted for '+r.ans)}}));
console.log('total',QS.length,'new',nq.length);console.log(bad.join('\\n')||'no problems')`);
