const fs=require('fs');let js=fs.readFileSync(require('path').join(__dirname,'..','build','game.js'),'utf8').split('\nload();mountScene();render();')[0];
const el=()=>({style:{},classList:{add(){},remove(){}},set innerHTML(v){},set textContent(v){}});
global.document={querySelector:()=>el(),querySelectorAll:()=>[],addEventListener(){}};global.localStorage={getItem:()=>null,setItem(){}};global.addEventListener=()=>{};global.scrollTo=()=>{};
eval(js+`;const s=pickDaily(0);console.log(s.map(q=>q.L+' '+q.c+' '+q.ans+' | '+isCountry(q)).join('\\n'),'\\ndest',destFor(0,s));let bad=0;for(let d=1;d<400;d++){const x=pickDaily(d);if(new Set(x.map(q=>q.c)).size!==5||x.filter(isCountry).length>2)bad++}console.log('bad',bad)`)
