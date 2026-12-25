import { pool, fmt } from './tune.mjs'; const A=pool('A'),S=pool('warp');
const T={refonly:{A:.001,R:93},r25:{A:55,R:25,nu:4.6e-5},r0:{A:50,R:0,nu:4.6e-5},hold50:{hold:50},hold90:{hold:90},A30R45:{A:31,R:45},A50R70:{A:48,R:69},sa1:{sa:1},sa2:{sa:2},sa3:{sa:3,nuS:.3},shh6:{sh:.6},shl1:{sh:.12},wind40:{wind:40},wind200:{wind:200},nu3:{nu:3e-5},nu55:{nu:5.5e-5},nuS0:{nuS:0},muP2:{muP:.2},muN2:{muP:-.2},scale8:{scale:.8},scale125:{scale:1.25}};
for (const [n,o] of Object.entries(T)) console.log(n.padEnd(8),'SIM',fmt(await A.run(o)),'| WARP',fmt(await S.run(o)));
A.close();S.close();
