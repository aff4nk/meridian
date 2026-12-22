const fs=require('fs');let js=fs.readFileSync(require('path').join(__dirname,'..','build','game.js'),'utf8').split('\nload();mountScene();render();')[0];
global.document={querySelector:()=>({style:{},classList:{add(){},remove(){}}}),querySelectorAll:()=>[],addEventListener(){},documentElement:null};global.localStorage={getItem:()=>null,setItem(){}};global.addEventListener=()=>{};global.scrollTo=()=>{};
eval(js+`;let selfBad=[],prefSug=[],otherSpell=[],otherWord=[],typoOk=0,typoSug=0,typoMiss=[],n=0;
const others=[...new Set([...QS.map(q=>q.ans),...CTRY])];
for(const q of QS){n++;if(gradeWhy(q.ans,q).o!=='ok')selfBad.push(q.ans);
 const k=q.ans;for(let L=2;L<Math.ceil(k.length*.7);L++){const g=gradeWhy(k.slice(0,L),q);if(g.o==='near'&&g.kind==='spell')prefSug.push(k+'<-'+k.slice(0,L))}
 for(const o of others){if(q.names.some(c=>keyOf(c)===keyOf(o)))continue;const g=gradeWhy(o,q);if(g.o==='near'){(g.kind==='spell'?otherSpell:otherWord).push(q.ans+'<-'+o)}else if(g.o==='ok')selfBad.push('XACCEPT '+q.ans+'<-'+o)}
 /* typical typos: swap two middle letters, drop a letter, double a letter */
 if(k.length>=6){const m=Math.floor(k.length/2);for(const v of [k.slice(0,m)+k[m+1]+k[m]+k.slice(m+2),k.slice(0,m)+k.slice(m+1),k.slice(0,m)+k[m]+k.slice(m)]){const g=gradeWhy(v,q);if(g.o==='ok')typoOk++;else if(g.o==='near'&&g.kind==='spell')typoSug++;else typoMiss.push(k+'<-'+v+':'+g.o)}}}
console.log('questions',n,'selfBad',selfBad.length,selfBad.slice(0,8));
console.log('prefix suggestions (fishing)',prefSug.length,prefSug.slice(0,10));
console.log('other real place -> did-you-mean',otherSpell.length,otherSpell.slice(0,10));
console.log('other real place -> be more specific',otherWord.length,otherWord.slice(0,40).join(' ; '));
console.log('typos ok',typoOk,'suggested',typoSug,'missed',typoMiss.length,typoMiss.slice(0,12))`)
