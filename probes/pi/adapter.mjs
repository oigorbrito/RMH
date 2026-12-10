// Offline integration of actual Pi 1.8 SDK. No native router selected.
import assert from "node:assert/strict";
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
process.env.PI_OFFLINE="1";
const entry=fileURLToPath(import.meta.resolve("@earendil-works/pi-coding-agent"));
const manifest=JSON.parse(readFileSync(join(entry,"../../package.json"),"utf8"));
assert.equal(manifest.version,"1.8.0");
const {createAgentSession,ModelRuntime,SessionManager,SettingsManager,DefaultResourceLoader}=await import("@earendil-works/pi-coding-agent");
const {fauxProvider,fauxAssistantMessage,fauxToolCall,InMemoryModelsStore}=await import("@earendil-works/pi-ai");
const req=JSON.parse(readFileSync(0,"utf8"));
assert.equal(req.harness,"pi@1.8.0");
const continuationFixture=req.task==="Continuation fixture";
assert.ok(req.previous===null || continuationFixture && req.previous==="answer.txt");
const resuming=req.previous!==null;
const pausing=continuationFixture&&!resuming;
assert.ok(["fixture-cheap","fixture-strong"].includes(req.model));
const [num,den="1"]=req.cap.split("/");
assert.ok(Number(num)/Number(den)>=0.1);
const cwd=process.cwd(),agentDir=join(cwd,".pi-agent");
const runtime=await ModelRuntime.create({authPath:join(agentDir,"auth.json"),modelsPath:null,modelsStore:new InMemoryModelsStore(),allowModelNetwork:false});
const faux=fauxProvider({models:[{id:"fixture-cheap"},{id:"fixture-strong"}]});
runtime.registerNativeProvider(faux.provider);
await runtime.refresh({allowNetwork:false});
const answer=pausing?"partial":continuationFixture?"correct":req.model==="fixture-cheap"?"wrong":"correct";
faux.setResponses([fauxAssistantMessage(fauxToolCall("write",{path:"answer.txt",content:answer}),{stopReason:"toolUse"}),fauxAssistantMessage("Submitted")]);
const settingsManager=SettingsManager.inMemory();
const resourceLoader=new DefaultResourceLoader({cwd,agentDir,settingsManager,noExtensions:true,noSkills:true,noPromptTemplates:true,noThemes:true});
await resourceLoader.reload();
const sessionManager=continuationFixture
 ? (resuming ? SessionManager.open(readFileSync("session-path.txt","utf8")) : SessionManager.create(cwd,join(cwd,"sessions")))
 : SessionManager.inMemory(cwd);
const {session}=await createAgentSession({cwd,agentDir,modelRuntime:runtime,model:runtime.getModel("faux",req.model),sessionManager,settingsManager,resourceLoader,tools:["write"],thinkingLevel:"off"});
try{
 if(resuming){
  assert.equal(readFileSync("answer.txt","utf8"),"partial");
  assert.ok(session.messages.some(m=>m.role==="user"));
 }
 await session.prompt(resuming?"Finish the continuation fixture":req.task);
 if(pausing)writeFileSync("session-path.txt",sessionManager.getSessionFile());
 assert.equal(faux.state.callCount,2);
 assert.equal(readFileSync("answer.txt","utf8"),answer);
 writeFileSync("trajectory.json",JSON.stringify(session.messages));
 console.log(JSON.stringify({artifact:"answer.txt",cost:"1/10",status:pausing?"running":"completed"}));
}finally{session.dispose();}
