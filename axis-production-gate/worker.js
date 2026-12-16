// Axis Production Gate V1. Public keys only; no uploads or customer data stored.
const POLICY="axis-post-v1", BRAND="5391ffb9e58090e8a72528371fffd58fb05f66d5b4a3cf14ff4dc67afce6db4b";
const KEYS={composer:"WOsIVTHiPUF0dFD+oNTlcn7w//qEJtL1bgd5twDzS7k=",reviewer:"oVECcd+6Rh/1cJtvNixpODd2kNWGMMeZfpqhJ3yHaOs="};
const CHECKS=["brief_fidelity","visual_quality","typography","exact_copy","brand_occurrences","no_unrequested_elements","mobile_legibility"];
const TEST={"technical":{"payload":"eyJhcnRpZmFjdF9zaGEyNTYiOiI2MDdhMTg4NDY1OGY1NDdiMjRiNjg5ZWFiMjc2MDc3NzgzMTM4MjViZjFiOWFhZjA0MzJjYzg2MWIyOGIzODQ4IiwiYnJhbmRfc2hhMjU2IjoiNTM5MWZmYjllNTgwOTBlOGE3MjUyODM3MWZmZmQ1OGZiMDVmNjZkNWI0YTNjZjE0ZmY0ZGM2N2FmY2U2ZGI0YiIsImJyaWVmX3NoYTI1NiI6IjlkZDZjZmQyMWMyZDE0YWYwZDg4ODA0ODU2MzA1NjA0MTA0NzkxNzQ3ZmIyODNjOWI1Njk1M2IzM2I0NDY3M2EiLCJkaW1lbnNpb25zIjpbMTA4MCwxMDgwXSwiaXNzdWVkX2F0IjoxNzk3Mzg1ODk5LCJtaXNzaW9uIjoiQ0FOQVJZLVRFU1QtT05MWSIsInBvbGljeSI6ImF4aXMtcG9zdC12MSIsInJvbGUiOiJjb21wb3NlciIsInRlY2huaWNhbF9wYXNzIjp0cnVlfQ==","signature":"37LH01lETFO8gvntfJ06hZmlzMOz1A0YtcGldqGMigveO3LAJ6UNJWsDqLcVY18aCnmENSBN/U2GPLUQ7B3/Cw=="},"review":{"payload":"eyJhcnRpZmFjdF9zaGEyNTYiOiI2MDdhMTg4NDY1OGY1NDdiMjRiNjg5ZWFiMjc2MDc3NzgzMTM4MjViZjFiOWFhZjA0MzJjYzg2MWIyOGIzODQ4IiwiYnJhbmRfc2hhMjU2IjoiNTM5MWZmYjllNTgwOTBlOGE3MjUyODM3MWZmZmQ1OGZiMDVmNjZkNWI0YTNjZjE0ZmY0ZGM2N2FmY2U2ZGI0YiIsImJyaWVmX3NoYTI1NiI6IjlkZDZjZmQyMWMyZDE0YWYwZDg4ODA0ODU2MzA1NjA0MTA0NzkxNzQ3ZmIyODNjOWI1Njk1M2IzM2I0NDY3M2EiLCJjaGVja3MiOnsiYnJhbmRfb2NjdXJyZW5jZXMiOnRydWUsImJyaWVmX2ZpZGVsaXR5Ijp0cnVlLCJleGFjdF9jb3B5Ijp0cnVlLCJtb2JpbGVfbGVnaWJpbGl0eSI6dHJ1ZSwibm9fdW5yZXF1ZXN0ZWRfZWxlbWVudHMiOnRydWUsInR5cG9ncmFwaHkiOnRydWUsInZpc3VhbF9xdWFsaXR5Ijp0cnVlfSwiZGltZW5zaW9ucyI6WzEwODAsMTA4MF0sImlzc3VlZF9hdCI6MTc5NzM4NTg5OSwibWlzc2lvbiI6IkNBTkFSWS1URVNULU9OTFkiLCJub3RlcyI6IlN5bnRoZXRpYyBzaWduYXR1cmUgdGVzdDsgbm90IGFuIGFydGlzdGljIGFwcHJvdmFsLiIsInBvbGljeSI6ImF4aXMtcG9zdC12MSIsInJldmlld2VyX2lkIjoic3ludGhldGljLWNhbmFyeSIsInJvbGUiOiJyZXZpZXdlciIsInRlY2huaWNhbF9wcm9vZl9zaGEyNTYiOiJiNDllYWM1NTE0ODA2MWViZGIyNTNlNDhhMmRhYzUzYmZlNmViYzQ0MDQ2MGRiMDRiNWM4ZmRkMjA2ZGZiNTZkIn0=","signature":"sHSCv9wy1QIS0ytxGDOUtdBUI9BS7Y+S2TI4C7PwNiLqzbEUz6VqVy0XR9MOsrIF9LFJ0ULPx3noejDR2r94CA=="}};
const assert=(ok,msg)=>{if(!ok)throw Error(msg)};
const bytes=s=>Uint8Array.from(atob(s),x=>x.charCodeAt(0));
const enc=new TextEncoder(),dec=new TextDecoder("utf-8",{fatal:true});
const hex=b=>Array.from(new Uint8Array(b),x=>x.toString(16).padStart(2,"0")).join("");
const sha=async s=>hex(await crypto.subtle.digest("SHA-256",enc.encode(s)));
const ishash=s=>typeof s==="string"&&/^[a-f0-9]{64}$/.test(s);
const exact=(o,ks)=>o&&typeof o==="object"&&!Array.isArray(o)&&Object.keys(o).sort().join(",")===ks.slice().sort().join(",");
async function signed(role,p){
 assert(exact(p,["payload","signature"])&&typeof p.payload==="string"&&p.payload.length<=22000&&typeof p.signature==="string"&&p.signature.length===88,"invalid proof");
 const msg=bytes(p.payload), sig=bytes(p.signature);assert(msg.length<=16000&&sig.length===64,"invalid signature length");
 const key=await crypto.subtle.importKey("raw",bytes(KEYS[role]),{name:"Ed25519"},false,["verify"]);
 assert(await crypto.subtle.verify({name:"Ed25519"},key,sig,msg),"invalid signature");
 const c=JSON.parse(dec.decode(msg));assert(c.role===role&&c.policy===POLICY,"invalid role or policy");return c;
}
async function verify(e,test=false){
 assert(exact(e,["technical","review"]),"two proofs required");
 const c=await signed("composer",e.technical),r=await signed("reviewer",e.review);
 assert(c.technical_pass===true&&c.brand_sha256===BRAND&&ishash(c.artifact_sha256)&&ishash(c.brief_sha256),"technical gate failed");
 assert(typeof c.mission==="string"&&/^[A-Za-z0-9_-]{1,64}$/.test(c.mission),"invalid mission");
 assert(test?c.mission==="CANARY-TEST-ONLY":!c.mission.toUpperCase().startsWith("CANARY"),"test proof cannot release");
 assert([[1080,1080],[1080,1350],[1200,1200]].some(d=>JSON.stringify(d)===JSON.stringify(c.dimensions)),"invalid dimensions");
 for(const k of ["policy","mission","artifact_sha256","brief_sha256","brand_sha256","dimensions"])assert(JSON.stringify(c[k])===JSON.stringify(r[k]),"proof mismatch");
 assert(r.technical_proof_sha256===await sha(JSON.stringify({payload:e.technical.payload,signature:e.technical.signature})),"technical proof changed");
 assert(exact(r.checks,CHECKS)&&CHECKS.every(k=>r.checks[k]===true),"review rejected or incomplete");
 assert(typeof r.notes==="string"&&r.notes.trim().length>=15&&r.notes.length<=1000&&typeof r.reviewer_id==="string"&&r.reviewer_id.length>=2&&r.reviewer_id.length<=80,"review notes or identity missing");
 const now=Math.floor(Date.now()/1000);assert(Number.isSafeInteger(c.issued_at)&&Number.isSafeInteger(r.issued_at)&&r.issued_at>=c.issued_at,"invalid review time");
 if(!test)assert(r.issued_at<=now+300&&c.issued_at>=now-30*86400,"expired or future proof");
 return {status:test?"TEST_ONLY":"PASS",policy:POLICY,mission:c.mission,artifact_sha256:c.artifact_sha256,brand_sha256:BRAND};
}
async function body(req){const reader=req.body?.getReader();assert(reader,"body required");let n=0,parts=[];while(true){const {value,done}=await reader.read();if(done)break;n+=value.length;if(n>40000){await reader.cancel();throw Error("body too large")}parts.push(value)}const all=new Uint8Array(n);let offset=0;for(const p of parts){all.set(p,offset);offset+=p.length}return JSON.parse(dec.decode(all))}
const response=(o,status=200)=>Response.json(o,{status,headers:{"Cache-Control":"no-store","X-Content-Type-Options":"nosniff"}});
async function selftest(){
 const tests={};try{tests.valid=(await verify(TEST,true)).status==="TEST_ONLY"}catch(e){tests.valid=false;tests.error=e.message}
 for(const [name,e,test] of [["canary_not_release",TEST,false],["missing_review",{technical:TEST.technical},true],["tampered_signature",{technical:TEST.technical,review:{...TEST.review,signature:"A".repeat(88)}},true]]){try{await verify(e,test);tests[name]=false}catch(e){tests[name]=true}}
 return response({status:Object.values(tests).every(x=>x===true)?"PASS":"FAIL",tests,scope:"synthetic signature test only"});
}
export default {async fetch(req){const p=new URL(req.url).pathname;
 if(req.method==="GET"&&p==="/health")return response({service:"axis-production-gate",policy:POLICY,mode:"signed-proof-only",brand_sha256:BRAND});
 if(req.method==="GET"&&p==="/selftest")return selftest();
 if(req.method==="POST"&&p==="/canary/verify"){try{return response(await verify(await body(req),true))}catch(e){return response({status:"BLOCKED",reason:String(e.message).slice(0,120)},422)}}
 if(req.method!=="POST"||p!=="/verify")return response({status:"NOT_FOUND"},404);
 try{return response(await verify(await body(req)))}catch(e){return response({status:"BLOCKED",reason:String(e.message).slice(0,120)},422)}
}};
