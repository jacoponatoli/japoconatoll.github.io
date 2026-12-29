/* LATENT POETRY — il motore.
   SmolLM2-135M-Instruct (HuggingFaceTB, licenza Apache 2.0) fatto girare per intero nel browser.
   Una riga entra nella macchina, sei operazioni la lavorano da dentro:
   discard     si scrive con le parole che la macchina scarta
   levels      la macchina viene fermata a ogni livello e fatta parlare da li'
   map         le parole della riga si muovono da un livello all'altro
   infiltrate  si aggiunge una parola estranea a meta' strada, senza che la macchina la legga
   cut         si spengono dei livelli
   drift       ogni parola scivola su quella che le sta piu' vicina
   La pagina chiede una parola alla volta: il motore non corre mai da solo. */
const LENS = 30 * 576 * 576 + 30 * 576 * 18 * 4 + 30 * 576 * 4;
const N = 30, D = 576, H = 9, K = 3, d = 64, F = 1536, V = 49152, MAX = 320;
let X, P = {}, words, ids, rank, f32, u8, ok, tmp, lensQ, lensS, lensB, NL;
const f16 = h => { const s = h & 32768 ? -1 : 1, e = h >> 10 & 31, m = h & 1023; return e ? s * 2 ** (e - 25) * (1024 + m) : s * m * 2 ** -24; };
const views = () => { f32 = new Float32Array(X.memory.buffer); u8 = new Uint8Array(X.memory.buffer); };
const alloc = n => { const p = X.alloc(n) >>> 0; if (!p) throw Error("memory"); views(); return p; };

