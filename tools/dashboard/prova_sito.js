// Prova la pagina del sito prima di aggiornarla: conta le schede, apre quelle col testo dato e dice gli errori.
//   (cd build/dashboard && python3 -m http.server 8765 &)
//   node tools/dashboard/prova_sito.js CARTELLA "Titolo|Altro titolo" [ms]
const {chromium} = require('playwright'); const S=process.argv[2]+'/';
(async()=>{ const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1300,height:1000}}); const err=[];
p.on('pageerror',e=>err.push('PAGINA '+e.message)); p.on('console',m=>{if(m.type()==='error'&&!/404|ERR_/.test(m.text()))err.push(m.text().slice(0,200))});
await p.goto('http://127.0.0.1:8765/#provare'); await p.waitForTimeout(2500);
const n=await p.$$eval('.scheda',x=>x.length); console.log('schede',n);
await p.screenshot({path:S+'s1.png'});
const vuoi=(process.argv[3]||'Manata').split('|'); let i=0;
for(const v of vuoi){ const c=await p.$(`.scheda:has-text("${v}")`); if(!c){console.log('manca',v);continue;} await c.click(); await p.waitForTimeout(+(process.argv[4]||2400)); await p.screenshot({path:S+`m${i++}.png`}); await p.keyboard.press('Escape'); await p.waitForTimeout(200);} 
await p.goto('http://127.0.0.1:8765/#storia'); await p.waitForTimeout(600); await p.screenshot({path:S+'s2.png',fullPage:false});
await p.goto('http://127.0.0.1:8765/#bestiario'); await p.waitForTimeout(1500); await p.screenshot({path:S+'s3.png'});
console.log('errori',err.slice(0,8)); await b.close(); })();
