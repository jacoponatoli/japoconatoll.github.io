# SGUARDO 2 — l'atlante degli sguardi. Gira su GitHub Actions, mai nel browser dei visitatori.
#
# Stesso concetto di SGUARDO, ma l'occhio cerca gli occhi: uno sguardo che guarda dritto verso chi guarda.
# 1. Le opere scelte a mano (sguardo-2/opere.json) vengono sempre analizzate.
# 2. Ogni notte pesca nuove opere da Wikidata/Commons — ritratti, autoritratti, icone, affreschi,
#    mosaici, miniature, disegni, stampe, fotografie, di ogni epoca e luogo — e le aggiunge all'atlante
#    se ci trova almeno un volto con gli occhi aperti.
# 3. Per ogni volto: MediaPipe (478 punti, iridi comprese) stima dove guarda: testa + iride.
#    Poi CLIP sul volto ("mi guarda?") e un secondo occhio che impara ogni notte dai casi sicuri
#    e rivede quelli incerti. Esito in sguardo-2/punti.json.
# 4. sguardo-2/esclusi.json: nomi di file da togliere a mano, per sempre.
import json, os, io, math, random, time, tempfile
import numpy as np
import requests
from PIL import Image

VERSION = 1
BUDGET = int(os.environ.get('SGUARDO2_BUDGET', '70'))     # opere analizzate per giro
MAX_ATLAS = 1500
DIR = 'sguardo-2'
UA = {'User-Agent': 'SGUARDO2/1.0 (https://jacoponatoli.net/sguardo-2/) python-requests'}
CROP = 0.02
MODEL = os.environ.get('FACE_MODEL', 'persona/mp/face_landmarker.task')

def load(path, default):
    try: return json.load(open(path))
    except Exception: return default

# ---------- il primo occhio: MediaPipe ----------
import mediapipe as mp
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.core.base_options import BaseOptions
LM = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL), running_mode=vision.RunningMode.IMAGE,
    num_faces=12, min_face_detection_confidence=0.35, min_face_presence_confidence=0.35))

def P(l, i): return np.array([l[i].x, l[i].y])

def gaze(l):
    """dove guarda un volto: 0 = dritto verso di noi. Restituisce (gradi orizzontali, gradi verticali, apertura)"""
    # la testa: il naso rispetto ai due lati del volto
    left, right, nose = P(l, 234), P(l, 454), P(l, 1)
    fw = np.linalg.norm(right - left) + 1e-6
    yaw = float(np.dot(nose - (left + right) / 2, (right - left) / fw) / fw) * 2      # ~ -1..1
    top, chin = P(l, 10), P(l, 152)
    fh = np.linalg.norm(chin - top) + 1e-6
    pitch = float(np.dot(nose - (top + chin) / 2, (chin - top) / fh) / fh) * 2
    # gli occhi: l'iride tra i due angoli e tra le palpebre
    hs, vs, op = [], [], []
    for a, b, up, lo, iris in ((33, 133, 159, 145, 468), (362, 263, 386, 374, 473)):
        A, B, I = P(l, a), P(l, b), P(l, iris)
        w = np.linalg.norm(B - A) + 1e-6
        hs.append(float(np.dot(I - A, B - A) / w / w) - 0.5)
        U, D = P(l, up), P(l, lo)
        h = np.linalg.norm(D - U)
        op.append(float(h / w))
        vs.append(float(np.dot(I - U, D - U) / (h * h + 1e-9)) - 0.5 if h > 1e-6 else 0)
    head_h = math.degrees(math.asin(max(-1, min(1, yaw * 0.9))))
    eye_h = float(np.mean(hs)) / 0.16 * 32
    head_v = pitch * 40 - 6
    eye_v = float(np.mean(vs)) / 0.35 * 20
    return head_h + eye_h, head_v + eye_v, float(np.mean(op)), head_h

def mp_faces(tile):
    arr = np.ascontiguousarray(np.array(tile.convert('RGB')))
    res = LM.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=arr))
    return res.face_landmarks or []

