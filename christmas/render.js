// node render.js snap <dir> t1 t2 ...   |   node render.js frames <dir>
const {chromium}=require('playwright'),path=require('path'),fs=require('fs');
const [,,mode,dir,...ts]=process.argv,FPS=30,DUR=16;fs.mkdirSync(dir,{recursive:true});
const open=async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']}),g=await b.newPage({viewport:{width:1080,height:1920}});g.on('pageerror',e=>console.error(e.message));await g.goto('file://'+path.join(__dirname,'index.html'));await g.evaluate('ready.then(()=>1)');return[b,g]};
(async()=>{
 if(mode=='snap'){const[b,g]=await open();for(const t of ts){await g.evaluate(`renderAt(${t})`);await g.screenshot({path:`${dir}/s${(+t).toFixed(2).padStart(5,'0')}.png`})}await b.close();return}
 await Promise.all([0,1,2,3].map(async w=>{const[b,g]=await open();for(let f=w;f<FPS*DUR;f+=4){await g.evaluate(`renderAt(${f/FPS})`);await g.screenshot({path:`${dir}/f${String(f).padStart(4,'0')}.jpg`,type:'jpeg',quality:96})}await b.close()}));
})();
