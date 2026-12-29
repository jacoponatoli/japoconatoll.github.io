#!/usr/bin/env python3
"""Genera cv/cv-it.js (CV in italiano) da cv/cv.js.
Le voci formulaiche si traducono con le regole qui sotto; le altre con OVERRIDES (testo inglese -> italiano).
Dopo ogni modifica a cv.js: python3 tools/build-cv-it.py  (stampa le voci ancora da tradurre)."""
import json, re, subprocess, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CV = json.loads(subprocess.check_output(["node", "-e",
    "global.window={};require(process.argv[1]);process.stdout.write(JSON.stringify(window.CV))",
    os.path.join(ROOT, "cv", "cv.js")]))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from cv_it_data import OVERRIDES, TITLES, SUBS, INFO, BIO, EDU, PHRASES
PHRASES = sorted(PHRASES, key=lambda p: -len(p[0]))

MESI = dict(January="gennaio", February="febbraio", March="marzo", April="aprile", May="maggio", June="giugno",
            July="luglio", August="agosto", September="settembre", October="ottobre", November="novembre", December="dicembre")
RULES = [
    (r"\bperformance in public space\b", "performance nello spazio pubblico"),
    (r"\bperformance & group show\b", "performance e collettiva"),
    (r"\bperformance & duo show\b", "performance e bipersonale"),
    (r"\bgroup show of\b", "collettiva di"),
    (r"\bgroup show\b", "collettiva"), (r"\bsolo show\b", "personale"),
    (r"\bsound installation\b", "installazione sonora"),
    (r"\bonlife performance\b", "performance onlife"),
    (r"\bvideo interview\b", "videointervista"),
    (r"\bmusic video\b", "videoclip"),
    (r"\baudiovisual concert\b", "concerto audiovisivo"),
    (r"\bfilm sonorization\b", "sonorizzazione di film"),
    (r"\bprivate party\b", "festa privata"),
    (r"\bconcert\b", "concerto"),
    (r"\bmail art\b", "mail art"),
    (r"\bcurated by\b", "a cura di"),
    (r"\bwithin the project\b", "nell’ambito del progetto"),
    (r"\bwithin\b", "nell’ambito di"),
    (r"\bfor the event\b", "per l’evento"),
    (r"\bpart of the project\b", "parte del progetto"),
    (r"\bfor the festival\b", "per il festival"),
    (r"\bon the occasion of\b", "in occasione di"),
    (r"\bwith\b", "con"),
    (r"\band\b", "e"),
    (r"\bcopies\b", "copie"), (r"\bvarious shapes\b", "forme varie"), (r"\bfolded strip\b", "striscia piegata"),
    (r"\btorn paper\b", "carta strappata"), (r"\balmost circular\b", "quasi circolare"),
    (r"\bfolded and cut A4\b", "A4 piegato e tagliato"), (r"\bvarious formats\b", "formati vari"),
    (r"\bcolour\b", "colore"), (r"\bdigital video\b", "video digitale"), (r"\beach\b", "ciascuno"),
    (r"\bfound footage\b", "found footage"),
    (r"\bRome(?! Art Week)\b", "Roma"), (r"\bMilan\b", "Milano"), (r"\bNaples\b", "Napoli"), (r"\bVenice\b", "Venezia"),
    (r"\bFlorence\b", "Firenze"), (r"\bTurin\b", "Torino"), (r"\bGenoa\b", "Genova"), (r"\bLondon\b", "Londra"),
    (r"\bLviv\b", "Leopoli"), (r"\bParis\b", "Parigi"), (r"\bUzhhorod\b", "Užhorod"),
    (r"\bno\. ", "n. "), (r"\byear (?=[IVX]+\b)", "anno "),
]
for en, it in MESI.items(): RULES.append((r"\b" + en + r"\b", it))
RULES = [(re.compile(a), b) for a, b in RULES]

def tr_plain(s):
    for a, b in PHRASES: s = s.replace(a, b)
    for rx, rep in RULES: s = rx.sub(rep, s)
    return s.replace("⟨AND⟩", "and")

def tr(s):
    if s in OVERRIDES: return OVERRIDES[s]
    # non tradurre i titoli tra *asterischi* né i link
    parts = re.split(r"(\*[^*]+\*|https?://\S+)", s)
    return "".join(p if i % 2 else tr_plain(p) for i, p in enumerate(parts))

# parole inglesi rimaste: servono per trovare le voci ancora da sistemare
EN = re.compile(r"\b(the|of|at|by|for|on|from|to|an|is|are|workshop|lecture|teacher|students?|school|children|made|making|presentation|series|based|limited|edition|during|years?|part|issue|essay|text|unpublished|interview|catalogue|book|speaker|panel|shortlisted|winner|prize|collection|private|public|between|about|which|who|its|their|first|second|third|new|other)\b", re.I)

def check(orig, out):
    plain = re.sub(r"\*[^*]+\*|https?://\S+", "", out)
    return EN.search(plain)

todo = []
def T(s):
    o = tr(s)
    if s not in OVERRIDES and check(s, o): todo.append(s)
    return o

IT = {"info": INFO, "contacts": CV["contacts"], "bio": BIO,
      "education": [[y.replace("present", "oggi"), EDU.get(t, t)] for y, t in CV["education"]], "sections": []}
for y, t in CV["education"]:
    if t not in EDU: todo.append("EDU: " + t)
for s in CV["sections"]:
    if s["title"] not in TITLES: todo.append("TITLE: " + s["title"])
    blocks = []
    for b in s["blocks"]:
        v = b["v"]
        if b["t"] == "item": v = T(v)
        elif b["t"] == "year": v = v.replace("present", "oggi")
        elif b["t"] == "sub": v = SUBS.get(v, v); (v == b["v"] and v not in SUBS and todo.append("SUB: " + v))
        blocks.append({"t": b["t"], "v": v})
    IT["sections"].append({"title": TITLES.get(s["title"], s["title"]), "id": s["title"], "blocks": blocks})

with open(os.path.join(ROOT, "cv", "cv-it.js"), "w") as f:
    f.write("// Generato da tools/build-cv-it.py a partire da cv.js (non modificare a mano)\nwindow.CV_IT = ")
    f.write(json.dumps(IT, ensure_ascii=False, indent=1)); f.write(";\n")
print(len(todo), "voci da controllare")
for t in todo: print("-", t)