def detect(im):
    W, H = im.size
    regions = [(0, 0, 1, 1)]
    regions += [(a, b, 0.6, 0.6) for a in (0, 0.4) for b in (0, 0.4)]
    regions += [(a, b, 0.4, 0.4) for a in (0, 0.3, 0.6) for b in (0, 0.3, 0.6)]
    if min(W, H) > 1100:
        regions += [(a, b, 0.28, 0.28) for a in (0, 0.24, 0.48, 0.72) for b in (0, 0.24, 0.48, 0.72)]
        regions += [(a / 100, b / 100, 0.18, 0.18) for a in range(0, 83, 16) for b in range(0, 83, 16)]   # i volti piccoli, nelle folle
    out = []
    for (a, b, w, h) in regions:
        box = (int(a * W), int(b * H), int(min(1, a + w) * W), int(min(1, b + h) * H))
        t = im.crop(box)
        if max(t.size) < 768:
            k = 768 / max(t.size); t = t.resize((int(t.size[0] * k), int(t.size[1] * k)), Image.LANCZOS)
        bw, bh = box[2] - box[0], box[3] - box[1]
        for l in mp_faces(t):
            g = lambda i: ((box[0] + l[i].x * bw) / W, (box[1] + l[i].y * bh) / H)
            e1, e2 = g(468), g(473)
            ys = [box[1] + l[i].y * bh for i in (10, 152)]
            fh = abs(ys[1] - ys[0]) / H
            ed = math.hypot((e2[0] - e1[0]) * W, (e2[1] - e1[1]) * H) / H     # distanza tra gli occhi, in altezze
            if ed < 0.004: continue
            gh, gv, op, hh = gaze(l)
            out.append({'u': round((e1[0] + e2[0]) / 2, 4), 'v': round((e1[1] + e2[1]) / 2, 4),
                        'e': [[round(e1[0], 4), round(e1[1], 4)], [round(e2[0], 4), round(e2[1], 4)]],
                        'ed': round(ed, 4), 's': round(fh, 4), 'gh': round(gh, 1), 'gv': round(gv, 1),
                        'op': round(op, 3), 'hh': round(hh, 1), 'tile': round(w, 2)})
    # un volto visto da più riquadri: si tiene la lettura col volto più grande nel riquadro
    out.sort(key=lambda f: f['tile'])
    keep = []
    for f in out:
        if not any(math.hypot((g['u'] - f['u']) * W, (g['v'] - f['v']) * H) / H < max(g['ed'], f['ed']) * 0.8 for g in keep):
            keep.append(f)
    for f in keep: f.pop('tile', None)
    return keep

def direct_score(f):
    ang = math.hypot(f['gh'], f['gv'] * 0.7)
    openness = max(0.0, min(1.0, (f['op'] - 0.12) / 0.14))
    profile = max(0.0, 1 - max(0, abs(f['hh']) - 35) / 15)      # di profilo non può guardarci
    return math.exp(-(ang / 13) ** 2) * openness * profile

# ---------- il secondo occhio: CLIP, e quello che impara ----------
try:
    import torch, open_clip
    clip_model, _, clip_pre = open_clip.create_model_and_transforms('ViT-B-32', pretrained='laion2b_s34b_b79k')
    clip_tok = open_clip.get_tokenizer('ViT-B-32')
    PROMPTS_YES = ['a painted face with eyes looking straight at the viewer', 'a portrait staring directly at you',
                   'eye contact with the viewer', 'a frontal face gazing into the camera']
    PROMPTS_NO = ['a painted face looking to the side', 'a face in profile', 'a face with eyes looking down',
                  'a face with closed eyes', 'a face looking up to the sky', 'a face looking away']
    with torch.no_grad():
        T = clip_model.encode_text(clip_tok(PROMPTS_YES + PROMPTS_NO)); T /= T.norm(dim=-1, keepdim=True)
except Exception as ex:
    print('CLIP non disponibile:', ex); clip_model = None

