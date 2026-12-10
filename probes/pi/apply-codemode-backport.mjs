// Selective replacement from published upstream 1.9 tarballs, not a second tool subsystem.
import assert from "node:assert/strict";
import {readFileSync,writeFileSync,copyFileSync,cpSync,rmSync} from "node:fs";
import {fileURLToPath} from "node:url";
import {dirname,join} from "node:path";
const root=dirname(fileURLToPath(import.meta.resolve("@earendil-works/pi-coding-agent")));
const source=process.argv[2], library=process.argv[3], mcpSource=process.argv[4];
assert.equal(JSON.parse(readFileSync(join(root,"../package.json"))).version,"1.8.0");
assert.equal(JSON.parse(readFileSync(join(source,"package.json"))).version,"1.9.0");
assert.equal(JSON.parse(readFileSync(join(library,"package.json"))).version,"1.9.0");
// npm's hoisted sibling is resolved by the actual host, not an extra copy.
assert.equal(JSON.parse(readFileSync(join(mcpSource,"package.json"))).version,"1.9.0");
const mcp=dirname(fileURLToPath(import.meta.resolve("@earendil-works/pi-mcp")));
assert.equal(JSON.parse(readFileSync(join(mcp,"../package.json"))).version,"1.8.0");
// Exact upstream module and export change; retain the already validated MCP lifecycle patches.
for(const name of ["input-schema.js","input-schema.d.ts","index.js","index.d.ts"])copyFileSync(join(mcpSource,"dist",name),join(mcp,name));
const installed=dirname(fileURLToPath(import.meta.resolve("@earendil-works/pi-codemode")));
const dest=join(installed,"..");
assert.equal(JSON.parse(readFileSync(join(dest,"package.json"))).version,"1.8.0");
rmSync(join(dest,"dist"),{recursive:true});
cpSync(join(library,"dist"),join(dest,"dist"),{recursive:true});
copyFileSync(join(library,"package.json"),join(dest,"package.json"));
for(const name of ["extensions/codemode/index","extensions/codemode/tool","extensions/codemode/execute","extensions/tool-search/tool"]){
 for(const suffix of [".js",".d.ts"])copyFileSync(join(source,"dist",name+suffix),join(root,name+suffix));
}
for(const name of ["codemode.md"])copyFileSync(join(source,"docs",name),join(root,"../docs",name));
function replace(path,pattern,replacement){
 const file=join(root,path),src=readFileSync(file,"utf8");
 assert.equal([...src.matchAll(new RegExp(pattern.source,"g"))].length,1,"unexpected upstream code: "+path);
 writeFileSync(file,src.replace(pattern,replacement));
}
replace("core/agent-session.js",/parameters: definition\.parameters,\s*promptGuidelines: definition\.promptGuidelines,/,
 "parameters: definition.parameters,\n            outputSchema: definition.outputSchema,\n            promptGuidelines: definition.promptGuidelines,");
replace("core/settings-defaults.js",/inlineBudget: 3000,/, "inlineBudget: 0,");
console.log("Installed upstream Codemode 1.9 with matched host extensions on Pi 1.8 SDK");
