const fs=require('fs');let js=fs.readFileSync(process.argv[2]||require('path').join(__dirname,'..','build','game.js'),'utf8');js=js.split('\nload();mountScene();render();')[0];
const el=()=>({style:{},classList:{add(){},remove(){}},set innerHTML(v){},set textContent(v){}});
global.document={querySelector:()=>el(),querySelectorAll:()=>[],addEventListener(){},createElement:()=>el()};global.localStorage={getItem:()=>null,setItem(){}};global.addEventListener=()=>{};global.scrollTo=()=>{};
eval(js+`;
let hp=[],selfBad=0,okCol=[],halfCol=0,empty=0;
QS.forEach(q=>{if(!q.f||!q.q||!q.ans)empty++;q.names.forEach(n=>{if(grade(n,q)!=='ok')selfBad++})});
QS.forEach(q=>QS.forEach(r=>{if(q===r||keyOf(q.ans)===keyOf(r.ans))return;const g=grade(r.ans,q);if(g==='ok')okCol.push(r.ans+' -> '+q.ans);if(g==='half'){halfCol++;if(halfCol<=45)hp.push(r.ans+'>'+q.ans)}}));
console.log('questions',QS.length,'emptyFields',empty,'selfNotOk',selfBad,'falseOK',okCol.length,okCol.slice(0,12),'halfByOtherAnswer',halfCol);
const dupQ=QS.map(x=>x.q).filter((x,i,a)=>a.indexOf(x)!==i);console.log('dupQuestions',dupQ.length);
// scoring sim
let worst=0;for(let n=0;n<20000;n++){let xp=Math.floor(Math.random()*7000);for(let d=0;d<30;d++){let net=0,pass=0,all=true;for(let L=1;L<=5;L++){const r=Math.random();let o=r<.45?'ok':r<.6?'half':r<.85?'miss':'pass';if(o==='pass'&&++pass>MAXPASS)o='miss';if(o!=='ok')all=false;net+=gainOf(o,L)}if(all)net+=50;xp=Math.max(0,xp+net)}if(!Number.isFinite(xp)||xp<0)worst++}
console.log('badXp',worst,'rank@0',rankIdx(0),'rank@249',rankIdx(249),'rank@250',rankIdx(250),'rank@6000',rankIdx(6000));
console.log(hp.join(' ; '));console.log('grades',['South Africa','North Korea','Malaysia','Chin'].map(v=>v+':'+grade(v,{names:['South Korea'],half:null})).join(' | '));
`)
