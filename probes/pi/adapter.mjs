// Offline integration of actual Pi 1.8 SDK. No native router selected.
import assert from "node:assert/strict";
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { createRequire } from "node:module";
process.env.PI_OFFLINE="1";
const require=createRequire(import.meta.url);
const entry=require.resolve("@earendil-works/pi-coding-agent");
const manifest=JSON.parse(readFileSync(join(entry,"../../package.json"),"utf8"));
assert.equal(manifest.version,"1.8.0");
const {createAgentSession,ModelRuntime,SessionManager,SettingsManager,DefaultResourceLoader}=await import("@earendil-works/pi-coding-agent");
const {fauxProvider,fauxAssistantMessage,fauxToolCall,InMemoryModelsStore}=await import("@earendil-works/pi-ai");
const req=JSON.parse(readFileSync(0,"utf8"));
assert.equal(req.harness,"pi@1.8.0");
assert.equal(req.previous,null);
assert.ok(["fixture-cheap","fixture-strong"].includes(req.model));
const [num,den="1"]=req.cap.split("/");
assert.ok(Number(num)/Number(den)>=0.1);
const cwd=process.cwd(),agentDir=join(cwd,".pi-agent");
const runtime=await ModelRuntime.create({authPath:join(agentDir,"auth.json"),modelsPath:null,modelsStore:new InMemoryModelsStore(),allowModelNetwork:false});
const faux=fauxProvider({models:[{id:"fixture-cheap"},{id:"fixture-strong"}]});
runtime.registerNativeProvider(faux.provider);
await runtime.refresh({allowNetwork:false});
const answer=req.model==="fixture-cheap"?"wrong":"correct";
faux.setResponses([fauxAssistantMessage(fauxToolCall("write",{path:"answer.txt",content:answer}),{stopReason:"toolUse"}),fauxAssistantMessage("Submitted")]);
const settingsManager=SettingsManager.inMemory();
const resourceLoader=new DefaultResourceLoader({cwd,agentDir,settingsManager,noExtensions:true,noSkills:true,noPromptTemplates:true,noThemes:true});
await resourceLoader.reload();
const {session}=await createAgentSession({cwd,agentDir,modelRuntime:runtime,model:runtime.getModel("faux",req.model),sessionManager:SessionManager.inMemory(cwd),settingsManager,resourceLoader,tools:["write"],thinkingLevel:"off"});
try{
 await session.prompt(req.task);
 assert.equal(faux.state.callCount,2);
 assert.equal(readFileSync("answer.txt","utf8"),answer);
 writeFileSync("trajectory.json",JSON.stringify(session.messages));
 console.log(JSON.stringify({artifact:"answer.txt",cost:"1/10",status:"completed"}));
}finally{session.dispose();}
