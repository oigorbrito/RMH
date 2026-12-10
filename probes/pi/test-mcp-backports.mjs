import assert from "node:assert/strict";
import {request} from "node:http";
import {OAuthCallbackServer} from "@earendil-works/pi-mcp/oauth";
import {StdioTransport} from "@earendil-works/pi-mcp";
import {mkdtempSync,readFileSync,rmSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
const callback=await OAuthCallbackServer.listen({timeoutMs:2000});
try {
 const url=new URL(callback.redirectUrl);
 const status=await new Promise((resolve,reject)=>{
  const req=request({hostname:url.hostname,port:url.port,path:"http://[",method:"GET"},res=>{res.resume();res.on("end",()=>resolve(res.statusCode));});
  req.on("error",reject);req.end();
 });
 assert.equal(status,400);
 const wait=callback.waitForCallback("fixture-state");
 const good=await fetch(callback.redirectUrl+"?state=fixture-state&code=fixture-code");
 assert.equal(good.status,200);
 assert.equal((await wait).code,"fixture-code");
} finally {await callback.close();}
const dir=mkdtempSync(join(tmpdir(),"rmh-mcp-"));
const pidfile=join(dir,"pid");
let pid;
const parent='const {spawn}=require("node:child_process");const fs=require("node:fs");const p=spawn(process.execPath,["-e","setInterval(()=>{},1000)"],{stdio:"ignore"});fs.writeFileSync(process.argv[1],String(p.pid));process.exit(0);';
const transport=new StdioTransport({command:process.execPath,args:["-e",parent,pidfile],inheritEnv:false});
try{
 await transport.start();
 for(let i=0;i<100;i++){try{pid=Number(readFileSync(pidfile,"utf8"));break;}catch{await new Promise(r=>setTimeout(r,20));}}
 assert.ok(pid>0);
 let stopped=false;
 for(let i=0;i<100;i++){
  try{const stat=readFileSync("/proc/"+pid+"/stat","utf8");if(stat.split(") ")[1][0]==="Z"){stopped=true;break;}}catch(e){if(e.code==="ENOENT"){stopped=true;break;}throw e;}
  await new Promise(r=>setTimeout(r,20));
 }
 assert.ok(stopped,"MCP helper survived spontaneous wrapper exit");
}finally{
 await transport.close();
 if(pid)try{process.kill(pid,"SIGKILL");}catch{}
 rmSync(dir,{recursive:true,force:true});
}
console.log("MCP 1.9 backport regressions passed");
