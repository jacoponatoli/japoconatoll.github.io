/* LATENT POETRY — il motore.
   SmolLM2-135M-Instruct (HuggingFaceTB, licenza Apache 2.0) fatto girare per intero nel browser.
   Due copie della stessa macchina leggono due frasi diverse. A ogni parola:
   - si somma il giudizio delle due e si guarda che cosa ciascuna avrebbe scelto;
   - quelle scelte si scartano, e si prende una parola fra gli scarti;
   - si restituisce la differenza fra i due stati interni, 576 numeri per ognuno dei 31 piani. */
const N = 30, D = 576, H = 9, K = 3, d = 64, F = 1536, V = 49152, MAX = 320;
let X, mem, P = {}, words, ids, rank, f32, u8, ok, tmp;
const f16 = h => { const s = h & 32768 ? -1 : 1, e = h >> 10 & 31, m = h & 1023; return e ? s * 2 ** (e - 25) * (1024 + m) : s * m * 2 ** -24; };
const views = () => { f32 = new Float32Array(X.memory.buffer); u8 = new Uint8Array(X.memory.buffer); };
const alloc = n => { const p = X.alloc(n) >>> 0; if (!p) throw Error("memory"); views(); return p; };

async function part(url, on) {
  let r, c;
  try { c = await caches.open("latent-poetry-1"); r = await c.match(url); } catch (e) {}
  if (!r) { r = await fetch(url); if (!r.ok) throw Error(url + " " + r.status); if (c) try { await c.put(url, r.clone()); } catch (e) {} }
  if (!r.body) { const b = new Uint8Array(await r.arrayBuffer()); on(b); return; }
  const g = r.body.getReader(); for (;;) { const { done, value } = await g.read(); if (done) break; on(value); }
}
async function load() {
  const [ix, wd, wa] = await Promise.all([fetch("m/index.json").then(r => r.json()), fetch("m/words.json").then(r => r.json()), fetch("m/k.wasm").then(r => r.arrayBuffer())]);
  X = (await WebAssembly.instantiate(wa, {})).instance.exports;
  const base = alloc(ix.size); let o = base;
  for (let i = 0; i < ix.parts; i++) await part("m/" + i + ".bin", b => { u8.set(b, o); o += b.length; postMessage({ load: (o - base) / ix.size, mb: ix.size / 1e6 }); });
  if (o - base !== ix.size) throw Error("incomplete");
  for (const [k, [at, n]] of Object.entries(ix.idx)) {
    if (/\.[dms]$/.test(k)) { const p = alloc(n * 4), h = new Uint16Array(X.memory.buffer, base + at, n); for (let i = 0; i < n; i++) f32[(p >> 2) + i] = f16(h[i]); P[k] = p; }
    else P[k] = base + at;
  }
  tmp = { x: alloc(F * 4), y: alloc(F * 4), z: alloc(F * 4), l: alloc(V * 4) };
  words = wd.v; ids = new Map(words.map((w, i) => [w, i])); rank = new Map(wd.m.map((m, i) => [m, i]));
  // restano fuori cifre, codice e alfabeti che il modello spezza in frammenti illeggibili
  ok = words.map((w, i) => i > 16 && (w === "Ċ" || /^Ġ?[A-Za-zÃ©¨¬²¹¡³ºª]+$/.test(w) && !/^Ġ?[ÃÂ]$/.test(w) && !/[a-z][A-Z]/.test(w) && !/^Ġ?[A-Z]{2,}$/.test(w) || /^(Ġ?['’]?(s|t|re|ve|m|ll|d)|[,.;:?!]|Ġ—|')$/.test(w)) && !BAD.test(w.replace("Ġ", "")));
}
const BAD = /^(nig+(er|a)?s?|fag+(ot)?s?|kikes?|chinks?|spics?|trann(y|ies)|retards?|cunts?|rap(e|es|ed|ist|ists|ing)|http|https|www|href|div|px|html|css|json|github)$/i;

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
  step(id) {
    const x = new Float32Array(D), t = this.n, e = P["E.s"] >> 2, q8 = new Int8Array(X.memory.buffer, P["E.q"] + id * D, D);
    for (let i = 0; i < D; i++) x[i] = q8[i] * f32[e + id * 18 + (i >> 5)];
    const cs = new Float32Array(d / 2), sn = new Float32Array(d / 2); for (let i = 0; i < d / 2; i++) { cs[i] = Math.cos(t * inv[i]); sn[i] = Math.sin(t * inv[i]); }
    const rot = (a, h) => { for (let j = 0; j < h; j++) for (let i = 0; i < d / 2; i++) { const p = j * d + 2 * i, u = a[p], w = a[p + 1]; a[p] = u * cs[i] - w * sn[i]; a[p + 1] = u * sn[i] + w * cs[i]; } };
    this.R.set(x, 0); const { x: Xp, y: Yp, z: Zp } = tmp, y = Yp >> 2, z = Zp >> 2, w = new Float32Array(t + 1), o = new Float32Array(D);
    for (let l = 0; l < N; l++) { const b = "blk." + l + ".";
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
      this.R.set(x, (l + 1) * D); }
    this.n++;
  }
  votes() { norm(this.R.subarray(N * D), P["output_norm.weight"], tmp.x); X.mv8(P["E.q"], P["E.s"], V, D, tmp.x, tmp.l); const z = f32.slice(tmp.l >> 2, (tmp.l >> 2) + V);
    let m = -1e9, s = 0; for (const v of z) if (v > m) m = v; for (const v of z) s += Math.exp(v - m); s = m + Math.log(s); for (let i = 0; i < V; i++) z[i] -= s; return z; }
}
let A, B, poem = [], a0, b0;
function open_(a, b) { A = new World(); B = new World(); for (const i of enc(a.trim().slice(0, 300) + "\n").slice(-160)) A.step(i); for (const i of enc(b.trim().slice(0, 300) + "\n").slice(-160)) B.step(i); a0 = A.n; b0 = B.n; poem = []; }
function gap() { const g = new Float32Array((N + 1) * D); for (let l = 0; l <= N; l++) { const u = A.R.subarray(l * D, l * D + D), w = B.R.subarray(l * D, l * D + D); let s = 0, t = 0; for (let i = 0; i < D; i++) { s += u[i] * u[i]; t += w[i] * w[i]; } s = Math.sqrt(s / D) || 1; t = Math.sqrt(t / D) || 1; for (let i = 0; i < D; i++) g[l * D + i] = u[i] / s - w[i] / t; } return g; }
function next(depth) {
  const za = A.votes(), zb = B.votes(), z = new Float32Array(V); let ta = -1, tb = -1;
  for (let i = 0; i < V; i++) { if (i > 16) { if (ta < 0 || za[i] > za[ta]) ta = i; if (tb < 0 || zb[i] > zb[tb]) tb = i; } z[i] = ok[i] ? za[i] + zb[i] : -1e9; }
  const used = new Set(poem.filter(i => /\p{L}{3}/u.test(words[i]))); for (const i of used) z[i] -= 6;
  const recent = poem.slice(-3), nl = ids.get("Ċ"), punct = i => i !== undefined && !/\p{L}/u.test(words[i]);
  if (recent.length < 3 || recent.includes(nl)) z[nl] = -1e9;
  if (!poem.length || punct(poem.at(-1))) for (const p of ",.;:?!'") z[ids.get(p)] = -1e9;
  const o = Array.from({ length: V }, (_, i) => i).filter(i => z[i] > -1e8).sort((p, q) => z[q] - z[p]);
  const free = o.filter(i => i !== ta && i !== tb), r = Math.min(free.length - 1, Math.floor(depth * (1 + Math.random())) - 1), id = free[Math.max(0, r)];
  const nice = i => /^Ġ\p{L}{2}|^ĠI$|^Ġa$/u.test(words[i]), f = free.filter(nice), alts = f.slice(0, 9); for (const k of [30, 120, 500, 2000, 6000]) alts.push(f[Math.floor(k * (1 + Math.random()))]);
  return { id, ta, tb, alts, rank: o.indexOf(id) + 1 };
}
const put = id => { A.step(id); B.step(id); poem.push(id); };
onmessage = ({ data: m }) => { try {
  if (m.open) { open_(m.a, m.b); postMessage({ opened: m.t, gap: gap() }); }
  if (m.next) { if (A.n >= MAX - 1 || B.n >= MAX - 1) return postMessage({ full: m.t });
    const c = next(m.depth); if (m.force !== undefined) c.id = m.force; put(c.id);
    postMessage({ t: m.t, id: c.id, bytes: bytes(c.id), chosen: [...new Set([c.ta, c.tb])].map(i => dec([i])), alts: c.alts.map(i => [i, dec([i])]), rank: c.rank, gap: gap() }); }
  if (m.cut !== undefined) { poem.length = m.cut; A.n = a0 + m.cut; B.n = b0 + m.cut; /* rilegge l'ultima parola per ritrovare lo stato */
    if (m.cut) { const l = poem.pop(); A.n--; B.n--; put(l); } else { open_(m.a, m.b); } }
  if (m.test) { const out = []; for (const s of m.test) { A = new World(); const i = enc(s); for (const q of i) A.step(q); const g = [], t0 = performance.now(); for (let j = 0; j < 10; j++) { const z = A.votes(); let b = 0; for (let q = 0; q < V; q++) if (z[q] > z[b]) b = q; g.push(b); A.step(b); } out.push([i, dec(g), Math.round((performance.now() - t0) / 10)]); } postMessage({ test: out }); }
} catch (e) { postMessage({ error: String(e) }); } };
load().then(() => postMessage({ ready: 1 }), e => postMessage({ error: String(e) }));
