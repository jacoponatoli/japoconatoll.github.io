/* ENDLESS MOVIE — il motore di montaggio. Jacopo Natoli, 2026.
   Il film è diviso in rulli da dieci minuti. Ogni rullo nasce dal suo numero: chi guarda in due posti diversi vede lo stesso film,
   e il film riprende da dove l'ultimo sguardo l'ha lasciato. L'ultima inquadratura di un rullo porta alla prima del successivo.

   LA REGOLA: ogni inquadratura ha un'entrata e un'uscita (ENTRA: tavolo, ESCE: cibo). A ogni stacco la domanda è «e quindi?».
   I MONTAGGI: la regola è attraversata da undici modi, presi dalle scuole di montaggio (Eisenstein, Pudovkin, Kulešov, Vertov; Deleuze, Cinema 1 e 2):
     conseguenza   Pudovkin, il montaggio come concatenazione: un'azione finisce nell'inquadratura dopo
     alternato     Griffith, l'organico: due azioni lontane si alternano sempre più in fretta finché si incontrano
     metrico       Eisenstein: conta solo la lunghezza dei pezzi, che si accorciano secondo una formula
     ritmico       Eisenstein: la durata la decide il movimento dentro l'inquadratura, e la direzione passa da un pezzo all'altro
     tonale        Eisenstein: lega la luce e il sentimento dominante, con dissolvenze lente
     intellettuale Eisenstein: due immagini si scontrano e il significato sta in mezzo
     emotivo       Kulešov: lo stesso volto dopo tre cose diverse non è più lo stesso volto
     quantitativo  Gance, la scuola francese: il massimo di movimento, accelerazione e sovrimpressioni
     intensivo     l'espressionismo tedesco: la lotta tra la luce e il buio
     intervallo    Vertov: l'occhio della macchina salta tra punti lontanissimi, li tiene insieme solo il movimento
     irrazionale   Deleuze, Cinema 2: un tempo vuoto, poi uno schermo nero o bianco che non appartiene né a prima né a dopo */
(function (G) {
'use strict';
const LUNGO = 600;   // secondi di un rullo
const h32 = (a, b) => { let x = (a * 374761393 + b * 668265263) | 0; x = Math.imul(x ^ (x >>> 13), 1274126177); x ^= x >>> 16; return (x >>> 0) / 4294967296; };
const mulberry = s => () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));

