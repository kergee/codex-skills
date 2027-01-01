// Local classroom runner. Load only HTML generated for this build and the bundled empty engine page.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),{pathToFileURL}=require('node:url');
const [dir,ms,native]=process.argv.slice(2);
const file=n=>path.join(dir,n),timeout=Number(ms);
const spec=JSON.parse(fs.readFileSync(file('source.json'),'utf8'));
const requireOk=(v,msg)=>{if(!v)throw new Error(msg)};
function localPlaywright(){
 const roots=[__dirname,process.cwd(),path.join(os.homedir(),'.cache','codex-runtimes','codex-primary-runtime','dependencies','node')];
 const entry=require.resolve('playwright',{paths:roots}); return require(entry).chromium
}
function browser(){
 return [process.env.CHROME_PATH, ...[process.env.ProgramFiles,process.env['ProgramFiles(x86)'],process.env.LOCALAPPDATA].filter(Boolean).flatMap(p=>[path.join(p,'Google','Chrome','Application','chrome.exe'),path.join(p,'Microsoft','Edge','Application','msedge.exe')]),'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','/usr/bin/google-chrome','/usr/bin/chromium'].find(p=>p&&fs.existsSync(p))
}
async function load(b,url,studio){
 for(let pass=0;pass<2;pass++){
  const page=await b.newPage({viewport:{width:1280,height:860},locale:'zh-CN',colorScheme:'light'});
  try{
   await page.goto(pathToFileURL(url).href,{waitUntil:'domcontentloaded',timeout});
   await page.waitForFunction(isStudio=>isStudio?['ready','error'].includes(window.geogebraStudio?.status):window.__ggbReady,studio,{timeout});
   if(studio&&pass===0&&await page.evaluate(()=>window.geogebraStudio.status==='error'&&!window.geogebraStudio.failedCommand&&/load timed out|network|failed to load/i.test(document.body.innerText))) {
     await page.close();continue
   }
   return page
  }catch(e){await page.close(); if(pass===1)throw Error('GeoGebra 引擎未能加载，检查网络。'+e.message)}
 }
}
async function verify(page){
 return page.evaluate(({commands,checks})=>{
    const g=window.ggbApplet,all=g.getAllObjectNames().slice().sort();
    if(!all.length)throw Error('未创建对象');
    for (const command of commands){
      const match=/^\s*([A-Za-z][A-Za-z0-9_]*)\s*(?:\([A-Za-z,\s]+\))?\s*=(?!=)/.exec(command);
      if(match && !g.exists(match[1]) && !all.some(n=>n.replace(/[{}]/g,'')===match[1]))throw Error('指令目标未创建或名称被改写 '+match[1])
    }
    const state={};const results=[];
    for(const c of checks){
      for(const k of Object.keys(c.set||{})){
        if(!g.exists(k))throw Error('无此滑块 '+k);
        if(!(k in state))state[k]=g.getValue(k);
      }
    }
    try{
      for(const c of checks){
        for(const [k,v] of Object.entries(state))g.setValue(k,v);
        for(const [k,v] of Object.entries(c.set||{}))g.setValue(k,v);
        const values={};
        for(const [k,v] of Object.entries({...c.set,...c.expect})){
          const actual=g.getValue(k);
          if(!g.exists(k)||!Number.isFinite(actual)||Math.abs(actual-v)>1e-7*Math.max(1,Math.abs(v)))throw Error(k+' 预期 '+v+'，实测 '+actual);
          values[k]=actual;
        }
        results.push(values)
      }
    }finally{for(const [k,v] of Object.entries(state))g.setValue(k,v)}
    return {objects:all,values:results}
 },{commands:spec.commands,checks:spec.checks})
}
(async()=>{
 const b=await localPlaywright().launch({executablePath:browser(),headless:true,chromiumSandbox:true});
 try{
   const page=await load(b,file('lesson.html'),true);
   const s=await page.evaluate(()=>({status:window.geogebraStudio.status,warnings:window.geogebraStudio.warnings,failed:window.geogebraStudio.failedCommand,info:document.body.innerText.slice(-500)}));
   requireOk(s.status==='ready','Studio '+JSON.stringify(s));
   if(spec.panel)await page.waitForSelector('#geo-slide:enabled',{timeout:4000});
   const data=await verify(page);
   await page.waitForTimeout(750);
   await page.screenshot({path:file('preview.png')});
   const report={engine:true,studio:s.status,studioWarnings:s.warnings,...data,roundtrip:false};
   if(native==='1'){
     const bytes=await page.evaluate(async()=>{
        const g=window.ggbApplet;
        return await new Promise((ok,fail)=>{
          const r=g.getBase64(ok);
          if(typeof r==='string'&&r)ok(r);else if(r?.then)r.then(ok,fail);
          setTimeout(()=>fail(Error('导出超时')),25000)
        })
     });
     requireOk(typeof bytes==='string' && bytes.startsWith('UEs'),'未取得 .ggb 压缩包');
     fs.writeFileSync(file('lesson.ggb'),Buffer.from(bytes,'base64'),{flag:'wx'});
     const blank=await load(b,path.resolve(__dirname,'../tools/page.html'),false);
     await blank.evaluate(b64=>window.ggbApplet.setBase64(b64),fs.readFileSync(file('lesson.ggb')).toString('base64'));
     await blank.waitForFunction(n=>window.ggbApplet.getObjectNumber()>=n,data.objects.length,{timeout:16000});
     await blank.waitForTimeout(600);
     const reread=await verify(blank);
     requireOk(JSON.stringify(data.objects)===JSON.stringify(reread.objects),'GGB 回读对象名不一致');
     report.roundtrip=true;report.reloadedValues=reread.values;
   }
   console.log(JSON.stringify(report))
 }finally{await b.close()}
})().catch(e=>{console.error(e.message);process.exitCode=1});
