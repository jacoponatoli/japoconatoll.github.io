"""Taglia le inquadrature annotate dalla copia migliore di ogni film. Uso: taglia.py PARTE PARTI"""
import sys,os,json,subprocess,urllib.request,urllib.parse,time
import cv2,numpy as np
K,N=int(sys.argv[1]),int(sys.argv[2]); Q=os.path.dirname(os.path.abspath(__file__))
A=json.load(open(Q+'/da_tagliare.json')); FATTI=set(json.load(open(Q+'/tagliati.json'))) if os.path.exists(Q+'/tagliati.json') else set(); A=[x for x in A if x['id'] not in FATTI]; film=sorted({x['film'] for x in A})[K::N]; UA='ENDLESS MOVIE (jacoponatoli.net)'; MAX=6.4
def get(u):
    for k in range(5):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=60).read())
        except Exception as e: err=e; time.sleep(5+8*k)
    raise err
url=lambda f,n:f'https://archive.org/download/{f}/{urllib.parse.quote(n)}'
def legge(p,n=999):
    c=cv2.VideoCapture(p); L=[]
    while len(L)<n:
        ok,f=c.read()
        if not ok: break
        L.append(f)
    c.release(); return L
def estrai(src,a,d,out,audio):
    r=subprocess.run(['timeout','150','ffmpeg','-y','-loglevel','error','-user_agent',UA,'-ss',f'{a:.3f}','-i',src,'-t',f'{d:.3f}','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p']+(['-c:a','aac','-b:a','128k','-ac','1'] if audio else ['-an'])+[out],capture_output=True,text=True)
    return r.returncode==0 and os.path.exists(out) and os.path.getsize(out)>3000
g=lambda f:cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(40,30),interpolation=cv2.INTER_AREA).astype(float)
def simile(a,b):
    a=g(a);b=g(b);a-=a.mean();b-=b.mean();return float((a*b).sum()/(np.sqrt((a*a).sum()*(b*b).sum())+1e-6))
os.makedirs('out/c',exist_ok=True); R=[]; T0=time.time()
for f in film:
    try: fs=get(f'https://archive.org/metadata/{f}')['files']
    except Exception as e: print('metadati',f,e); continue
    fs=[x for x in fs if x['name'].lower().endswith(('.mp4','.mpeg','.mpg','.m4v','.ogv')) and int(x.get('size',0) or 0)<2.2e9]
    def voto(x):
        h=int(float(x.get('height',0) or 0)); n=x['name'].lower(); return (min(h,576), 1 if n.endswith('.mp4') else 0, int(x.get('size',0) or 0))
    fs.sort(key=voto,reverse=True)
    for x in [y for y in A if y['film']==f]:
      if time.time()-T0>18*60: print('tempo',x['id']); continue
      try:
          a,b=x['a']+.13,x['b']-.15; 
          if b-a>MAX: a=b-MAX
          d=b-a; ok=False; picc=estrai(url(f,x['file']),a,d,'p.mp4',not x['muto']); P=legge('p.mp4') if picc else []
          if not P: print('niente',f,x['id']); continue
          src='p.mp4'
          for m in fs[:2]:
              if m['name']==x['file']: break
              if estrai(url(f,m['name']),a,d,'g.mp4',not x['muto']):
                  G=legge('g.mp4')
                  if len(G)>8 and simile(G[len(G)//2],P[len(P)//2])>.8 and simile(G[2],P[2])>.72 and simile(G[-3],P[-3])>.72: src='g.mp4'; break
          L=legge(src); M=np.max(np.stack([cv2.cvtColor(q,cv2.COLOR_BGR2GRAY) for q in L[::6]]).astype(np.uint8),axis=0); H,W=M.shape
          col=np.where(np.percentile(M,80,axis=0)>26)[0]; rig=np.where(np.percentile(M,80,axis=1)>26)[0]
          x0,x1,y0,y1=(col[0],col[-1]+1,rig[0],rig[-1]+1) if len(col)>W*.5 and len(rig)>H*.5 else (0,W,0,H)
          mg=lambda v,t:min(v+int(t*.008)+(2 if v>t*.01 else 0),t); x0=mg(x0,W); y0=mg(y0,H); x1=W-mg(W-x1,W); y1=H-mg(H-y1,H)
          w,h=(x1-x0)//2*2,(y1-y0)//2*2
          pr=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=sample_aspect_ratio','-of','csv=p=0',src],capture_output=True,text=True).stdout.strip().strip(',')
          try: n1,n2=map(int,pr.split(':')); sar=n1/n2 if n1 and n2 else 1
          except Exception: sar=1
          ph=min(440,h); pw=int(round(w*sar*ph/h/2))*2; ph=ph//2*2
          out=f"out/c/{x['id']}.mp4"; af=f'highpass=f=60,loudnorm=I=-21:TP=-3:LRA=9,afade=t=in:d=0.07,afade=t=out:st={max(0,d-.12):.2f}:d=0.1'
          cmd=['ffmpeg','-y','-loglevel','error','-i',src,'-vf',f'crop={w}:{h}:{x0}:{y0},scale={pw}:{ph}:flags=lanczos,setsar=1,fps=24','-c:v','libx264','-preset','slow','-crf','28','-maxrate','680k','-bufsize','1100k','-profile:v','main','-pix_fmt','yuv420p','-g','24','-movflags','+faststart']
          has=(not x['muto']) and 'audio' in subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_type','-of','csv=p=0',src],capture_output=True,text=True).stdout
          cmd+=(['-af',af,'-c:a','aac','-b:a','40k','-ar','32000','-ac','1'] if has else ['-an'])+[out]
          if subprocess.run(cmd).returncode: print('taglio',f,x['id']); continue
          S=[cv2.resize(cv2.cvtColor(q,cv2.COLOR_BGR2GRAY),(96,72),interpolation=cv2.INTER_AREA) for q in legge(out)]; fl=[cv2.calcOpticalFlowFarneback(p,q,None,.5,3,13,3,5,1.1,0) for p,q in zip(S[::4],S[2::4])]
          mo=float(np.mean([np.linalg.norm(z,axis=2).mean() for z in fl])) if fl else 0; dx=float(np.mean([z[...,0].mean() for z in fl])) if fl else 0
          R.append({'id':x['id'],'dur':round(len(S)/24,3),'luce':round(float(np.mean(S))/255,3),'moto':round(mo,3),'dx':round(dx,3),'hd':src=='g.mp4','kb':os.path.getsize(out)//1024,'w':int(pw),'h':int(ph),'audio':has}); print(R[-1],flush=True)
      except Exception as e: print('ERRORE',f,x['id'],repr(e)[:300],flush=True)
json.dump(R,open(f'out/m{K}.json','w'))
