"""Cerca film negli archivi aperti, li divide in inquadrature, guarda con CLIP cosa c'è dentro. Uso: analizza.py PARTE PARTI"""
import sys,os,re,json,subprocess,urllib.request,urllib.parse,time,random
import cv2,torch,open_clip
from PIL import Image
sys.path.insert(0,os.path.dirname(__file__)); from concetti import C,NEG
K,N=int(sys.argv[1]),int(sys.argv[2]); T0=time.time(); LIM=float(os.environ.get('MINUTI','75'))*60
UA={'User-Agent':'ENDLESS MOVIE (jacoponatoli.net)'}
def get(u,t=60):
    for k in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t).read()
        except Exception as e: err=e; time.sleep(4+6*k)
    raise err
def cerca(q,n):
    u='https://archive.org/advancedsearch.php?'+urllib.parse.urlencode({'q':q,'fl[]':['identifier','title','year'],'rows':n,'output':'json','sort[]':'downloads desc'},doseq=True)
    return json.loads(get(u))['response']['docs']
P='collection:prelinger AND mediatype:movies AND '
TEMI=[('factory OR manufacturing',14),('steel OR metal',5),('automobile AND (assembly OR factory)',5),('food OR cooking OR kitchen',12),('bread OR baking OR wheat',5),('farm OR agriculture',8),('dairy OR milk OR eggs',5),
('home OR housework OR family',14),('dating OR marriage OR "social guidance"',12),('emotions OR "mental health" OR psychology',10),('electricity OR power OR dam',8),('water OR river OR flood',7),('railroad OR train',6),('telephone OR communication',7),
('money OR banking OR shopping OR supermarket',7),('newspaper OR printing',4),('textile OR clothing OR sewing',5),('school OR children',8),('health OR hospital OR medical',8),('safety OR accident',9),('city OR "new york" OR urban',8),('ship OR harbor OR fishing',5),('airplane OR aviation',4),
('computer OR automation',6),('forest OR lumber OR wood',4),('nature OR plants OR insects',5),('music OR dance',5),('sleep OR posture OR hygiene',5),('work OR labor OR strike',8),('office OR typing',4),('war OR atomic',4),('photography OR film OR television',5),('old age OR death OR religion',4)]
MUTI=[('title:("man with a movie camera") AND mediatype:movies',1),('title:("battleship potemkin") AND mediatype:movies',1),('title:(strike) AND creator:(eisenstein) AND mediatype:movies',1),('title:(october) AND creator:(eisenstein) AND mediatype:movies',1),('title:(sunrise) AND (murnau) AND mediatype:movies',1),('title:(mother) AND pudovkin AND mediatype:movies',1),('title:("broken blossoms") AND mediatype:movies',1),('title:(intolerance) AND griffith AND mediatype:movies',1),('title:(lumiere) AND mediatype:movies AND year:[1895 TO 1905]',4)]
film={}
for q,n in TEMI:
    try:
        for d in cerca(P+f'({q})',n): film.setdefault(d['identifier'],{**d,'muto':0})
    except Exception as e: print('ricerca',q,e)
for q,n in MUTI:
    try:
        for d in cerca(q,n): film.setdefault(d['identifier'],{**d,'muto':1})
    except Exception as e: print('ricerca',q,e)
ids=sorted(film); random.Random(7).shuffle(ids); miei=ids[K::N]; print('film in tutto',len(ids),'miei',len(miei),flush=True)
m,_,pre=open_clip.create_model_and_transforms('ViT-B-32',pretrained='openai'); m.eval(); tok=open_clip.get_tokenizer('ViT-B-32')
nomi=list(C); 
with torch.no_grad():
    t=m.encode_text(tok(['a film still of '+C[k] for k in nomi]+['a film still of '+x for x in NEG])); t/=t.norm(dim=-1,keepdim=True)
os.makedirs('out/t',exist_ok=True); best={k:[] for k in nomi}; nfilm=0
def file(ident):
    j=json.loads(get(f'https://archive.org/metadata/{ident}')); fs=[f for f in j.get('files',[]) if f.get('name','').lower().endswith(('.mp4','.ogv'))]
    fs=[f for f in fs if int(f.get('size',0) or 0)>1e6]
    if not fs: return None
    return min(fs,key=lambda f:int(f['size']))['name']