def crop_at(im, u, v, side):
    W, H = im.size; r = side * H / 2
    return im.crop((int(max(0, u * W - r)), int(max(0, v * H - r)), int(min(W, u * W + r)), int(min(H, v * H + r))))

def embed(c):
    if clip_model is None or c.size[0] < 8 or c.size[1] < 8: return None
    with torch.no_grad():
        e = clip_model.encode_image(clip_pre(c).unsqueeze(0)); e /= e.norm(dim=-1, keepdim=True)
    return e[0].numpy().astype(np.float32)

def clip_yes(e):
    if e is None: return None
    p = torch.from_numpy(100 * e @ T.numpy().T).softmax(dim=-1).numpy()
    return float(p[:len(PROMPTS_YES)].sum())

MEM_DIR = os.environ.get('SGUARDO2_MEMORIA', '/tmp/sguardo2-memoria')
os.makedirs(MEM_DIR, exist_ok=True)
MEM = os.path.join(MEM_DIR, 'memoria.npz')
OCCHIO = 'tools/sguardo2-occhio.json'
occhio = load(OCCHIO, None)
W_learn = np.array(occhio['coef'], dtype=np.float32) if occhio and occhio.get('coef') else None
b_learn = occhio.get('b', 0.0) if occhio else 0.0
giro = (occhio or {}).get('giro', 0) + 1
try:
    _m = np.load(MEM); memX, memY = list(_m['X']), list(_m['y'])
except Exception:
    memX, memY = [], []
newX, newY = [], []

def learned(e):
    if W_learn is None or e is None: return None
    return float(1 / (1 + np.exp(-(e @ W_learn + b_learn))))

def judge(im, faces):
    for f in faces:
        g = direct_score(f)
        e = embed(crop_at(im, f['u'], f['v'], max(f['ed'] * 2.6, 0.03)))     # la zona degli occhi
        c, p = clip_yes(e), learned(e)
        parts = [(g, 0.55)] + ([(c, 0.2)] if c is not None else []) + ([(p, 0.25)] if p is not None else [])
        f['g'] = round(g, 3)
        if c is not None: f['c'] = round(c, 3)
        if p is not None: f['p'] = round(p, 3)
        f['sc'] = round(sum(a * w for a, w in parts) / sum(w for _, w in parts), 3)
        if e is not None:       # i casi sicuri diventano esempi per la notte
            if g > 0.7 and (c is None or c > 0.35): newX.append(e.astype(np.float16)); newY.append(1)
            elif g < 0.15 or f['op'] < 0.1: newX.append(e.astype(np.float16)); newY.append(0)
    return faces

# ---------- Commons ----------
def imageinfo(files):
    info = {}
    for i in range(0, len(files), 40):
        try:
            r = requests.get('https://commons.wikimedia.org/w/api.php', headers=UA, timeout=60, params={
                'action': 'query', 'format': 'json', 'prop': 'imageinfo', 'iiprop': 'size|url|mime',
                'iiurlwidth': 1920, 'titles': '|'.join('File:' + f for f in files[i:i + 40])}).json()
        except Exception as e:
            print('commons:', e); continue
        q = r.get('query', {})
        norm = {n['to']: n['from'] for n in q.get('normalized', [])}
        for p in q.get('pages', {}).values():
            ii = (p.get('imageinfo') or [None])[0]
            if not ii or not ii.get('width') or min(ii['width'], ii['height']) < 600: continue
            if not any(m in ii.get('mime', '') for m in ('jpeg', 'png', 'tiff')): continue
            v = dict(width=ii['width'], height=ii['height'], url=ii['url'], thumb=ii.get('thumburl', ''),
                     mime=ii.get('mime', ''), size=ii.get('size', 0))
            info[norm.get(p['title'], p['title'])[5:].replace('_', ' ')] = v
            info[p['title'][5:]] = v
        time.sleep(1)
    return info

