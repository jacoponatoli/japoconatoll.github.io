"""Mette insieme note, legami e misure in endless-movie/clip.json"""
import json,sys,os,re
Q=os.path.dirname(os.path.abspath(__file__)); F='/home/claude'
mis={x['id']:x for x in json.load(open(sys.argv[1]))} if len(sys.argv)>1 else None
EMO={'pianto':'t','triste':'t','cimitero':'t','sorriso':'g','risata':'g','bacio':'g','abbraccio':'g','ballo':'g','giochi':'g','paura':'p','esplosione':'p','fiamma':'p','incidente':'p','rabbia':'r','corteo':'r','allarme':'a','corsa':'a'}
AL={'vetro':'bottiglia','polvere':'spazzatura','acqua':'onde','stretta':'mani_lavoro','posta':'lettera','scarico':'scarico'}; clip=[]; film={}; taglio=[]
for nota,fogli in (('note1.txt','fogli'),('note2.txt','fogli2')):
    if not os.path.exists(f'{Q}/{nota}'): continue
    S={x['n']:x for x in json.load(open(f'{F}/{fogli}/scelte.json'))}
    for l in open(f'{Q}/{nota}'):
        p=l.split(); 
        if not p: continue
        x=S[int(p[0])]; i,o=[list(dict.fromkeys(AL.get(q,q) for q in z.split(','))) for z in p[1].split('>')]; e=next((z[1] for z in p[2:] if z[0]=='!'),EMO.get(i[0],'')); idd=('a' if nota[4]=='1' else 'b')+p[0]
        taglio.append({k:x[k] for k in ('film','file','a','b','muto')}|{'id':idd})
        m=mis.get(idd) if mis else {'dur':min(6.4,x['b']-x['a']-.28),'luce':(hash(idd)%100)/100,'moto':(hash(idd+'m')%100)/60,'dx':(hash(idd+'d')%100)/50-1}
        if not m or m['dur']<1.1: continue
        t=x['titolo'] if isinstance(x['titolo'],str) else ' '.join(x['titolo'] or []); t=re.sub(r'\s*\(\s*(Part|part|19|18).*','',t).strip(); film.setdefault(x['film'],[t,str(x['anno'] or '')[:4]])
        clip.append({'id':idd,'i':i,'o':o,'dur':m['dur'],'luce':m['luce'],'moto':round(min(1,m['moto']/2.2),3),'dir':round(max(-1,min(1,m['dx'])),2),'emo':e,'volto':1 if 'v' in p[2:] else 0,'f':list(film).index(x['film'])})
leg={}
for l in open(f'{Q}/legami.txt'):
    if l.startswith('#') or ':' not in l: continue
    k,r=l.split(':',1); leg[k]=[]
    for q,b in enumerate(r.split('|')):
        t='c'; b=b.strip()
        if q: t,b=b.split(':',1)
        leg[k]+=[[AL.get(v,v),t.strip()] for v in b.split()]
json.dump(taglio,open(f'{Q}/da_tagliare.json','w'))
INC='a34 b458 b456 b476 b460 a541 b500 b561 b558 b1186 b616 b638 b655 b664 a18 a33'.split()   # l'inizio del film: la vite, il tavolo, la cena, la bocca, l'acqua, la luce, la fabbrica, la vite
json.dump({'incipit':INC,'film':list(film.values()),'legami':leg,'clip':clip},open(f'{Q}/../endless-movie/clip.json','w'),ensure_ascii=False,separators=(',',':'))
ent={k for c in clip for k in c['i']}; print(len(clip),'inquadrature',len(film),'film; uscite senza entrata:',sorted({k for c in clip for k in c['o']}-ent),'; voci dei legami senza inquadrature:',sorted(set(leg)-ent),'; entrate senza legami:',sorted(ent-set(leg)))