def tagli(path):
    c=cv2.VideoCapture(path); fps=c.get(5) or 25; pr=None; cut=[0]; i=0; storia=[]
    while True:
        ok,f=c.read()
        if not ok: break
        g=cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2HSV),(64,48),interpolation=cv2.INTER_AREA)
        if pr is not None:
            d=float(cv2.absdiff(g,pr).mean()); media=sum(storia[-24:])/max(1,len(storia[-24:]))
            if d>16 and d>media*2.6 and i-cut[-1]>8: cut.append(i)
            storia.append(d)
        pr=g; i+=1
    cut.append(i); c.release(); return cut,fps,i
for ident in miei:
    if time.time()-T0>LIM: print('tempo finito'); break
    try:
        nm=file(ident)
        if not nm: continue
        r=subprocess.run(['curl','-sL','--max-time','420','-A',UA['User-Agent'],'-o','v.mp4',f'https://archive.org/download/{ident}/{urllib.parse.quote(nm)}'])
        if r.returncode or os.path.getsize('v.mp4')<5e5: print('no',ident); continue
        cut,fps,tot=tagli('v.mp4'); seg=[(a,b) for a,b in zip(cut,cut[1:]) if 1.6<=(b-a)/fps<=14]
        c=cv2.VideoCapture('v.mp4'); ims=[];
        want={}
        for s,(a,b) in enumerate(seg):
            z=max(2,int(.12*fps)); want.setdefault(a+z,[]).append((s,0)); want.setdefault((a+b)//2,[]).append((s,1)); want.setdefault(b-z-1,[]).append((s,2))
        fr={}; i=0
        while True:
            if not c.grab(): break
            if i in want:
                ok,f=c.retrieve()
                if ok:
                    p=Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB)); p.thumbnail((224,224))
                    for w in want[i]: fr[w]=p
            i+=1
        c.release(); S=[s for s in range(len(seg)) if all((s,j) in fr for j in range(3))]
        if not S: continue
        E=[]
        with torch.no_grad():
            L=[pre(fr[(s,j)]) for s in S for j in range(3)]
            for q in range(0,len(L),96):
                e=m.encode_image(torch.stack(L[q:q+96])); E.append(e/e.norm(dim=-1,keepdim=True))
        sim=(100*torch.cat(E)@t.T).view(len(S),3,-1).mean(1); pr=sim.softmax(-1); neg=pr[:,len(nomi):].sum(-1)
        for ki,k in enumerate(nomi):
            v,ix=(sim[:,ki]-6*(neg>.35).float()).topk(min(2,len(S)))
            for vv,x in zip(v.tolist(),ix.tolist()):
                a,b=seg[S[x]]; best[k].append((vv,pr[x,ki].item(),ident,nm,round(a/fps,2),round(b/fps,2),[fr[(S[x],0)],fr[(S[x],2)]]))
            best[k]=sorted(best[k],key=lambda z:-z[0])[:9]
        nfilm+=1; print(nfilm,ident,film[ident].get('title'),len(S),int(time.time()-T0),flush=True)
    except Exception as e: print('errore',ident,repr(e)[:150],flush=True)
usati={}
for k in nomi:
    for vv,pp,ident,nm,a,b,(f0,f1) in best[k]:
        key=f'{ident}@{a}'
        if key not in usati:
            n=f'{K}_{len(usati)}'; w=Image.new('RGB',(f0.width+f1.width+2,f0.height)); w.paste(f0,(0,0)); w.paste(f1,(f0.width+2,0)); w.save(f'out/t/{n}.jpg',quality=80)
            usati[key]={'id':n,'film':ident,'titolo':film[ident].get('title'),'anno':film[ident].get('year'),'muto':film[ident]['muto'],'file':nm,'a':a,'b':b,'k':{}}
        usati[key]['k'][k]=[round(vv,2),round(pp,3)]
json.dump(list(usati.values()),open(f'out/{K}.json','w'))