function Film(dati) {
  const C = dati.clip, L = dati.legami, N = C.length;
  const entra = {}; C.forEach((c, i) => c.i.forEach(k => (entra[k] = entra[k] || []).push(i)));
  // da ogni inquadratura, tutte quelle che possono venirle dopo: tipo c conseguenza, e emozione, s salto di scala, m metafora
  // il domino: l'uscita di una è l'entrata dell'altra (peso 3); poi la rete generale delle conseguenze, che parte da ciò che si vede (peso 1)
  const dopo = C.map((c, i) => { const m = new Map(), metti = (da, v, tipo, p) => (entra[v] || []).forEach(j => { if (j !== i && !(m.has(j) && m.get(j).p >= p)) m.set(j, { j, tipo, p, da, a: v }); });
    c.o.forEach(k => metti(c.i[0], k, 'c', 3)); c.i.forEach(k => (L[k] || []).forEach(([v, tipo]) => metti(k, v, tipo, tipo === 'm' ? 1 : tipo === 's' ? .5 : 1))); return [...m.values()]; });
  const vuoto = new Set(['m']);
  const con = f => C.map((c, i) => i).filter(i => f(C[i]));
  const nodi = (...k) => con(c => c.i.some(x => k.includes(x)));
  const volti = con(c => c.volto && c.i.includes('sguardo'));
  const aperture = con((c, i) => c.dur >= 2.4 && c.i.some(k => (entra[k] || []).length > 1)).filter(i => dopo[i].length > 3);

  const memoria = new Map();
  function apertura(n) { return aperture[(h32(n, 91) * aperture.length) | 0]; }

  function strada(da, a, R, evita) {   // la catena più breve di conseguenze che porta da un'inquadratura a un'altra
    const prima = new Map([[da, null]]); let fila = [da];
    while (fila.length) {
      const nuova = [];
      for (const x of fila) for (const d of dopo[x].slice().sort((p, q) => h32(p.j, x) - h32(q.j, x))) {
        if (vuoto.has(d.tipo) || prima.has(d.j) || (evita.has(d.j) && d.j !== a)) continue;
        prima.set(d.j, { x, d }); if (d.j === a) { const s = []; let y = a; while (prima.get(y)) { const p = prima.get(y); s.unshift(p.d); y = p.x; } return s; }
        nuova.push(d.j);
      }
      fila = nuova;
    }
    return null;
  }

  function rullo(n) {
    if (memoria.has(n)) return memoria.get(n);
    const R = mulberry((n * 7919 + 20261226) | 0), pesi = C.map((c, i) => .25 + 1.5 * h32(n + 17, i));
    const gusto = Object.fromEntries(['alternato', 'metrico', 'ritmico', 'tonale', 'intellettuale', 'emotivo', 'quantitativo', 'intensivo', 'intervallo', 'irrazionale'].map((k, i) => [k, .3 + 1.7 * h32(n, 300 + i)]));
    const P = []; let t = 0; const ultimi = [], filmUltimi = [];
    const usata = i => { const k = ultimi.lastIndexOf(i); return k < 0 ? 1e9 : ultimi.length - k; };
    const metti = (i, d, modo, x = {}) => { const c = C[i]; d = clamp(d, .3, c.dur); const g = { i, t, d, modo, da: x.da || '', a: x.a || '', tipo: x.tipo || 'c', tr: x.tr || 'taglio', ing: x.testa ? 0 : Math.max(0, c.dur - d) }; P.push(g); t += d; ultimi.push(i); filmUltimi.push(c.f); return i; };
    const natura = i => (4.6 - 2.5 * C[i].moto) * (.85 + .3 * R());
    const estrai = A => { let s = A.reduce((a, x) => a + x[1], 0) * R(); for (const x of A) if ((s -= x[1]) <= 0) return x[0]; return A.length ? A[A.length - 1][0] : null; };
    function prossima(cur, fattore, tipi) {
      let A = [];
      for (const d of dopo[cur]) { if (tipi ? !tipi.includes(d.tipo) : d.tipo === 'm') continue; const u = usata(d.j); if (u < 70) continue;
        const c = C[d.j]; let p = d.p * pesi[d.j] * (u < 160 ? .3 : 1); if (d.tipo === 's') p *= .35; if (filmUltimi.slice(-3).includes(c.f)) p *= .25; if (c.i[0] === C[cur].i[0]) p *= .12; if (fattore) p *= fattore(c, d); if (p > 0) A.push([d, p]); }
      if (!A.length) for (const d of dopo[cur]) if (d.tipo !== 'm' && usata(d.j) > 12) A.push([d, d.p]);
      if (!A.length) for (const d of dopo[cur]) if (d.tipo !== 'm') A.push([d, 1]);
      return estrai(A);
    }
    const libera = (A, f) => estrai(A.filter(i => usata(i) > 40).map(i => [i, pesi[i] * (f ? f(C[i]) : 1)]).filter(x => x[1] > 0));
    const una = (cur, modo, dur, f, x = {}) => { const d = prossima(cur, f); if (!d) return cur; return metti(d.j, typeof dur === 'function' ? dur(d.j) : dur, modo, { da: d.da, a: d.a, tipo: d.tipo, ...x }); };
    const armonica = b => (c) => (1.3 - Math.abs(c.luce - b.luce)) * (c.dir * b.dir >= 0 ? 1.2 : .8);

    const MODI = {
      conseguenza(cur) { const q = 4 + (R() * 7 | 0); for (let k = 0; k < q; k++) cur = una(cur, 'conseguenza', natura, armonica(C[cur])); return cur; },
      ritmico(cur) { const q = 5 + (R() * 5 | 0); for (let k = 0; k < q; k++) { const b = C[cur]; cur = una(cur, 'ritmico', j => clamp(3.6 - 3 * C[j].moto, .9, 4), c => (.15 + c.moto) * (Math.abs(b.dir) < .1 || c.dir * b.dir > 0 ? 1.6 : .4)); } return cur; },
      metrico(cur) { let d = 2.8; const q = 8 + (R() * 5 | 0), f = R() < .5 ? .84 : .8; for (let k = 0; k < q; k++) { cur = una(cur, 'metrico', d); d = Math.max(.6, d * f); } return una(cur, 'metrico', 4); },
      tonale(cur) { const q = 3 + (R() * 3 | 0); for (let k = 0; k < q; k++) { const b = C[cur]; cur = una(cur, 'tonale', j => C[j].dur, c => Math.exp(-6 * Math.abs(c.luce - b.luce)) * (c.emo && c.emo === b.emo ? 3 : 1) * (1.2 - c.moto) * (c.dur > 3 ? 1.5 : .6), { tr: 'dissolvenza' }); } return cur; },
      intensivo(cur) { const q = 5 + (R() * 3 | 0); for (let k = 0; k < q; k++) { const b = C[cur]; cur = una(cur, 'intensivo', 2.6 - .2 * k, c => Math.pow(.05 + Math.abs(c.luce - b.luce), 1.6)); } return cur; },
      quantitativo(cur) { let d = 1.9; const q = 11 + (R() * 6 | 0); for (let k = 0; k < q; k++) { cur = una(cur, 'quantitativo', d, c => Math.pow(.08 + c.moto, 1.5), { tr: k > 3 ? 'sovra' : 'taglio' }); d = Math.max(.42, d * .86); } return una(cur, 'quantitativo', 3.6); },
      alternato(cur) {   // due catene: chi si muove e chi aspetta; alla fine una porta si apre
        const va = nodi('treno', 'guidare', 'corsa', 'ruota', 'nave', 'aereo', 'camion'), sta = nodi('finestra', 'orologio', 'triste', 'letto', 'telefonare', 'paura', 'riposo'), fine = nodi('porta', 'abbraccio', 'bacio', 'stretta', 'sorriso');
        let d = 3; const q = 4 + (R() * 2 | 0); for (let k = 0; k < q; k++) { for (const A of [va, sta]) { const j = libera(A); if (j != null) cur = metti(j, d, 'alternato'); d = Math.max(.7, d * .87); } }
        const e = libera(fine); return e == null ? cur : metti(e, 3.8, 'alternato'); },
      emotivo(cur) {   // lo stesso volto, tre cose
        const v = libera(volti); if (v == null) return cur; const cose = [nodi('mangiare', 'pane', 'tavolo'), nodi('cimitero', 'ospedale', 'macerie', 'incidente'), nodi('neonato', 'giochi', 'bacio', 'cane')].sort((a, b) => a.length ? R() - .5 : 1);
        for (const A of cose) { const j = libera(A); if (j == null) continue; metti(j, 2.8, 'emotivo'); metti(v, 1.9, 'emotivo', { testa: 1 }); } return v; },
      intellettuale(cur) { const d = prossima(cur, null, ['m']); if (!d) return cur; const a = cur; let l = 1.7; metti(d.j, l, 'intellettuale', d); for (let k = 0; k < 2; k++) { l *= .72; metti(a, l, 'intellettuale'); metti(d.j, l, 'intellettuale', d); } return d.j; },
      intervallo(cur) { const q = 9 + (R() * 7 | 0); let d = 1.2; for (let k = 0; k < q; k++) { const b = C[cur], S = []; for (let z = 0; z < 24; z++) { const j = (R() * N) | 0; if (usata(j) > 40) S.push(j); } const j = estrai(S.map(j => [j, Math.exp(-5 * Math.abs(C[j].moto - b.moto)) * (b.dir * C[j].dir < 0 ? 2 : 1) * (.2 + C[j].moto)])); if (j == null) break; cur = metti(j, d * (.7 + .6 * R()), 'intervallo'); d = Math.max(.5, d * .95); }
        const e = libera(nodi('occhi', 'pubblico', 'sguardo')); return e == null ? cur : metti(e, 3, 'intervallo'); },
      irrazionale(cur) { const v = prossima(cur, c => (1.1 - c.moto) ** 3 * (c.dur > 3.5 ? 2 : .5)); if (v) cur = metti(v.j, C[v.j].dur, 'irrazionale', { da: v.da, a: v.a, tipo: v.tipo });
        const j = libera(aperture, c => (1.2 - c.moto)); if (j == null) return cur; const s = .8 + 1.6 * R(); P.push({ i: -1, t, d: s, modo: 'irrazionale', da: '', a: '', tipo: 'x', tr: 'taglio', col: C[cur].luce > .5 && R() < .7 ? '#fff' : '#000' }); t += s; return metti(j, C[j].dur, 'irrazionale', { testa: 1 }); }
    };
    const puo = { alternato: k => ['telefono', 'telefonare', 'lettera', 'leggere', 'posta', 'orologio', 'stazione', 'saluto', 'triste', 'treno', 'guidare'].includes(k), intervallo: k => ['cinepresa', 'proiettore', 'schermo', 'occhi', 'pubblico', 'ingranaggi', 'traffico', 'folla'].includes(k),
      emotivo: k => ['sguardo', 'leggere', 'telefonare', 'finestra', 'specchio', 'porta', 'triste', 'pianto', 'sorriso', 'paura', 'mangiare', 'schermo'].includes(k) };
    let cur;
    if (n === 0) { let da = ''; for (const id of dati.incipit) { const j = C.findIndex(c => c.id === id); if (j < 0) continue; cur = metti(j, [4.2, 3.2][P.length % 2], 'conseguenza', { da, a: C[j].i[0] }); da = C[j].i[0]; } }   // l'inizio è scritto: una vite, un tavolo, una cena, una bocca
    else cur = metti(apertura(n), 4, 'conseguenza', { testa: 1 });
    cur = MODI.conseguenza(cur);
    while (t < LUNGO - 34) {
      const o = C[cur].o, A = [];
      for (const k in gusto) { if (puo[k] && !o.some(puo[k])) continue; if (k === 'intellettuale' && !dopo[cur].some(d => d.tipo === 'm')) continue; let p = gusto[k]; p *= { alternato: 4.5, intervallo: 5, emotivo: 3.2, intellettuale: 9 }[k] || 1; if (k === 'irrazionale') p *= .45; A.push([k, p]); }
      cur = MODI[estrai(A)](cur); if (t < LUNGO - 34) cur = MODI.conseguenza(cur);
    }
    // l'aggancio al rullo dopo
    const meta = apertura(n + 1), ev = new Set(ultimi.slice(-25)); let s = strada(cur, meta, R, ev) || strada(cur, meta, R, new Set());
    if (s) while (t + s.length * 2.2 < LUNGO - 8) { const c2 = una(cur, 'conseguenza', natura); if (c2 === cur) break; cur = c2; const s2 = strada(cur, meta, R, new Set(ultimi.slice(-12))); if (!s2) break; s = s2; }
    if (s) for (const d of s.slice(0, -1)) metti(d.j, natura(d.j), 'conseguenza', d);
    const k = LUNGO / t, posto = p => p.i < 0 ? 1.5 : C[p.i].dur - p.d; let resto = LUNGO - t;   // si aggiusta la durata senza mai superare quella vera
    for (let z = 0; z < 8 && Math.abs(resto) > 1e-6; z++) { if (resto < 0) { const f = 1 + resto / P.reduce((a, p) => a + p.d, 0); for (const p of P) p.d *= f; resto = 0; } else { const tot = P.reduce((a, p) => a + Math.max(0, posto(p)), 0); if (tot < resto) { P[P.length - 1].d += resto; break; } const f = resto / tot; for (const p of P) p.d += Math.max(0, posto(p)) * f; resto = 0; } }
    let tt = 0; for (const p of P) { p.t = tt; if (p.i >= 0) p.ing = Math.max(0, Math.min(p.ing, C[p.i].dur - p.d)); tt += p.d; }
    memoria.set(n, P); if (memoria.size > 6) memoria.delete(memoria.keys().next().value); P.aggancio = !!s; P.k = k; return P;
  }
  function trova(T) { const n = Math.floor(T / LUNGO), P = rullo(n), x = T - n * LUNGO; let a = 0, b = P.length - 1; while (a < b) { const m = (a + b + 1) >> 1; if (P[m].t <= x) a = m; else b = m - 1; } return { n, q: a }; }
  function pezzo(p) { const P = rullo(p.n), g = P[p.q]; return { ...g, T: p.n * LUNGO + g.t }; }
  function avanti(p) { return p.q + 1 < rullo(p.n).length ? { n: p.n, q: p.q + 1 } : { n: p.n + 1, q: 0 }; }
  return { C, dopo, rullo, trova, pezzo, avanti, LUNGO, strada, aperture };
}
G.Film = Film; if (typeof module !== 'undefined') module.exports = Film;
})(typeof window !== 'undefined' ? window : globalThis);
