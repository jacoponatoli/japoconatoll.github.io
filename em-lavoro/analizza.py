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
TEMI=[('subject:(steel OR metals OR metalworking)',9),('subject:(automobiles) AND subject:(manufacturing OR industry)',9),('subject:(manufacturing OR factories)',16),('subject:(bread OR bakeries OR wheat OR flour OR milling)',9),('subject:(food)',16),('subject:(cooking OR kitchens)',9),
('subject:(agriculture OR farming OR farms)',16),('subject:(dairy OR milk OR poultry OR eggs OR cattle)',9),('subject:(electricity OR "electric power" OR lighting OR lamps)',12),('subject:(dams OR rivers OR floods OR water)',12),('subject:(railroads)',10),('subject:(telephones OR postal OR communications)',10),('subject:(textiles OR clothing OR sewing OR cotton)',9),
('subject:(printing OR newspapers OR paper)',8),('subject:(money OR banks OR retail OR supermarkets)',9),('subject:(housework OR "home economics" OR appliances OR laundry)',11),('subject:(family OR marriage OR children)',14),('subject:(mental OR psychology OR emotions OR loneliness)',12),('subject:(hospitals OR nursing OR medicine OR babies)',11),
('subject:(accidents OR safety)',10),('subject:(fishing OR ships OR harbors)',10),('subject:(forests OR lumber OR wood OR houses OR construction)',12),('subject:(glass OR bottles OR rubber OR plastics)',9),('subject:(computers OR automation OR technology)',8),('subject:(cities OR "new york")',10),('subject:(insects OR plants OR nature OR weather)',10),
('subject:(music OR dance OR television OR "motion pictures")',9),('subject:(alcohol OR drugs OR smoking OR tobacco)',8),('subject:(schools OR education) AND subject:(children)',7),('subject:(labor OR strikes OR unemployment)',9),('subject:(aging OR death OR religion)',6),('subject:(coal OR mining OR oil)',9),('subject:(tools OR carpentry OR repair)',8),('title:(home movies)',6)]
MUTI=[('title:("man with a movie camera" OR "man with the movie camera") AND mediatype:movies',2),('title:(october OR "ten days that shook") AND eisenstein AND mediatype:movies',1),('title:(mother) AND pudovkin AND mediatype:movies',2),('title:(intolerance) AND 1916 AND mediatype:movies',1),('title:(nosferatu) AND mediatype:movies',1)]
FATTI=set(json.load(open(os.path.join(os.path.dirname(__file__),'fatti.json'))))
film={}
for q,n in TEMI:
    try:
        A=[d for d in cerca(P+f'({q})',70) if d['identifier'] not in FATTI and d['identifier'] not in film]; random.Random(len(q)).shuffle(A)
        for d in A[:n]: film[d['identifier']]={**d,'muto':0}
    except Exception as e: print('ricerca',q,e)
for q,n in MUTI:
    try:
        for d in cerca(q,n):
            if d['identifier'] not in FATTI: film.setdefault(d['identifier'],{**d,'muto':1})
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
    x=min(fs,key=lambda f:int(f['size'])); return x['name'] if int(x['size'])<3e8 else None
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
        r=subprocess.run(['curl','-sL','--max-time','240','-A',UA['User-Agent'],'-o','v.mp4',f'https://archive.org/download/{ident}/{urllib.parse.quote(nm)}'])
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
            best[k]=sorted(best[k],key=lambda z:-z[0])[:10]
        nfilm+=1; print(nfilm,ident,film[ident].get('title'),len(S),int(time.time()-T0),flush=True)
    except Exception as e: print('errore',ident,repr(e)[:150],flush=True)
usati={}
for k in nomi:
    for vv,pp,ident,nm,a,b,(f0,f1) in best[k]:
        key=f'{ident}@{a}'
        if key not in usati:
            n=f'b{K}_{len(usati)}'; w=Image.new('RGB',(f0.width+f1.width+2,f0.height)); w.paste(f0,(0,0)); w.paste(f1,(f0.width+2,0)); w.save(f'out/t/{n}.jpg',quality=80)
            usati[key]={'id':n,'film':ident,'titolo':film[ident].get('title'),'anno':film[ident].get('year'),'muto':film[ident]['muto'],'file':nm,'a':a,'b':b,'k':{}}
        usati[key]['k'][k]=[round(vv,2),round(pp,3)]
json.dump(list(usati.values()),open(f'out/{K}.json','w'))
