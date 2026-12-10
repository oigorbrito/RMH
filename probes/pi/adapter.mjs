// Actual Pi 1.8 SDK adapter: offline fixtures or loopback-only OpenRouter simulation.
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
const args=process.argv.slice(2);
const simAt=args.indexOf("--openrouter-simulator");
const upstreamAt=args.indexOf("--upstream");

async function runFixture(){
 const continuationFixture=req.task==="Continuation fixture";
 assert.ok(req.previous===null || continuationFixture&&req.previous==="answer.txt");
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
  ?(resuming?SessionManager.open(readFileSync("session-path.txt","utf8")):SessionManager.create(cwd,join(cwd,"sessions")))
  :SessionManager.inMemory(cwd);
 const {session}=await createAgentSession({cwd,agentDir,modelRuntime:runtime,model:runtime.getModel("faux",req.model),sessionManager,settingsManager,resourceLoader,tools:["write"],thinkingLevel:"off"});
 try{
  if(resuming){assert.equal(readFileSync("answer.txt","utf8"),"partial");assert.ok(session.messages.some(m=>m.role==="user"));}
  await session.prompt(resuming?"Finish the continuation fixture":req.task);
  if(pausing)writeFileSync("session-path.txt",sessionManager.getSessionFile());
  assert.equal(faux.state.callCount,2);
  assert.equal(readFileSync("answer.txt","utf8"),answer);
  writeFileSync("trajectory.json",JSON.stringify(session.messages));
  return {artifact:"answer.txt",cost:"1/10",status:pausing?"running":"completed"};
 }finally{session.dispose();}
}

function plainDecimal(value){
 const text=String(value);
 if(!/[eE]/.test(text))return text;
 const [mantissa,exponentText]=text.toLowerCase().split("e");
 const exponent=Number(exponentText),sign=mantissa.startsWith("-")?"-":"";
 const unsigned=mantissa.replace(/^[+-]/,"");
 const point=unsigned.indexOf(".");
 const digits=unsigned.replace(".","");
 const position=(point<0?unsigned.length:point)+exponent;
 if(position<=0)return sign+"0."+"0".repeat(-position)+digits;
 if(position>=digits.length)return sign+digits+"0".repeat(position-digits.length);
 return sign+digits.slice(0,position)+"."+digits.slice(position);
}

