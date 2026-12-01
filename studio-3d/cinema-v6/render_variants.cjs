const fs=require('fs'),path=require('path'),crypto=require('crypto'),cp=require('child_process');
const P='/tmp/axis-cinema-v6',group=process.argv[2],variant=process.argv[3],root=path.join(P,'staged',variant,group,group==='shotcraft'?'template':'');
const {bundle}=require(root+'/node_modules/@remotion/bundler'),{selectComposition,renderStill,renderMedia,openBrowser}=require(root+'/node_modules/@remotion/renderer');
const reg=JSON.parse(fs.readFileSync(P+'/original-registry.json')),map={shotcraft:'video-shotcraft',opus:'opus-motion-library',marketing:'marketing-videos'};
const rows=reg.filter(x=>x.repo===map[group]&&x.selected&&!['axis-009','axis-038','axis-049'].includes(x.id));
const out=P+'/remotion-tests';fs.mkdirSync(out,{recursive:true});const browserExecutable='/tmp/axis-browser/chrome-headless-shell-linux64/chrome-headless-shell';
const hash=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const log=j=>fs.appendFileSync(out+'/'+group+'-'+variant+'.jsonl',JSON.stringify(j)+'\n');
(async()=>{let b;try{
 const args={entryPoint:root+'/src/axis-root.tsx',onProgress:()=>{},webpackOverride:c=>({...c,cache:false,optimization:{...c.optimization,concatenateModules:false}})};
 if(fs.existsSync(root+'/public'))args.publicDir=root+'/public';const serveUrl=await bundle(args);console.log('BUNDLED',group,variant);
 b=await openBrowser('chrome',{browserExecutable,chromiumOptions:{gl:'angle'},logLevel:'error'});
 for(const x of rows){
  try{
   const opts={serveUrl,id:x.id,puppeteerInstance:b,browserExecutable,chromiumOptions:{gl:'angle'},logLevel:'error',timeoutInMilliseconds:25000};
   const comp=await selectComposition(opts);const f=Math.min(comp.durationInFrames-1,Math.max(0,Math.floor(comp.durationInFrames*.63)));
   const dest=out+'/'+x.id+'-'+variant+'.png';
   await renderStill({...opts,composition:comp,frame:f,scale:.5,output:dest,imageFormat:'png',inputProps:comp.defaultProps||{}});
   let record={id:x.id,variant,ok:true,frame:f,sha256:hash(dest),duration:comp.durationInFrames,still:true};
   if(variant==='A'&&['axis-003','axis-005','axis-006','axis-015','axis-055','axis-056','axis-100'].includes(x.id)){
    const mp=out+'/'+x.id+'-native.mp4';await renderMedia({...opts,composition:comp,codec:'h264',outputLocation:mp,frameRange:[Math.max(0,f-6),Math.min(comp.durationInFrames-1,f+5)],scale:2/3,concurrency:2,crf:18,muted:true,x264Preset:'veryfast',overwrite:true,inputProps:comp.defaultProps||{}});
    cp.execFileSync('ffmpeg',['-v','error','-xerror','-i',mp,'-f','null','-']);record.excerpt={file:path.basename(mp),sha256:hash(mp)};
   }
   log(record);console.log('OK',x.id,variant);
  }catch(e){log({id:x.id,variant,ok:false,error:String(e).slice(0,600)});console.log('FAIL',x.id,variant,String(e).slice(0,150))}
 }
 }finally{if(b)await b.close({silent:true})}})().catch(e=>{console.error(e);process.exit(1)});
