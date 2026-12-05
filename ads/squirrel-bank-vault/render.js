const {chromium}=require('playwright'); const fs=require('fs');
(async()=>{
  const [dir,w,h,fps,part,parts,q]=[process.argv[2],+process.argv[3],+process.argv[4],+process.argv[5]||30,+process.argv[6]||0,+process.argv[7]||1,process.argv[8]||'a=0'];
  fs.mkdirSync(dir,{recursive:true});
  const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const p=await b.newPage({viewport:{width:w,height:h}});
  p.on('pageerror',e=>console.log('ERR',e.message));
  await p.goto(`file://${__dirname}/squirrel.html?w=${w}&h=${h}&${q}`); await p.evaluate(()=>window.ready);
  const total=await p.evaluate(()=>window.TOTAL), N=Math.round(total*fps);
  for(let f=part; f<N; f+=parts){
    if(fs.existsSync(`${dir}/f${String(f).padStart(5,'0')}.jpg`)) continue;
    await p.evaluate(t=>renderAt(t), f/fps);
    await p.screenshot({path:`${dir}/f${String(f).padStart(5,'0')}.jpg`,type:'jpeg',quality:90});
    if(f%120===part) console.log('frame',f,'/',N);
  }
  await b.close(); console.log('done',N);
})();
