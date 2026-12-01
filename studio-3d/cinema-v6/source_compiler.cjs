const fs=require('fs'),path=require('path'),crypto=require('crypto'),ts=require('/workspace/axis100-v2/shotcraft/template/node_modules/typescript');
const P='/tmp/axis-cinema-v6',S='/workspace/axis100-v2', map={'video-shotcraft':'shotcraft','opus-motion-library':'opus','marketing-videos':'marketing'};
const manifest=JSON.parse(fs.readFileSync(S+'/manifest.json'));const selected=new Set(JSON.parse(fs.readFileSync(S+'/selection-30.json')).items.map(x=>x.id));
const h=b=>crypto.createHash('sha256').update(b).digest('hex');const git=b=>crypto.createHash('sha1').update(Buffer.concat([Buffer.from('blob '+b.length+'\0'),b])).digest('hex');
const textKeys=new Set(['text','title','subtitle','label','headline','caption','description','name','motto','s','heading','body','message','brand','copy','word','line1','line2','eyebrow','content','valueText','tagline']);
const assetRe=/\.(png|jpg|jpeg|webp|mp4|mov|webm|glb|gltf|svg|wav|mp3)$/i;
function scan(x){
 const [repo,rel,sha]=x.source;const p=path.join(S,map[repo],rel),b=fs.readFileSync(p);if(git(b)!==sha)throw Error('original hash mismatch '+x.id);
 const source=b.toString(),sf=ts.createSourceFile(rel,source,ts.ScriptTarget.Latest,true,ts.ScriptKind.TSX);if(sf.parseDiagnostics.length)throw Error('source parse '+x.id);
 let slots=[];
 function add(n,kind,value,start=n.getStart(sf),end=n.getEnd()){
  if(typeof value!=='string'||!value.trim()||value.length>350)return;
  const id=kind+'-'+String(slots.length+1).padStart(3,'0');slots.push({id,kind,default:value,start,end});
 }
 function visit(n){
  if(ts.isStringLiteral(n)||ts.isNoSubstitutionTemplateLiteral(n)){
   const v=n.text,p=n.parent;
   if(ts.isImportDeclaration(p)||ts.isExportDeclaration(p)||ts.isLiteralTypeNode(p)||ts.isExternalModuleReference(p))return;
   if(/^#[0-9a-f]{3,8}$/i.test(v))add(n,'color',v);
   else if(assetRe.test(v)&&!/^https?:/.test(v)&&(ts.isCallExpression(p)&&p.expression.getText(sf)==='staticFile'||ts.isJsxAttribute(p)&&p.name.getText(sf)==='src'||ts.isPropertyAssignment(p)&&['src','image','imageSrc','photo','video','asset'].includes(p.name.getText(sf))))add(n,'asset',v);
   else if(ts.isPropertyAssignment(p)&&textKeys.has(p.name.getText(sf).replace(/['"]/g,''))||ts.isJsxAttribute(p)&&textKeys.has(p.name.getText(sf))||ts.isJsxExpression(p)&&ts.isJsxElement(p.parent))add(n,'text',v);
  }else if(ts.isJsxText(n)){
   const v=n.getText(sf).trim();if(v&&/[a-zA-Z\u00C0-\uFFFF]/.test(v))add(n,'jsxText',v);
  }else if(ts.isCallExpression(n)&&n.expression.getText(sf)==='useCurrentFrame'&&n.arguments.length===0){
   slots.push({id:'frame-'+String(slots.length+1).padStart(3,'0'),kind:'speed',default:1,start:n.getStart(sf),end:n.getEnd(),expression:n.getText(sf)});
  }
  ts.forEachChild(n,visit);
 }
 visit(sf);
 return {id:x.id,repo,rel,sourceGitSha:sha,sourceSHA256:h(b),selected:selected.has(x.id),slots,source,diagnostics:sf.parseDiagnostics.length};
}
function compile(row,params){
 const keys=new Set(row.slots.map(s=>s.id));for(const k of Object.keys(params))if(!keys.has(k))throw Error('unknown slot '+k);
 let edits=[];
 for(const s of row.slots){
  if(!(s.id in params))continue;const v=params[s.id];let code;
  if(s.kind==='speed'){if(typeof v!=='number'||!Number.isFinite(v)||v<.25||v>2)throw Error('speed');code='Math.floor('+s.expression+' * '+v+')';}
  else {if(typeof v!=='string'||v.length>350||v.includes('\0'))throw Error('string');if(s.kind==='color'&&!/^#[0-9a-f]{3,8}$/i.test(v))throw Error('color');if(s.kind==='asset'&&(!assetRe.test(v)||v.startsWith('/')||v.includes('..')||/^https?:/.test(v)))throw Error('asset');code=s.kind==='jsxText'||(row.source[s.start-1]==='='&&['"',"'"].includes(row.source[s.start]))?'{'+JSON.stringify(v)+'}':JSON.stringify(v);}
  edits.push({...s,code});
 }
 let out=row.source;
 for(const s of edits.sort((a,b)=>b.start-a.start))out=out.slice(0,s.start)+s.code+out.slice(s.end);
 const parsed=ts.createSourceFile(row.rel,out,ts.ScriptTarget.Latest,true,ts.ScriptKind.TSX);
 if(parsed.parseDiagnostics.length)throw Error('invalid compiled source '+row.id+': '+parsed.parseDiagnostics.map(x=>x.messageText).join(';'));
 return out;
}
function main(){
 const rows=manifest.items.map(scan);const output=rows.map(({source,...r})=>({...r,status:'schema_indexed',commercial:'HOLD',slot_count:r.slots.length}));
 fs.writeFileSync(P+'/original-registry.json',JSON.stringify(output,null,2));let variants=[];
 for(const row of rows){
  const A={},B={};
  // Keep changes targeted: a single visible text/color and original frame mapping per component.
  const t=row.slots.find(s=>(s.kind==='text'||s.kind==='jsxText')&&/[a-zA-Z]{3}/.test(s.default)&&s.default.length>=5);
  const colors=row.slots.filter(s=>s.kind==='color').filter(s=>s.default.length===7);
  if(t){A[t.id]='AXIS STUDIO';B[t.id]='NOVA STUDIO';}
  if(colors.length){A[colors[0].id]='#9dffcf';B[colors[0].id]='#ffb775';}
  const speed=row.slots.find(s=>s.kind==='speed');if(speed){A[speed.id]=1;B[speed.id]=.78;}
  try{
   const a=compile(row,A),b=compile(row,B);const dir=path.join(P,'source-variants',row.id);fs.mkdirSync(dir,{recursive:true});fs.writeFileSync(dir+'/A.tsx',a);fs.writeFileSync(dir+'/B.tsx',b);fs.writeFileSync(dir+'/params.json',JSON.stringify({A,B},null,2));
   variants.push({id:row.id,selected:row.selected,slots:row.slots.length,changed:h(a)!==h(b),A:h(a),B:h(b),sourceSHA256:row.sourceSHA256,params:{A,B},status:'compile_only'});
  }catch(e){variants.push({id:row.id,error:String(e),status:'failed_compile'});}
 }
 fs.writeFileSync(P+'/source-variants-report.json',JSON.stringify(variants,null,2));console.log(JSON.stringify({sourceHashes:rows.length,selected:rows.filter(x=>x.selected).length,slots:rows.reduce((a,x)=>a+x.slots.length,0),compiled:variants.filter(x=>x.status==='compile_only').length,different:variants.filter(x=>x.changed).length,failed:variants.filter(x=>x.error),noChanges:variants.filter(x=>x.status==='compile_only'&&!x.changed).map(x=>x.id)}));
}
if(require.main===module)main();module.exports={scan,compile};