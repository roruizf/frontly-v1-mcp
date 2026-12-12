// Extracts the block registry (editor property panel) and action step definitions from the Frontly V1 bundle.
// Usage: node tools/extract_blocks.js research/frontly-v1-editor-main.*.js > docs/blocks/catalog.json
// Output: {blocks:{Component:{properties}}, actions:{TYPE:{label,description,fields}}, metrics}
const fs = require("fs"), vm = require("vm");
const src = fs.readFileSync(process.argv[2], "utf8");
const REG_NAME = process.argv[3] || "apn";
const regStart = src.indexOf(REG_NAME + "={Switch:{componentId:");
if (regStart < 0) throw new Error("registry not found");

function scanExpr(i) { // from i (start of an expression) to the top-level ',' or ';'
  let d = 0, q = null;
  for (let k = i; k < src.length; k++) {
    const c = src[k];
    if (q) { if (c === "\\") { k++; continue; } if (c === q) q = null; continue; }
    if (c === '"' || c === "'" || c === "`") { q = c; continue; }
    if ("{[(".includes(c)) d++;
    else if ("}])".includes(c)) { if (d === 0) return src.slice(i, k); d--; }
    else if ((c === "," || c === ";") && d === 0) return src.slice(i, k);
  }
}
function findDef(name) { // closest definition before the registry: [,;{}(var )]name=
  const re = new RegExp("(?:[,;{}]|var |let |const )" + name.replace(/\$/g, "\\$") + "=(?!=)", "g");
  let best = -1, m;
  while ((m = re.exec(src))) { if (m.index < regStart) best = m.index + m[0].length; }
  if (best < 0) { re.lastIndex = 0; m = re.exec(src); if (m) best = m.index + m[0].length; }
  return best < 0 ? null : scanExpr(best);
}
const helpers = {
  Te: (a, b) => Object.assign(a, b),
  Le: { Z: (o, k, v) => ((o[k] = v), o) },
  b: { Z: (a) => Array.from(a || []) },
  p: { Z: (a) => a },
  ru: new Proxy({
    // lodash get with default: lets step definitions such as GOOGLE call .map() on a missing value
    get: (o, path, d) => { let v = o; for (const k of String(path).split(".")) { v = v == null ? undefined : v[k]; } return v === undefined ? d : v; },
  }, { get: (t, k) => t[k] || (() => undefined) }),
  of: { jsx: () => null, jsxs: () => null, Fragment: null },
};
const ctx = vm.createContext({ ...helpers, console, Object, Array, JSON, Math, Number, String, Boolean, Date, RegExp, Error, Symbol, Map: globalThis.Map, Set });
const regExpr = scanExpr(regStart + REG_NAME.length + 1);
const stub = () => new Proxy(function () {}, { get: (t, k) => (k === Symbol.iterator ? [][Symbol.iterator] : undefined) });
const state = {};
function define(name, depth = 0) { // evaluates the definition of `name`, resolving dependencies recursively
  if (state[name]) return; state[name] = "pending";
  const def = depth > 60 ? null : findDef(name);
  if (def == null) { ctx[name] = stub(); state[name] = "stub"; return; }
  for (let i = 0; i < 300; i++) {
    try { vm.runInContext(`var ${name} = (${def});`, ctx); state[name] = "ok"; return; }
    catch (e) {
      const m = /^(\S+) is not defined/.exec(e.message);
      if (m && !state[m[1]]) { define(m[1], depth + 1); continue; }
      if (process.env.DBG) console.error("STUB", name, e.message.slice(0, 100));
      ctx[name] = stub(); state[name] = "stub"; return;
    }
  }
}
for (let i = 0; i < 2000; i++) {
  try { ctx.__R = vm.runInContext("(" + regExpr + ")", ctx); break; }
  catch (e) { const m = /^(\S+) is not defined/.exec(e.message); if (!m || state[m[1]]) throw e; define(m[1]); }
}
const KEEP = ["id", "key", "label", "section", "componentId", "type", "defaultValue", "required", "hint", "sectionHint", "requiresSheet", "wizard", "advanced", "isAction"];
const clean = (v) => (typeof v === "function" ? "(function)" : v);
const out = {};
for (const [comp, def] of Object.entries(ctx.__R || {})) {
  const res = (def && (def.resources || def.properties)) || [];
  out[comp] = {
    componentId: def && def.componentId,
    properties: (Array.isArray(res) ? res : []).filter((r) => r && typeof r === "object").map((r) => {
      const o = {};
      for (const k of KEEP) if (r[k] !== undefined) o[k] = clean(r[k]);
      if (Array.isArray(r.options)) o.options = r.options.filter(Boolean).map((x) => (typeof x === "object" ? (x.value ?? x.id) : x));
      if (r.displayCondition) o.showIf = r.displayCondition.toString().replace(/^function\s*\(\w*\)\s*\{\s*return\s*/, "").replace(/\}$/, "").replace(/\(0,ru\.get\)\((\w),"([\w.]+)"\)/g, "$1.$2").slice(0, 160);
      return o;
    }),
  };
}

// ---- action steps: NAME=function(t){return{label:"..",description:"..",type:"X"
const props = (res) => (Array.isArray(res) ? res : []).filter((r) => r && typeof r === "object").map((r) => {
  const o = {};
  for (const k of KEEP) if (r[k] !== undefined) o[k] = clean(r[k]);
  if (Array.isArray(r.options)) o.options = r.options.filter(Boolean).map((x) => (typeof x === "object" ? (x.value ?? x.id) : x));
  if (r.displayCondition) o.showIf = r.displayCondition.toString().replace(/^function\s*\(\w*\)\s*\{\s*return\s*/, "").replace(/\}$/, "").replace(/\(0,ru\.get\)\((\w),"([\w.]+)"\)/g, "$1.$2").slice(0, 160);
  return o;
});
const actions = {};
const reStep = /[,;{}]([A-Za-z$_]{2,4})=function\([\w,]*\)\{(?:var [^;]{0,600};)?return ?(?:[^]{0,700}?\],)?\{label:"[^"]*",[^]{0,500}?type:"([A-Z_]+)"/g;
let m;
const argStub = new Proxy([], { get: (t, k) => (k in Array.prototype ? t[k].bind(t) : k === "length" ? 0 : k === Symbol.toPrimitive ? () => "" : argStub) });
while ((m = reStep.exec(src))) {
  const [, fname, type] = m;
  if (actions[type]) continue;
  define(fname);
  try {
    let r;
    for (let i = 0; i < 50; i++) {
      try { r = ctx[fname](...Array(8).fill(argStub)); break; }
      catch (e) { const mm = /^(\S+) is not defined/.exec(e.message); if (!mm || state[mm[1]]) throw e; define(mm[1]); }
    }
    actions[type] = { label: r.label, description: r.description, category: r.category, fields: props(r.fields || r.resources) };
  } catch (e) { actions[type] = { error: e.message.slice(0, 100) }; }
}
process.stdout.write(JSON.stringify({ blocks: out, actions, metrics: vm.runInContext("typeof Eon!=='undefined'?Eon:null", (define("Eon"), ctx)) }, null, 1));
