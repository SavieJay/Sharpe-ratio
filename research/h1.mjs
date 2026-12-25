import { readFileSync } from 'node:fs'; import { book, BASE } from './tune.mjs'; import { pathSums, pairedTestOfSums } from './campaign/tools/engine.mjs';
const V={refonly:{A:.001,R:93},r25:{A:55,R:25,nu:4.6e-5},r15:{A:50,R:15,nu:4.6e-5},r0:{A:50,R:0,nu:4.6e-5}}; const tag=process.argv[2];
const P=[0,1,2,3].flatMap(j=>JSON.parse(readFileSync(`cache_${tag}_${j}.json`)));
for(const [n,o] of Object.entries(V)){ const B=P.map(x=>[book(x,{scale:1,...BASE,...o}).r,x.h]); let s=''; for(const [a,b] of [[0,336],[0,168],[168,336],[336,504]]){ if(b>B[0][0].length) continue; const T=pairedTestOfSums(B.map(([x,h])=>pathSums(x.slice(a,b),h.slice(a,b))),{critical:4.25}); s+=` [${a}-${b}] d ${T.delta.toFixed(2)}±${T.se.toFixed(2)}`; } console.log(tag,n.padEnd(8),s); }
