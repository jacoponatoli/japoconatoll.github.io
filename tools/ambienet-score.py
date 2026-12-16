"""AMBIENET — the score as a web page (jacoponatoli.net/ambienet/score).
The score is drawn in a Claude Design canvas (Main.dc.html). Every time the score changes, run:
    python3 tools/ambienet-score.py path/to/Main.dc.html ambienet/score/index.html
The page shows the whole sheet fitted to the width of the screen; a click zooms to 1:1 where you clicked, another click
goes back."""
import re,sys
src,out=sys.argv[1],sys.argv[2]
s=open(src,encoding='utf-8').read()
helm=re.search(r'<helmet>(.*?)</helmet>',s,re.S).group(1)
body=re.search(r'</helmet>\s*(.*?)\s*</x-dc>',s,re.S).group(1)
w=int(re.search(r'width: (\d+)px',body).group(1))
page=f'''<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AMBIENET — score</title>
<meta name="description" content="AMBIENET by Jacopo Natoli — the graphic score: an hour like any other of endless ambient music generated from the internet.">
{helm.strip()}
<style>
html,body{{margin:0;background:#f3f0e8}}
#sc{{width:{w}px;transform-origin:0 0;cursor:zoom-in}}
body.full #sc{{cursor:zoom-out}}
#back{{position:fixed;top:12px;right:14px;z-index:2;font:12px/1 ui-monospace,Menlo,Consolas,monospace;letter-spacing:.16em;text-transform:uppercase;color:#141414;background:rgba(243,240,232,.92);padding:9px 12px;border:1px solid #141414;border-radius:999px;text-decoration:none}}
#back:hover{{background:#141414;color:#f3f0e8}}
</style>
</head>
<body>
<a id="back" href="../">← AMBIENET</a>
<div id="sc">
{body}
</div>
<script>
const sc=document.getElementById('sc'),W={w};let full=false;
const k=()=>full?1:Math.min(1,innerWidth/W);
function fit(px,py){{const z=k();sc.style.transform='scale('+z+')';document.body.style.width=(W*z)+'px';document.body.style.height=(sc.offsetHeight*z)+'px';document.body.classList.toggle('full',full);
  document.documentElement.style.overflowX=full?'auto':'hidden';if(px!=null)scrollTo(px*z-innerWidth/2,py*z-innerHeight/2)}}
addEventListener('resize',()=>fit());fit();if(document.fonts)document.fonts.ready.then(()=>fit());
sc.addEventListener('click',e=>{{if(getSelection().toString())return;const z=k(),px=e.pageX/z,py=e.pageY/z;full=!full;fit(px,py)}});
</script>
</body>
</html>
'''
open(out,'w',encoding='utf-8').write(page)
print('wrote',out,len(page))
