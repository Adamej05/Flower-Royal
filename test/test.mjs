import {chromium} from 'playwright';
import http from 'http';import fs from 'fs';
const html=fs.readFileSync(process.argv[2]);
const srv=http.createServer((q,r)=>{r.setHeader('content-type','text/html');r.end(html)}).listen(8765);
const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'});
const ctx=await b.newContext();await ctx.addInitScript({path:'fakepeer.js'});
const errs=[];
const A=await ctx.newPage(),B=await ctx.newPage();
for(const [n,p] of [['A',A],['B',B]]){p.on('pageerror',e=>errs.push(n+': '+e.message));p.on('console',m=>{if(m.type()!=='log')errs.push(n+' console: '+m.text())})}
await A.goto('http://localhost:8765/');
// local sanity
await A.click('button[type=submit]');await A.waitForTimeout(300);
console.log('local state',await A.evaluate(()=>__game.S.state));
await A.click('#menuBtn');
await A.click('#onlineBtn');await A.fill('#nName','Pepa');await A.selectOption('#nChar','kaktus');await A.click('#nGo');
await A.waitForFunction(()=>document.getElementById('nLink').value);
const link=await A.inputValue('#nLink');console.log('link',link);
await B.goto(link);console.log('B title',await B.textContent('#netTitle'));
await B.fill('#nName','Jana');await B.selectOption('#nChar','tulipan');await B.click('#nGo');
await A.waitForFunction(()=>__game.NET.on);await B.waitForFunction(()=>__game.NET.on);
console.log('names',await A.evaluate(()=>__game.flowers.map(f=>f.x|0).join(',')),'|',await B.evaluate(()=>__game.flowers.map(f=>f.x|0).join(',')));
console.log('species',await A.evaluate(()=>__game.flowers.map(f=>f.sp+f.hp).join(',')),'|',await B.evaluate(()=>__game.flowers.map(f=>f.sp+f.hp).join(',')));
const pages=[A,B];
console.log('maps',await A.evaluate(()=>__game.S.map),await B.evaluate(()=>__game.S.map));
for(const p of pages)await p.evaluate(()=>{const S=__game.S;S.ok=[[1,1,1,1,1,1],[1,1,1,1,1,1]];S.turns=[1,1];S.ammo=[2,2]});
for(let r=0;r<12;r++){
  const team=await A.evaluate(()=>__game.S.state==='aim'?__game.S.team:-1);
  if(team<0){await A.waitForTimeout(500);r--;continue}
  const p=pages[team];await p.bringToFront();
  await p.keyboard.down('ArrowLeft');await p.waitForTimeout(400);await p.keyboard.up('ArrowLeft');
  await p.keyboard.press(String(1+r%6));
  await p.keyboard.down('ArrowUp');await p.waitForTimeout(200);await p.keyboard.up('ArrowUp');
  await p.keyboard.down('Space');await p.waitForTimeout(700+r*50);await p.keyboard.up('Space');
  await A.waitForFunction(t=>__game.S.team!==t||__game.S.state==='over',team,{timeout:30000}).catch(()=>{});
  const st=await Promise.all(pages.map(p=>p.evaluate(()=>({t:__game.S.tick,st:__game.S.state,d:__game.NET.desync,hp:__game.flowers.map(f=>f.hp).join(',')}))));
  console.log('turn',r,'team',team,JSON.stringify(st));
  if(st[0].st==='over')break;
}
await A.waitForTimeout(1500);
const fin=await Promise.all(pages.map(p=>p.evaluate(()=>({t:__game.S.tick,d:__game.NET.desync,f:__game.flowers.map(f=>[f.x.toFixed(3),f.y.toFixed(3),f.hp].join('/')).join(' ')}))));
console.log('FINAL',JSON.stringify(fin,null,1));
// odveta uprostřed hry: B navrhne, A souhlasí
{const g1=await A.evaluate(()=>__game.NET.g);await B.evaluate(()=>{__game.S.state='aim';document.getElementById('over').hidden=true});await A.evaluate(()=>{__game.S.state='aim';document.getElementById('over').hidden=true});
await B.click('#rmBtn',{force:true}).catch(e=>console.log('rmBtn',e.message));await A.waitForTimeout(600);
console.log('A rm visible',await A.evaluate(()=>!document.getElementById('rm').hidden),await A.textContent('#rmText'));
await A.click('#rmYes');await A.waitForTimeout(800);
console.log('rematch g',g1,'->',await A.evaluate(()=>__game.NET.g),await B.evaluate(()=>[__game.NET.g,__game.S.state,document.getElementById('rm').hidden]))}
// again
await A.evaluate(()=>{__game.S.state='over';document.getElementById('over').hidden=false});await B.evaluate(()=>{__game.S.state='over';document.getElementById('over').hidden=false});
const g0=await A.evaluate(()=>__game.NET.g);await B.click('#again');await A.waitForTimeout(500);
console.log('again: g',g0,'->',await A.evaluate(()=>__game.NET.g),await B.evaluate(()=>[__game.NET.g,__game.S.state,__game.flowers.map(f=>f.x|0).join()]),await A.evaluate(()=>__game.flowers.map(f=>f.x|0).join()));
// disconnect
await B.close();await A.waitForTimeout(23000);
console.log('after close:',await A.textContent('#win'),await A.evaluate(()=>document.getElementById('over').hidden));
console.log('ERRS',errs);
await b.close();srv.close();
