// Actual Pi 1.9 SDK adapter: offline fixtures or loopback-only OpenRouter simulation.
import assert from "node:assert/strict";
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
process.env.PI_OFFLINE="1";
const entry=fileURLToPath(import.meta.resolve("@earendil-works/pi-coding-agent"));
const manifest=JSON.parse(readFileSync(join(entry,"../../package.json"),"utf8"));
assert.equal(manifest.version,"1.9.0");
const {createAgentSession,ModelRuntime,SessionManager,SettingsManager,DefaultResourceLoader}=await import("@earendil-works/pi-coding-agent");
const {fauxProvider,fauxAssistantMessage,fauxToolCall,InMemoryModelsStore}=await import("@earendil-works/pi-ai");
const req=JSON.parse(readFileSync(0,"utf8"));
assert.equal(req.harness,"pi@1.9.0");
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
 let answer="correct";
 if(pausing)answer="partial";
 else if(!continuationFixture&&req.model==="fixture-cheap")answer="wrong";
 faux.setResponses([fauxAssistantMessage(fauxToolCall("write",{path:"answer.txt",content:answer}),{stopReason:"toolUse"}),fauxAssistantMessage("Submitted")]);
 const settingsManager=SettingsManager.inMemory();
 const resourceLoader=new DefaultResourceLoader({cwd,agentDir,settingsManager,noExtensions:true,noSkills:true,noPromptTemplates:true,noThemes:true});
 await resourceLoader.reload();
 let sessionManager=SessionManager.inMemory(cwd);
 if(continuationFixture&&resuming)sessionManager=SessionManager.open(readFileSync("session-path.txt","utf8"));
 else if(continuationFixture)sessionManager=SessionManager.create(cwd,join(cwd,"sessions"));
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
 if(position<=0)return `${sign}0.${"0".repeat(-position)}${digits}`;
 if(position>=digits.length)return sign+digits+"0".repeat(position-digits.length);
 return `${sign}${digits.slice(0,position)}.${digits.slice(position)}`;
}

function sumDecimalStrings(values){
 const normalized=values.map(value=>plainDecimal(value));
 const scale=Math.max(0,...normalized.map(value=>(value.split(".")[1]||"").length));
 const total=normalized.reduce((sum,value)=>{
  const negative=value.startsWith("-");
  const digits=value.replace(/^[+-]/,"").replace(".","");
  const fraction=(value.split(".")[1]||"").length;
  const scaled=BigInt(digits)*10n**BigInt(scale-fraction);
  return sum+(negative?-scaled:scaled);
 },0n);
 const negative=total<0n,absolute=(negative?-total:total).toString().padStart(scale+1,"0");
 const integer=scale?absolute.slice(0,-scale):absolute;
 const decimal=scale?absolute.slice(-scale).replace(/0+$/ ,""):"";
 return `${negative?"-":""}${integer}${decimal?`.${decimal}`:""}`;
}

