"""Mette insieme le parti e fa i fogli da guardare."""
import json,glob,os
from PIL import Image,ImageDraw
import sys; sys.path.insert(0,os.path.dirname(__file__)); from concetti import C
A=[x for f in sorted(glob.glob('parti/*/*.json')) for x in json.load(open(f))]; T={os.path.basename(p)[:-4]:p for p in glob.glob('parti/*/t/*.jpg')}
preso={}; ordine=[]; PER=int(os.environ.get('PER','9'))
for k in C:
    L=sorted([x for x in A if k in x['k']],key=lambda x:-x['k'][k][0]); perfilm={}; n=0
    for x in L:
        if x['id'] in preso or perfilm.get(x['film'],0)>=2: continue
        perfilm[x['film']]=perfilm.get(x['film'],0)+1; preso[x['id']]=k; ordine.append((k,x)); n+=1
        if n>=PER: break
os.makedirs('fogli',exist_ok=True); W,H=256,96; col,rig=6,9
for i,(k,x) in enumerate(ordine): x['n']=i; x['c']=k
for p in range(0,len(ordine),col*rig):
    im=Image.new('RGB',(col*(W+6),rig*(H+16)),(20,20,20)); d=ImageDraw.Draw(im)
    for q,(k,x) in enumerate(ordine[p:p+col*rig]):
        t=Image.open(T[x['id']]); t.thumbnail((W,H)); X,Y=(q%col)*(W+6),(q//col)*(H+16); im.paste(t,(X,Y+14)); d.text((X+2,Y+1),f"{x['n']} {k} {x['b']-x['a']:.1f}s",fill=(255,230,80))
    im.save(f'fogli/f{p//(col*rig):02d}.jpg',quality=84)
json.dump([x for _,x in ordine],open('fogli/scelte.json','w'),ensure_ascii=False); print(len(A),len(ordine))