# ---------- Wikidata: opere che hanno un volto, di ogni tipo ----------
# per ora solo pittura: dipinti, affreschi, icone, miniature, ritratti del Fayum
TYPES = ['Q3305213', 'Q134194', 'Q132137', 'Q282129', 'Q1043134']
GENRES = ['Q134307', 'Q192110', 'Q2864737']     # ritratto, autoritratto, tronie
def sparql(q):
    for t in range(3):
        try:
            r = requests.get('https://query.wikidata.org/sparql', headers=dict(UA, Accept='application/sparql-results+json'),
                             params={'query': q}, timeout=150)
            return r.json()['results']['bindings']
        except Exception as e:
            print('wikidata:', e); time.sleep(20)
    return []

def discover():
    out, seen = [], set()
    ts = TYPES[:]; random.shuffle(ts)
    for ty in ts:
        q = ('SELECT DISTINCT ?item ?img ?date WHERE { ?item wdt:P31 wd:' + ty + ' ; wdt:P18 ?img . '
             '{ ?item wdt:P136 ?g . VALUES ?g { ' + ' '.join('wd:' + g for g in GENRES) + ' } } UNION { ?item wdt:P180 wd:Q5 } UNION { ?item wdt:P921 wd:Q5 } '
             'OPTIONAL { ?item wdt:P571 ?date } } LIMIT 2500')
        if ty == 'Q1043134':
            q = 'SELECT DISTINCT ?item ?img ?date WHERE { ?item wdt:P31 wd:Q1043134 ; wdt:P18 ?img . OPTIONAL { ?item wdt:P571 ?date } } LIMIT 2500'
        for b in sparql(q):
            qq = b['item']['value'].rsplit('/', 1)[-1]
            if qq in seen: continue
            seen.add(qq)
            f = requests.utils.unquote(b['img']['value'].split('Special:FilePath/')[-1]).replace('_', ' ')
            yr = None
            try: yr = int(b['date']['value'][:5].lstrip('+')) if 'date' in b else None
            except Exception: pass
            out.append((f, yr, qq, ty))
        print('tipo', ty, '->', len(out))
        time.sleep(2)
    return out

# ---------- analisi di un'opera ----------
def analyse(f, ii, year, source):
    raw = requests.get(ii['thumb'] or ii['url'], headers=UA, timeout=120).content
    im = Image.open(io.BytesIO(raw)).convert('RGB')
    W, H = im.size
    im = im.crop((int(W * CROP), int(H * CROP), int(W * (1 - CROP)), int(H * (1 - CROP))))
    faces = judge(im, detect(im))
    faces.sort(key=lambda x: -x['sc'])
    return {'f': f, 'y': year, 'src': source, 'v': VERSION, 'giro': giro, 'ii': ii, 'faces': faces[:24]}

