// Replace precisely two upstream 1.8 MCP code fragments with the corresponding 1.9 fixes.
import assert from "node:assert/strict";
import {readFileSync,writeFileSync} from "node:fs";
import {fileURLToPath} from "node:url";
import {dirname,join} from "node:path";
const agent=dirname(fileURLToPath(import.meta.resolve("@earendil-works/pi-coding-agent")));
const agentRoot=join(agent,"..");
assert.equal(JSON.parse(readFileSync(join(agentRoot,"package.json"))).version,"1.8.0");
const mcp=dirname(fileURLToPath(import.meta.resolve("@earendil-works/pi-mcp")));
assert.equal(JSON.parse(readFileSync(join(mcp,"../package.json"))).version,"1.8.0");
function apply(path,pattern,replace){
 const file=join(mcp,path);
 const src=readFileSync(file,"utf8");
 assert.equal([...src.matchAll(new RegExp(pattern.source,"g"))].length,1,"unexpected upstream code: "+path);
 writeFileSync(file,src.replace(pattern,replace));
}
apply("oauth/callback.js",/const url = new URL\(rawUrl, this\.redirectUrl\);/,
 'if (!URL.canParse(rawUrl, this.redirectUrl)) { this.reply(response, 400, { ok: false, message: "Bad request" }); return; }\n        const url = new URL(rawUrl, this.redirectUrl);');
apply("transports/stdio.js",/child\.on\("close", \(\) => \{\s*this\.child = undefined;/,
 'child.on("close", () => {\n            if (!this.closed && USE_PROCESS_GROUPS) killProcessTree(child, "SIGTERM");\n            this.child = undefined;');
console.log("Applied two Pi 1.9 MCP fixes to installed Pi 1.8 dependency");