function rationalNumber(value){
 if(typeof value!=="string")throw new Error("invalid request reservation");
 const parts=value.split("/");
 const result=parts.length===2?Number(parts[0])/Number(parts[1]):Number(value);
 if(!Number.isFinite(result)||result<=0)throw new Error("invalid request reservation");
 return result;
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
 const limits=req.request_limits;
 if(!limits||!Number.isSafeInteger(limits.max_input_tokens_per_call)||!Number.isSafeInteger(limits.max_output_tokens_per_call)||
    !Number.isSafeInteger(limits.max_calls_per_attempt)||!Number.isSafeInteger(limits.max_concurrency)||limits.max_concurrency!==1)
  throw new Error("explicit request limits required");
 const requestReserve=rationalNumber(limits.request_reserve_usd),attemptCap=rationalNumber(req.cap);
 if(!Number.isFinite(requestReserve)||requestReserve<=0||!Number.isFinite(attemptCap)||
    requestReserve*limits.max_calls_per_attempt>attemptCap)throw new Error("request reservations exceed attempt cap");
 const cwd=process.cwd(),agentDir=join(cwd,".pi-agent");
 const runtime=await ModelRuntime.create({authPath:join(agentDir,"auth.json"),modelsPath:null,modelsStore:new InMemoryModelsStore(),allowModelNetwork:false});
 const base=runtime.getModel("openrouter",req.model);
 if(!base)throw new Error("Pi 1.9 SDK OpenRouter catalog model unavailable");
 await runtime.setRuntimeApiKey("openrouter","rmh-local-simulator-no-secret");
 await runtime.refresh({allowNetwork:false});
 const routed={...base,id:profile.canonical_slug,maxTokens:limits.max_output_tokens_per_call,
  baseUrl:endpoint.toString().replace(/\/$/,""),compat:{...base.compat,openRouterRouting:{order:[profile.upstream],only:[profile.upstream],allow_fallbacks:false,require_parameters:true,data_collection:"deny"}}};
 let providerFailed=false,callsReserved=0,reservedTotal=0,inFlight=0,priorOverrun=false;
 const requestRows=[];
 const requireReportedCost=message=>{
  if(message?.usage?.cost?.totalFromProvider!==true){providerFailed=true;throw new Error("provider-reported usage missing; spend unknown");}
 };
 const count=value=>{if(!Number.isSafeInteger(value)||value<0)throw new Error("provider token usage missing or invalid; spend unknown");return value;};
 const finishRequest=(message,reservation)=>{
  requireReportedCost(message);
  const u=message.usage,cacheRead=count(u.cacheRead),cacheWrite=count(u.cacheWrite),input=count(u.input),output=count(u.output),reasoning=count(u.reasoning);
  const promptTotal=input+cacheRead+cacheWrite,cost=message.usage.cost.total;
  if(!Number.isFinite(cost)||cost<=0)throw new Error("provider-reported usage missing; spend unknown");
  const reasons=[];
  if(cost>requestReserve){priorOverrun=true;reasons.push("request_cost_over_reservation");}
  if(promptTotal>limits.max_input_tokens_per_call)reasons.push("reported_input_tokens_over_limit");
  if(output>limits.max_output_tokens_per_call)reasons.push("reported_output_tokens_over_limit");
  if(reasoning>output)reasons.push("reasoning_tokens_exceed_output_tokens");
  const tools=(message.content||[]).filter(part=>part.type==="toolCall").length;
  requestRows.push({input_tokens:input,output_tokens:output,cache_read_tokens:cacheRead,cache_write_tokens:cacheWrite,
   reasoning_tokens:reasoning,prompt_tokens_total:promptTotal,tool_calls:tools,
   input_payload_bytes:reservation.inputBytes,cost_usd:plainDecimal(cost),limit_violations:reasons});
  reservation.finished=true;inFlight--;
 };
 const guardStream=original=> (model,context,options)=>{
  if(providerFailed)throw new Error("OpenRouter provider call blocked after failure; automatic retry disabled");
  let reservation=null,released=false;
  const release=()=>{if(!released&&reservation){released=true;if(!reservation.finished)inFlight--;}};
  const onPayload=async(payload,payloadModel)=>{
   const transformed=await options?.onPayload?.(payload,payloadModel);
   const finalPayload=transformed??payload;
   if(inFlight>=limits.max_concurrency)throw new Error("request concurrency limit reached");
   if(callsReserved>=limits.max_calls_per_attempt)throw new Error("maximum provider calls per attempt reached");
   if(priorOverrun)throw new Error("prior per-request reservation overrun");
   const outputLimit=finalPayload.max_tokens??finalPayload.max_completion_tokens;
   if(outputLimit!==limits.max_output_tokens_per_call)throw new Error("output token limit missing or changed");
   const inputPayload=JSON.stringify({messages:finalPayload.messages,tools:finalPayload.tools??[]});
   const inputBytes=Buffer.byteLength(inputPayload,"utf8");
   if(inputBytes>limits.max_input_tokens_per_call)throw new Error("input token preflight limit exceeded");
   if(reservedTotal+requestReserve>attemptCap)throw new Error("request reservation exceeds attempt cap");
   reservation={index:callsReserved,inputBytes,finished:false};callsReserved++;reservedTotal+=requestReserve;inFlight++;
   return finalPayload;
  };
  const guardedOptions={...options,maxTokens:limits.max_output_tokens_per_call,maxRetries:0,onPayload};
  const source=original(model,context,guardedOptions);
  const record=message=>{if(!reservation)throw new Error("request was not reserved before dispatch");if(!reservation.finished)finishRequest(message,reservation);};
  return {
   async *[Symbol.asyncIterator](){
    try{
     for await(const event of source){
      if(event.type==="done")record(event.message);
      if(event.type==="error"){providerFailed=true;release();}
      yield event;
     }
    }catch(error){providerFailed=true;release();throw error;}
    finally{release();}
   },
   async result(){try{const message=await source.result();record(message);return message;}catch(error){providerFailed=true;release();throw error;}finally{release();}}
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
  if(assistants.length!==requestRows.length||assistants.length<1||assistants.some(m=>m.stopReason==="error"))throw new Error("incomplete or unexpected Pi simulator response");
  if(assistants.some(m=>m.usage.cost?.totalFromProvider!==true||!Number.isFinite(m.usage.cost.total)||m.usage.cost.total<=0))throw new Error("provider-reported usage missing; spend unknown");
  if(readFileSync("answer.txt","utf8")!=="correct")throw new Error("simulated tool call did not create the expected file");
  const fields=["input_tokens","output_tokens","cache_read_tokens","cache_write_tokens","reasoning_tokens"];
  const usage=Object.fromEntries(fields.map(field=>[field,requestRows.reduce((sum,row)=>sum+row[field],0)]));
  usage.reported_cost_usd=sumDecimalStrings(requestRows.map(row=>row.cost_usd));
  usage.requests=requestRows;
  const cost=usage.reported_cost_usd;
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
