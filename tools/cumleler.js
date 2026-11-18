// Baykuşun önceden seslendirilecek sabit cümlelerini toplar.
// Kullanım: node tools/cumleler.js > tools/cumleler.json   (önce: sh build.sh)
// Uygulamanın kendi metinlerini ve hazır masal motorunu kullanır; böylece metin değişince liste de değişir.
const fs = require("fs"), vm = require("vm"), path = require("path");
const html = fs.readFileSync(path.join(__dirname, "..", "docs", "index.html"), "utf8");
const code = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]).join("\n");

const stub = new Proxy(function(){}, {get:(t, p) => p === Symbol.iterator ? undefined : p === Symbol.toPrimitive ? () => "" : stub, apply:() => stub, construct:() => stub, set:() => true});
const ctx = {console, TextEncoder, URL, Math, JSON, Date, Promise, Set, Map, Array, Object, String, Number, Uint8Array, DataView, Error,
  document:stub, localStorage:{getItem:() => null, setItem(){}, removeItem(){}}, navigator:{language:"tr", userAgent:"node"},
  location:{hash:"", pathname:"/", search:""}, history:stub, setInterval:() => 0, setTimeout:() => 0, clearTimeout(){}, requestAnimationFrame:() => 0,
  fetch:() => new Promise(() => {}), btoa:s => Buffer.from(s, "binary").toString("base64"), atob:s => Buffer.from(s, "base64").toString("binary")};
ctx.window = ctx;

const collect = `
;(function(){
  const out = {tr:new Set(), en:new Set()};
  for (const lang of ["tr", "en"]){
    const add = x => { if (typeof x === "string" && x.trim()) out[lang].add(x.replace(/\\s+/g, " ").trim()); };
    const walk = v => { if (typeof v === "string") add(v); else if (Array.isArray(v)) v.forEach(walk); else if (v && typeof v === "object") Object.values(v).forEach(walk); };
    const t = KT[lang];
    walk(t);
    // seçenek adları: tek başına, "X!" ve sayılırken kullanılan biçimler
    const forms = (x, style) => {
      add(x); add(x + "!");
      if (lang === "en"){ add(x + ","); add("or " + x + "?"); }
      else if (style === "or"){ add(x + ","); add("ya da " + x + "?"); }
      else { add(x + " " + qm(x) + ","); add("yoksa " + x + " " + qm(x) + "?"); }
    };
    Object.keys(HEROES).filter(k => k !== "ozel").forEach(k => { forms(HEROES[k][lang].label, "q"); add(t.qName(HEROES[k][lang].noun)); forms(HEROES[k][lang].def, "q"); });
    NAMES[lang].forEach(n => forms(n, "q"));
    Object.keys(POWERS).forEach(k => forms(POWERS[k][lang].label, "q"));
    Object.keys(WORLDS).forEach(k => { const w = world(k, lang); forms(w.label, "q"); add(t.pzIntro(w.helper)); });
    forms(t.a.yes, "q"); forms(t.a.no, "q"); forms(t.newOne, "q"); forms(t.home, "q");
    // hazır masal motorunun seçenekleri, yeni kelimeleri ve masal sonu dersleri
    const P = PZT[lang]; ["countSay","odd","shadow","pattern","add","memory","star","skipped"].forEach(k => add(P[k])); P.praise.forEach(add);
    const kinds = [[null], ["ask","explore","brave"], ["power","friends","think"], ["share","sing","listen"]];
    Object.keys(WORLDS).forEach(wk => Object.keys(POWERS).forEach(pk => {
      const st = {lang, hero:{name:"Zz", world:wk, power:pk, traits:[], e:"x", noun:"x", colorAdj:"x"}};
      for (let n = 0; n < 4; n++) kinds[n].forEach(kind => {
        const ch = offlineChapter(st, n, kind ? {kind, label:"x"} : null);
        (ch.choices || []).forEach(c => forms(c.label, "or"));
        if (ch.word && ch.word.w && !/Zz/.test(ch.word.m)) add(t.word(ch.word.w, ch.word.m));
        if (ch.moral) add(ch.moral);
      });
    }));
  }
  globalThis.__out = {tr:[...out.tr].sort(), en:[...out.en].sort()};
})();`;
vm.createContext(ctx);
try { vm.runInContext(code + collect, ctx, {filename:"app.js"}); }
catch (e){ console.error("hata:", e.message); process.exit(1); }
const o = ctx.__out;
o.tr = o.tr.filter(x => !/Zz/.test(x)); o.en = o.en.filter(x => !/Zz/.test(x));
process.stdout.write(JSON.stringify(o, null, 1));
console.error(`tr ${o.tr.length}, en ${o.en.length}`);