/* scarica un pezzo: controlla che sia intero, e se la copia tenuta dal browser e' guasta la butta e lo riprende dalla rete */
async function part(url, size, at, seen) {
  let c = null; try { c = await caches.open("latent-poetry-3"); } catch (e) {}
  let why;
  for (let go = 0; go < 4; go++) {
    let n = 0;
    try {
      let r = null; if (c && !go) try { r = await c.match(url); } catch (e) {}
      const kept = !!r; if (!r) r = await fetch(url, go ? { cache: "reload" } : {});
      if (!r.ok) throw Error(r.status);
      const put = b => { if (n + b.length > size) throw Error("too long"); u8.set(b, at + n); n += b.length; seen(n); };
      if (r.body && r.body.getReader) { const g = r.body.getReader(); for (;;) { const { done, value } = await g.read(); if (done) break; put(value); } } else put(new Uint8Array(await r.arrayBuffer()));
      if (n !== size) throw Error(n + " of " + size);
      if (c && !kept) try { await c.put(url, new Response(u8.slice(at, at + size))); } catch (e) {}
      return;
    } catch (e) { why = e; if (c) try { await c.delete(url); } catch (_) {} await new Promise(f => setTimeout(f, 600 * (go + 1))); }
  }
  throw Error(url + ": " + why.message);
}
async function text(url, as) { let why; for (let go = 0; go < 3; go++) try { const r = await fetch(url, go ? { cache: "reload" } : {}); if (!r.ok) throw Error(r.status); return await r[as](); } catch (e) { why = e; await new Promise(f => setTimeout(f, 600)); } throw Error(url + ": " + why.message); }
async function load() {
  const [ix, wd, wa] = await Promise.all([text("m/index.json", "json"), text("m/words.json", "json"), text("m/k.wasm", "arrayBuffer")]);
  X = (await WebAssembly.instantiate(wa, {})).instance.exports;
  const base = alloc(ix.size), all = ix.size + LENS, C = 20 * 2 ** 20; NL = 0; let o = 0;
  try { caches.delete("latent-poetry-1"); } catch (e) {}
  const seen = n => postMessage({ load: (o + n) / all, mb: all / 1e6 });
  for (let i = 0; i < ix.parts; i++) { const n = Math.min(C, ix.size - i * C); await part("m/" + i + ".bin", n, base + o, seen); o += n; }
  for (const [k, [at, n]] of Object.entries(ix.idx)) {
    if (/\.[dms]$/.test(k)) { const p = alloc(n * 4), h = new Uint16Array(X.memory.buffer, base + at, n); for (let i = 0; i < n; i++) f32[(p >> 2) + i] = f16(h[i]); P[k] = p; }
    else P[k] = base + at;
  }
  const lp = alloc(LENS); await part("m/lens.bin", LENS, lp, seen);
  lensQ = lp; lensS = lp + N * D * D; lensB = (lensS >> 2) + N * D * D / 32;
  tmp = { x: alloc(F * 4), y: alloc(F * 4), z: alloc(F * 4), l: alloc(V * 4) };
  words = wd.v; NL = words.indexOf("Ċ"); ids = new Map(words.map((w, i) => [w, i])); rank = new Map(wd.m.map((m, i) => [m, i]));
  // restano fuori cifre, codice e alfabeti che il modello spezza in frammenti illeggibili
  ok = words.map((w, i) => i > 16 && (w === "Ċ" || /^Ġ?[A-Za-zÃ©¨¬²¹¡³ºª]+$/.test(w) && !/^Ġ?[ÃÂ]$/.test(w) && !/[a-z][A-Z]/.test(w) && !/^Ġ?[A-Z]{2,}$/.test(w) || /^(Ġ?['’]?(s|t|re|ve|m|ll|d)|[,.;:?!]|Ġ—|')$/.test(w)) && !BAD.test(w.replace("Ġ", "")));
}
const BAD = /^(http|https|www|href|div|px|html|css|json|github)$/i;

// parole ⇄ numeri
const b2u = (() => { const o = []; let n = 0; for (let b = 0; b < 256; b++) o[b] = String.fromCharCode(b > 32 && b < 127 || b > 160 && b < 173 || b > 173 ? b : 256 + n++); return o; })();
const u2b = new Map(b2u.map((c, b) => [c, b]));
const enc = s => { const out = [];
  for (const w of s.match(/'(?:s|t|re|ve|m|ll|d)| ?\p{L}+|\p{N}| ?[^\s\p{L}\p{N}]+|\s+(?!\S)|\s+/gu) || []) {
    let t = [...new TextEncoder().encode(w)].map(b => b2u[b]);
    while (t.length > 1) { let r = 1 / 0, j = -1; for (let i = 0; i < t.length - 1; i++) { const q = rank.get(t[i] + " " + t[i + 1]); if (q < r) { r = q; j = i; } } if (j < 0) break; t.splice(j, 2, t[j] + t[j + 1]); }
    for (const q of t) out.push(ids.get(q) ?? 0);
  } return out; };
const bytes = i => [...words[i]].map(c => u2b.get(c));
const dec = a => new TextDecoder().decode(new Uint8Array(a.flatMap(bytes)));

const mv = (n, r, c, x, y) => X.mv4(P[n + ".q"], P[n + ".d"], P[n + ".m"], r, c, x, y);
const inv = Float64Array.from({ length: d / 2 }, (_, i) => 1 / 100000 ** (2 * i / d));
function norm(x, w, to) { let s = 0; for (let i = 0; i < D; i++) s += x[i] * x[i]; s = 1 / Math.sqrt(s / D + 1e-5); w >>= 2; to >>= 2; for (let i = 0; i < D; i++) f32[to + i] = x[i] * s * f32[w + i]; }
class World {
  constructor() { this.n = 0; this.k = Array.from({ length: N }, () => new Float32Array(MAX * K * d)); this.v = Array.from({ length: N }, () => new Float32Array(MAX * K * d)); this.R = new Float32Array((N + 1) * D); }
  /* upto: fin dove salire; skip: livelli spenti; add: [livello, numeri da aggiungere] */
  step(id, { upto = N, skip, add } = {}) {
    const x = new Float32Array(D), t = this.n, e = P["E.s"] >> 2, q8 = new Int8Array(X.memory.buffer, P["E.q"] + id * D, D);
    for (let i = 0; i < D; i++) x[i] = q8[i] * f32[e + id * 18 + (i >> 5)];
    const cs = new Float32Array(d / 2), sn = new Float32Array(d / 2); for (let i = 0; i < d / 2; i++) { cs[i] = Math.cos(t * inv[i]); sn[i] = Math.sin(t * inv[i]); }
    const rot = (a, h) => { for (let j = 0; j < h; j++) for (let i = 0; i < d / 2; i++) { const p = j * d + 2 * i, u = a[p], w = a[p + 1]; a[p] = u * cs[i] - w * sn[i]; a[p + 1] = u * sn[i] + w * cs[i]; } };
    this.R.set(x, 0); const { x: Xp, y: Yp, z: Zp } = tmp, y = Yp >> 2, z = Zp >> 2, w = new Float32Array(t + 1), o = new Float32Array(D);
    for (let l = 0; l < upto; l++) { if (skip && skip.has(l + 1)) { this.R.set(x, (l + 1) * D); continue; } const b = "blk." + l + ".";
      norm(x, P[b + "attn_norm.weight"], Xp);
      mv(b + "attn_q.weight", D, D, Xp, Yp); const q = f32.slice(y, y + D); rot(q, H);
      mv(b + "attn_k.weight", K * d, D, Xp, Yp); const k = f32.slice(y, y + K * d); rot(k, K); this.k[l].set(k, t * K * d);
      mv(b + "attn_v.weight", K * d, D, Xp, Yp); this.v[l].set(f32.subarray(y, y + K * d), t * K * d);
      const kk = this.k[l], vv = this.v[l]; o.fill(0);
      for (let h = 0; h < H; h++) { const g = (h / 3 | 0) * d, a = h * d; let mx = -1e9, sm = 0;
        for (let j = 0; j <= t; j++) { let s = 0; const p = j * K * d + g; for (let i = 0; i < d; i++) s += q[a + i] * kk[p + i]; w[j] = s /= 8; if (s > mx) mx = s; }
        for (let j = 0; j <= t; j++) sm += w[j] = Math.exp(w[j] - mx);
        for (let j = 0; j <= t; j++) { const s = w[j] / sm, p = j * K * d + g; for (let i = 0; i < d; i++) o[a + i] += s * vv[p + i]; } }
      f32.set(o, Xp >> 2); mv(b + "attn_output.weight", D, D, Xp, Yp); for (let i = 0; i < D; i++) x[i] += f32[y + i];
      norm(x, P[b + "ffn_norm.weight"], Xp); mv(b + "ffn_gate.weight", F, D, Xp, Yp); mv(b + "ffn_up.weight", F, D, Xp, Zp);
      for (let i = 0; i < F; i++) { const g = f32[y + i]; f32[z + i] *= g / (1 + Math.exp(-g)); }
      mv(b + "ffn_down.weight", D, F, Zp, Yp); for (let i = 0; i < D; i++) x[i] += f32[y + i];
      if (add && l === add[0]) for (let i = 0; i < D; i++) x[i] += add[1][i];
      this.R.set(x, (l + 1) * D); }
    this.n++;
  }
  votes(l = N) { const x = this.R.subarray(l * D, l * D + D);
    if (l === N) norm(x, P["output_norm.weight"], tmp.x);
    else { let s = 0; for (const v of x) s += v * v; s = 1 / Math.sqrt(s / D + 1e-5); f32.set(x.map(v => v * s), tmp.x >> 2);
      X.mv8(lensQ + l * D * D, lensS + l * D * 18 * 4, D, D, tmp.x, tmp.y); const y = tmp.y >> 2, w = P["output_norm.weight"] >> 2, o = tmp.x >> 2, k = lensB + l * D; for (let i = 0; i < D; i++) f32[o + i] = (f32[y + i] + f32[k + i]) * f32[w + i]; } X.mv8(P["E.q"], P["E.s"], V, D, tmp.x, tmp.l); const z = f32.slice(tmp.l >> 2, (tmp.l >> 2) + V);
    let m = -1e9, s = 0; for (const v of z) if (v > m) m = v; for (const v of z) s += Math.exp(v - m); s = m + Math.log(s); for (let i = 0; i < V; i++) z[i] -= s; return z; }
}

const HEAD = "A poem:\n\n", read = line => [...enc(HEAD), ...enc(line.trim().slice(0, 300)).slice(-120), NL];
const isWord = i => /\p{L}/u.test(words[i]), long = i => /\p{L}{3}/u.test(words[i]);
let st = null;

function rules(z, poem, hard) {
  for (let i = 0; i < V; i++) if (!ok[i]) z[i] = -1e9;
  for (const i of new Set(poem.filter(long))) z[i] -= hard;
  if (poem.length < 3 || poem.slice(-3).includes(NL)) z[NL] = -1e9;
  if (!poem.length || !isWord(poem.at(-1))) for (const p of ",.;:?!'") z[ids.get(p)] = -1e9;
}
const best = z => { let b = 0; for (let i = 1; i < V; i++) if (z[i] > z[b]) b = i; return b; };
const order = z => Array.from({ length: V }, (_, i) => i).filter(i => z[i] > -1e8).sort((p, q) => z[q] - z[p]);
function draw(z, temp) { const o = order(z).slice(0, 40), w = o.map(i => Math.exp((z[i] - z[o[0]]) / temp)); let r = Math.random() * w.reduce((a, b) => a + b); for (let j = 0; j < o.length; j++) if ((r -= w[j]) <= 0) return o[j]; return o[0]; }
function gap(u0, w0) { const g = new Float32Array((N + 1) * D); for (let l = 0; l <= N; l++) { const u = u0.subarray(l * D, l * D + D), w = w0.subarray(l * D, l * D + D); let s = 0, t = 0; for (let i = 0; i < D; i++) { s += u[i] * u[i]; t += w[i] * w[i]; } s = Math.sqrt(s / D) || 1; t = Math.sqrt(t / D) || 1; for (let i = 0; i < D; i++) g[l * D + i] = u[i] / s - w[i] / t; } return g; }
const run = (w, a, o) => { for (const i of a) w.step(i, o); };

/* la direzione di una parola: la differenza fra frasi che la contengono e frasi neutre */
const FR = ["{}, {}, {}.", "This is about {}.", "I am thinking of {} and nothing else.", "The word is {}."], AT = 14; let plain = null;
function mean(w) { const m = new Float64Array(D); for (const f of FR) { const c = new World(), t = enc(f.replaceAll("{}", w)); t.forEach((i, j) => { c.step(i, { upto: AT + 1 }); if (j) for (let q = 0; q < D; q++) m[q] += c.R[(AT + 1) * D + q] / (t.length - 1) / FR.length; }); } return m; }
function direction(w) { plain ??= ["something", "this", "the report"].map(mean); const m = mean(w), v = new Float32Array(D); let s = 0; for (let i = 0; i < D; i++) { v[i] = m[i] - (plain[0][i] + plain[1][i] + plain[2][i]) / 3; s += v[i] * v[i]; } s = 56 / (Math.sqrt(s) || 1); return v.map(x => x * s); }

const ROOMS = {
  discard: {
    open(m) { const w = new World(); run(w, read(m.line)); return { w, n0: w.n, poem: [] }; },
    next(s, m) { const z = s.w.votes(), top = best(z.map((v, i) => i > 16 ? v : -1e9)); rules(z, s.poem, 6);
      const free = order(z).filter(i => i !== top), id = m.force ?? free[Math.max(0, Math.min(free.length - 1, Math.floor(m.depth * (1 + Math.random())) - 1))];
      const nice = free.filter(i => /^Ġ\p{L}{2}|^ĠI$|^Ġa$/u.test(words[i])), alts = nice.slice(0, 9); for (const k of [30, 120, 500, 2000, 6000]) alts.push(nice[Math.floor(k * (1 + Math.random()))]);
      s.w.step(top); const u = s.w.R.slice(); s.w.n--; s.w.step(id); s.poem.push(id);
      return { bytes: bytes(id), chosen: dec([top]), alts: alts.map(i => [i, dec([i])]), id, gap: gap(u, s.w.R) }; },
    cut(s, k) { if (k < s.poem.length) { s.w.n = s.n0 - 1; const p = s.poem.slice(0, k); s.poem = p; s.w.step(NL); run(s.w, p); } }
  },
  infiltrate: {
    open(m) { const v = direction(m.word.trim().slice(0, 60) || "nothing"), a = new World(), b = new World(), t = read(m.line); run(a, t); run(b, t, { add: [AT, v.map(x => x * m.dose)] }); return { a, b, v, poem: [] }; },
    next(s, m) { const z = s.b.votes(); rules(z, s.poem, 1.5); const id = draw(z, .7); s.a.step(id); s.b.step(id, { add: [AT, s.v.map(x => x * m.dose)] }); s.poem.push(id); return { bytes: bytes(id), gap: gap(s.a.R, s.b.R) }; }
  },
  cut: {
    open(m) { const skip = new Set(m.skip), a = new World(), b = new World(), t = read(m.line); run(a, t); run(b, t, { skip }); return { a, b, skip, poem: [] }; },
    next(s) { const z = s.b.votes(); rules(z, s.poem, 1.5); const id = draw(z, .7); s.a.step(id); s.b.step(id, { skip: s.skip }); s.poem.push(id); return { bytes: bytes(id), gap: gap(s.a.R, s.b.R) }; }
  },
  levels: {
    open(m) { const w = new World(); run(w, read(m.line)); return { w, n0: w.n, R0: w.R.slice(), l: 0, poem: [] }; },
    next(s, m) { if (s.l > N) return { done: 1 }; const l = s.l; if (!s.poem.length) { s.w.n = s.n0; s.w.R.set(s.R0); }
      const z = s.w.votes(l); rules(z, s.poem, 3); z[NL] = -1e9; const id = draw(z, .7); s.poem.push(id); const r = { l, first: s.poem.length === 1, bytes: bytes(id) };
      if (s.poem.length >= m.len) { s.poem = []; s.l++; } else s.w.step(id, { upto: l }); return r; }
  },
  map: {
    /* 576 dimensioni in 2: a ogni livello si toglie il punto medio, restano solo le distanze fra le parole */
    open(m) { const w = new World(); run(w, enc(HEAD)); const W = []; for (const i of enc(m.line.trim().slice(0, 300)).slice(0, 60)) { w.step(i); const b = bytes(i); if (!W.length || b[0] === 32) W.push({ b: [], n: 0, x: new Float32Array((N + 1) * D) }); const c = W.at(-1); c.b.push(...b); c.n++;
        for (let l = 0; l <= N; l++) { const r = w.R.subarray(l * D, l * D + D); let s = 0; for (const v of r) s += v * v; s = Math.sqrt(s / D) || 1; for (let j = 0; j < D; j++) c.x[l * D + j] += r[j] / s; } }
      for (const c of W) for (let j = 0; j < c.x.length; j++) c.x[j] /= c.n;
      for (let j = 0; j < (N + 1) * D; j++) { let a = 0; for (const c of W) a += c.x[j]; a /= W.length; for (const c of W) c.x[j] -= a; }
      const rows = W.flatMap(c => Array.from({ length: N + 1 }, (_, l) => c.x.subarray(l * D, l * D + D))), ax = []; let tot = 0, got = 0; for (const r of rows) for (const v of r) tot += v * v;
      for (let k = 0; k < 2; k++) { let v = Float64Array.from({ length: D }, (_, i) => Math.sin(i * 12.9 + k + 1)), e = 0; for (let it = 0; it < 60; it++) { const u = new Float64Array(D); for (const r of rows) { let p = 0; for (let i = 0; i < D; i++) p += r[i] * v[i]; for (let i = 0; i < D; i++) u[i] += p * r[i]; } for (const a of ax) { let p = 0; for (let i = 0; i < D; i++) p += a[i] * u[i]; for (let i = 0; i < D; i++) u[i] -= p * a[i]; } e = Math.hypot(...u) || 1; v = u.map(x => x / e); } ax.push(v); got += e; }
      return { out: { words: W.map(c => ({ b: c.b, p: Array.from({ length: N + 1 }, (_, l) => ax.map(a => { let s = 0; for (let i = 0; i < D; i++) s += a[i] * c.x[l * D + i]; return s; })) })), kept: tot ? got / tot : 0 } }; }
  },
  drift: {
    open(m) { const w = m.line.trim().slice(0, 300).split(/\s+/).map(t => { const c = t.replace(/^[^\p{L}]+|[^\p{L}]+$/gu, ""), id = c ? ids.get("Ġ" + enc(" " + c).map(i => words[i]).join("").slice(1)) : undefined; return { t, id, seen: new Set([c.toLowerCase()]) }; }); return { w, last: -1 }; },
    next(s) { const can = s.w.map((q, i) => i).filter(i => s.w[i].id !== undefined && (i !== s.last || s.w.length < 2)); if (!can.length) return { done: 1 };
      const heavy = can.filter(i => s.w[i].t.length > 3), i = (heavy.length && Math.random() < .8 ? heavy : can)[Math.floor(Math.random() * (heavy.length && Math.random() < .8 ? heavy : can).length)] ?? can[0], c = s.w[i], near = neighbours(c.id).filter(j => !c.seen.has(words[j].slice(1).toLowerCase()));
      const id = near[Math.floor(Math.random() * Math.min(4, near.length))]; if (id === undefined) return { at: i, words: s.w.map(q => q.t) };
      c.id = id; c.t = dec([id]).trim(); c.seen.add(c.t.toLowerCase()); s.last = i; return { at: i, words: s.w.map(q => q.t) }; }
  }
};
let size = null;
function neighbours(id) { const q = new Int8Array(X.memory.buffer, P["E.q"], V * D), e = P["E.s"] >> 2;
  if (!size) { size = new Float32Array(V); for (let r = 0; r < V; r++) { let s = 0; for (let b = 0; b < 18; b++) { let t = 0; const o = r * D + b * 32, k = f32[e + r * 18 + b]; for (let i = 0; i < 32; i++) t += q[o + i] ** 2; s += t * k * k; } size[r] = Math.sqrt(s) || 1e9; } }
  for (let i = 0; i < D; i++) f32[(tmp.x >> 2) + i] = q[id * D + i] * f32[e + id * 18 + (i >> 5)];
  X.mv8(P["E.q"], P["E.s"], V, D, tmp.x, tmp.l); const z = f32.slice(tmp.l >> 2, (tmp.l >> 2) + V); for (let i = 0; i < V; i++) z[i] = /^Ġ(\p{Ll}{2,}|a|I)$/u.test(words[i]) && ok[i] ? z[i] / size[i] : -1e9;
  return order(z).slice(0, 40); }

onmessage = ({ data: m }) => { try {
  if (m.open) { const s = ROOMS[m.open].open(m); st = { ...s, room: m.open, t: m.t }; postMessage({ opened: m.open, t: m.t, ...s.out }); }
  if (m.cut !== undefined && st) { ROOMS.discard.cut(st, m.cut); st.t = m.t; }
  if (m.next && st && st.t === m.t) { const w = st.b || st.w; if (w instanceof World && w.n >= MAX - 2) return postMessage({ t: m.t, done: 1 }); postMessage({ t: m.t, word: 1, ...ROOMS[st.room].next(st, m) }); }
} catch (e) { postMessage({ error: String(e && e.stack || e) }); } };
load().then(() => postMessage({ ready: 1 }), e => postMessage({ error: String(e) }));
