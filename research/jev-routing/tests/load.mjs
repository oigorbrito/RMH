const { createJiti } = await import("file:///C:/Users/igorb/.pi/agent/install/releases/1.9.0/node_modules/jiti/lib/jiti.mjs");
const NM = "C:/Users/igorb/.pi/agent/install/releases/1.9.0/node_modules";
export const jiti = createJiti(import.meta.url, {
  interopDefault: true,
  alias: {
    "@earendil-works/pi-coding-agent": `${NM}/@earendil-works/pi-coding-agent/dist/index.js`,
    "@earendil-works/pi-ai/providers/all": `${NM}/@earendil-works/pi-ai/dist/providers/all.js`,
    "@earendil-works/pi-ai/compat": `${NM}/@earendil-works/pi-ai/dist/compat.js`,
    "@earendil-works/pi-ai": `${NM}/@earendil-works/pi-ai/dist/index.js`,
    "@earendil-works/pi-agent-core": `${NM}/@earendil-works/pi-agent-core/dist/index.js`,
    "@earendil-works/pi-tui": `${NM}/@earendil-works/pi-tui/dist/index.js`,
    "typebox": `${NM}/typebox/build/index.mjs`,
  },
});
export const TC = "C:/Users/igorb/.pi/agent/npm/node_modules/@foliox/transparent-compact-pi/extensions/index.ts";
export const SP = "C:/Users/igorb/.pi/agent/git/github.com/NVlabs/SoL-Pi/src/sol-pi/extensions/observation-pack/index.ts";
