const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:960},deviceScaleFactor:1});
await pg.goto('file://'+process.argv[2]);await pg.evaluate(()=>document.fonts.ready);
const durs=await pg.evaluate(()=>window.durs);
for(const [id,d] of Object.entries(durs)){fs.mkdirSync(process.argv[3]+'/'+id,{recursive:true});const n=Math.round(d*30);
 for(let i=0;i<n;i++){await pg.evaluate(([id,t])=>window.render(id,t),[id,i/30]);await pg.screenshot({path:`${process.argv[3]}/${id}/f${String(i).padStart(4,'0')}.png`});}
 console.log(id,n,'frames');}
await b.close();})();
