// Test the actual upstream published example, not a local reimplementation.
// Only the model registry/classifier response is scripted; no credentials/network.
import assert from "node:assert/strict";
import { readFileSync, mkdtempSync, copyFileSync, rmSync } from "node:fs";
import { createHash } from "node:crypto";
import { pathToFileURL, fileURLToPath } from "node:url";
import { join } from "node:path";
import { tmpdir } from "node:os";

const entry=fileURLToPath(import.meta.resolve("@earendil-works/pi-coding-agent"));
const example=join(entry,"../../examples/extensions/jev-router.ts");
const hash=createHash("sha1").update(`blob ${readFileSync(example).length}\0`).update(readFileSync(example)).digest("hex");
assert.equal(hash,"78130dd1c42f3897da0e1814db1c856071d097df");
const temp=mkdtempSync(join(tmpdir(),"rmh-native-router-"));
let install;
try {
  const file=join(temp,"jev-router.mts");
  copyFileSync(example,file);
  ({default: install}=await import(pathToFileURL(file)));
} finally {
  rmSync(temp,{recursive:true,force:true});
}
let def;
install({registerVirtualModel: x=> { def=x; }});
assert.equal(def.id,"auto");
let calls=0,complex=.8,hasClassifier=true;
const ctx={modelRegistry:{
 find:(provider,id)=>({provider,id}),
 findOfType:()=>hasClassifier?{id:"fixture-classifier"}:undefined,
 classify:async()=>{calls++;return {stopReason:"stop",answers:{complexity:{type:"choice",probabilities:{complex}}}};},
}};
const user={role:"user",content:"fix task"};
const req={reason:"user",thinkingLevel:"low",messages:[user]};
const planning=await def.route(req,ctx);
assert.equal(planning.model.id,"gpt-5.6-sol");
assert.equal(calls,1);
const continuation={...req,reason:"continuation",state:planning.state,messages:[user,{role:"toolResult",toolName:"write",isError:true}]};
assert.equal((await def.route(continuation,ctx)).model.id,"gpt-5.6-sol");
const implement=await def.route({...continuation,messages:[user,{role:"toolResult",toolName:"write",isError:false}]},ctx);
assert.equal(implement.model.id,"gpt-5.6-luna");
assert.equal((await def.route({...req,state:implement.state},ctx)).model.id,"gpt-5.6-luna");
assert.equal((await def.route({...req,reason:"direct"},ctx)).model.id,"gpt-5.6-luna");
assert.equal(calls,1);
complex=.49;
assert.equal((await def.route(req,ctx)).model.id,"gpt-5.6-terra");
assert.equal(calls,2);
hasClassifier=false;
assert.equal((await def.route(req,ctx)).model.id,"gpt-5.6-terra");
assert.equal(calls,2);
console.log("Pi upstream native Jev policy: PASS (scripted registry, no inference)");