async function runOpenRouter(){
 const ROOT=fileURLToPath(new URL("../../",import.meta.url));
 const config=JSON.parse(readFileSync(join(ROOT,"data/openrouter-profiles-2026-12-10.json"),"utf8"));
 const profile=config.models[req.model];
 if(!profile||args[simAt+1]===undefined||args[upstreamAt+1]!==profile.upstream)throw new Error("unapproved simulator profile or upstream");
 if(req.previous!==null)throw new Error("OpenRouter simulation supports clean starts only");
 // The shared Python validator is mirrored here with strict numeric-loopback URL parsing;
 // no DNS names, proxy settings, external endpoint, or credential source are accepted.
 const endpoint=new URL(args[simAt+1]);
 if(endpoint.protocol!=="http:"||!new Set(["127.0.0.1","::1"]).has(endpoint.hostname)||!/^\/[a-zA-Z0-9_/-]+$/.test(endpoint.pathname)||endpoint.pathname!=="/api/v1"||endpoint.username||endpoint.password||endpoint.search||endpoint.hash||!endpoint.port)
  throw new Error("OpenRouter simulator URL must be loopback");
 const cwd=process.cwd(),agentDir=join(cwd,".pi-agent");
 const runtime=await ModelRuntime.create({authPath:join(agentDir,"auth.json"),modelsPath:null,modelsStore:new InMemoryModelsStore(),allowModelNetwork:false});
 const base=runtime.getModel("openrouter",req.model);
 if(!base)throw new Error("Pi 1.8 SDK OpenRouter catalog model unavailable");
 await runtime.setRuntimeApiKey("openrouter","rmh-local-simulator-no-secret");
 await runtime.refresh({allowNetwork:false});
 const routed={...base,id:profile.canonical_slug,baseUrl:endpoint.toString().replace(/\/$/,""),compat:{...base.compat,openRouterRouting:{order:[profile.upstream],only:[profile.upstream],allow_fallbacks:false,require_parameters:true,data_collection:"deny"}}};
 let providerFailed=false;
 const requireReportedCost=message=>{
  if(message?.usage?.cost?.totalFromProvider!==true){providerFailed=true;throw new Error("provider-reported usage missing; spend unknown");}
 };
 const guardStream=original=> (model,context,options)=>{
  if(providerFailed)throw new Error("OpenRouter provider call blocked after failure; automatic retry disabled");
  const source=original(model,context,options);
  return {
   async *[Symbol.asyncIterator](){
    try{
     for await(const event of source){
      if(event.type==="done")requireReportedCost(event.message);
      if(event.type==="error")providerFailed=true;
      yield event;
     }
    }catch(error){providerFailed=true;throw error;}
   },
   async result(){try{const message=await source.result();requireReportedCost(message);return message;}catch(error){providerFailed=true;throw error;}}
  };
 };
 runtime.stream=guardStream(runtime.stream.bind(runtime));
 runtime.streamSimple=guardStream(runtime.streamSimple.bind(runtime));
 const settingsManager=SettingsManager.inMemory();
 const resourceLoader=new DefaultResourceLoader({cwd,agentDir,settingsManager,noExtensions:true,noSkills:true,noPromptTemplates:true,noThemes:true});
 await resourceLoader.reload();
 const sessionManager=SessionManager.inMemory(cwd);
 const {session}=await createAgentSession({cwd,agentDir,modelRuntime:runtime,model:routed,sessionManager,settingsManager,resourceLoader,tools:["write"],thinkingLevel:"off"});
 try{
  await session.prompt(req.task);
  const assistants=session.messages.filter(m=>m.role==="assistant"&&m.usage);
  if(assistants.length!==2||assistants.some(m=>m.stopReason==="error"))throw new Error("incomplete or unexpected Pi simulator response");
  if(assistants.some(m=>m.usage.cost?.totalFromProvider!==true||!Number.isFinite(m.usage.cost.total)||m.usage.cost.total<=0))throw new Error("provider-reported usage missing; spend unknown");
  if(readFileSync("answer.txt","utf8")!=="correct")throw new Error("simulated tool call did not create the expected file");
  const usage={input_tokens:0,output_tokens:0,cache_read_tokens:0,cache_write_tokens:0,reasoning_tokens:0,reported_cost_usd:"0"};
  let totalCost=0;
  for(const message of assistants){
   const u=message.usage;
   for(const [dest,source] of [["input_tokens","input"],["output_tokens","output"],["cache_read_tokens","cacheRead"],["cache_write_tokens","cacheWrite"],["reasoning_tokens","reasoning"]]){
    const count=u[source];if(!Number.isSafeInteger(count)||count<0)throw new Error("invalid Pi token usage");usage[dest]+=count;
   }
   totalCost+=u.cost.total;
  }
  usage.reported_cost_usd=plainDecimal(totalCost);
  const cost=plainDecimal(totalCost);
  if(Number(cost)>Number(req.cap.split("/")[0])/Number(req.cap.split("/")[1]||1))throw new Error("provider cost exceeded reserved cap");
  writeFileSync("trajectory.json",JSON.stringify(session.messages));
  return {artifact:"answer.txt",cost,status:"completed",usage};
 }finally{session.dispose();}
}

let result;
if(simAt>=0){
 if(upstreamAt<0||args.length!==4)throw new Error("invalid OpenRouter simulator arguments");
 result=await runOpenRouter();
}else{
 if(upstreamAt>=0||args.length!==0)throw new Error("upstream requires simulator mode");
 result=await runFixture();
}
console.log(JSON.stringify(result));