if __name__ == '__main__':
    atlas = {e['f']: e for e in load(DIR + '/punti.json', [])}
    esclusi = set(load(DIR + '/esclusi.json', []))
    scartati = set(load(DIR + '/scartati.json', []))
    works = load(DIR + '/opere.json', [])
    curated = {f for w in works for f in w['f']}
    budget = BUDGET

    todo = [w for w in works if not any(n in atlas and atlas[n].get('v') == VERSION for n in w['f'])]
    info = imageinfo([f for w in todo for f in w['f']])
    for w in todo:
        if budget <= 0: break
        f = next((n for n in w['f'] if n in info and n not in esclusi), None)
        if not f: print('manca:', w['f'][0]); continue
        budget -= 1
        try:
            e = analyse(f, info[f], w.get('y'), 'scelto')
            for n in w['f']: atlas.pop(n, None)
            atlas[f] = e
            print(f'{f}: {len(e["faces"])} volti, il più diretto {e["faces"][0]["sc"] if e["faces"] else "-"}')
        except Exception as ex:
            print('errore', f, ex)
        time.sleep(1)

    # l'occhio che ha imparato rilegge le opere più vecchie dell'atlante
    if W_learn is not None:
        for e0 in sorted(atlas.values(), key=lambda e: e.get('giro', 0))[:min(15, max(0, budget // 3))]:
            if e0.get('giro', 0) >= giro: break
            budget -= 1
            try:
                atlas[e0['f']] = dict(analyse(e0['f'], e0['ii'], e0.get('y'), e0.get('src', 'pescato')), q=e0.get('q'), ty=e0.get('ty'))
                print('riletto', e0['f'])
            except Exception as ex:
                print('errore', e0['f'], ex)
            time.sleep(1)

    if budget > 0 and len(atlas) < MAX_ATLAS:
        have = {e.get('q') for e in atlas.values() if e.get('q')}
        found = [t for t in discover() if t[0] not in atlas and t[0] not in scartati and t[0] not in esclusi
                 and t[0] not in curated and t[2] not in have]
        # un po' di ogni tipo di opera, a turno, perché la gamma resti larga
        by = {}
        for t in found: by.setdefault(t[3], []).append(t)
        for v in by.values(): random.shuffle(v)
        mix = []
        while any(by.values()) and len(mix) < budget * 2:
            for k in list(by):
                if by[k]: mix.append(by[k].pop())
        found = mix[:budget * 2]
        meta = {t[0]: t for t in found}
        info = imageinfo([t[0] for t in found])
        for f in meta:
            if budget <= 0: break
            if f not in info: scartati.add(f); continue
            budget -= 1
            try:
                e = analyse(f, info[f], meta[f][1], 'pescato'); e['q'] = meta[f][2]; e['ty'] = meta[f][3]
                if not any(x['op'] > 0.1 for x in e['faces']):
                    scartati.add(f); print('nessuno sguardo:', f); continue
                atlas[f] = e
                print(f'aggiunto {f}: {len(e["faces"])} volti, il più diretto {e["faces"][0]["sc"]}')
            except Exception as ex:
                print('errore', f, ex); scartati.add(f)
            time.sleep(1)

    for f in esclusi: atlas.pop(f, None)
    for f, e in list(atlas.items()):      # pescati da tipi che non sono pittura (o di cui non si sa il tipo): via
        if e.get('src') != 'scelto' and e.get('ty') not in TYPES:
            atlas.pop(f); print('non è pittura:', f)
    res = list(atlas.values())
    json.dump(res, open(DIR + '/punti.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    json.dump(sorted(scartati), open(DIR + '/scartati.json', 'w'), ensure_ascii=False, indent=0)
    print('atlante:', len(res), '· con uno sguardo diretto:', sum(1 for r in res if any(x['sc'] > 0.55 for x in r['faces'])))

    # ---------- l'apprendimento della notte ----------
    memX += newX; memY += newY
    memX, memY = memX[-10000:], memY[-10000:]
    if memX:
        np.savez_compressed(MEM, X=np.array(memX, dtype=np.float16), y=np.array(memY, dtype=np.int8))
    y = np.array(memY)
    print('memoria:', len(y), 'esempi, sguardi diretti:', int(y.sum()) if len(y) else 0, '; nuovi stanotte:', len(newY))
    if len(y) >= 40 and 0 < y.sum() < len(y):
        from sklearn.linear_model import LogisticRegression
        from sklearn.model_selection import cross_val_score
        X = np.array(memX, dtype=np.float32)
        clf = LogisticRegression(C=2.0, class_weight='balanced', max_iter=3000)
        try: prec = round(float(cross_val_score(clf, X, y, cv=4).mean()), 3)
        except Exception: prec = None
        clf.fit(X, y)
        json.dump({'giro': giro, 'esempi': int(len(y)), 'precisione': prec, 'coef': [round(float(c), 5) for c in clf.coef_[0]],
                   'b': round(float(clf.intercept_[0]), 5)}, open(OCCHIO, 'w'))
        print('secondo occhio riaddestrato, giro', giro, 'precisione', prec)
    else:
        json.dump({'giro': giro, 'esempi': int(len(y)), 'coef': occhio.get('coef') if occhio else None, 'b': b_learn}, open(OCCHIO, 'w'))
