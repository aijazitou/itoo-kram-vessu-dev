"""Link preview: tags, picture, and make_live.py (no browser, no family data)."""
import os,sys,subprocess,tempfile
S=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'));bad=[];n=0
def ck(name,c):
    global n;n+=1
    if not c: bad.append(name);print('FAIL',name)
read=lambda *a:open(os.path.join(*a),encoding='utf-8').read()
for f in ('tree.html','index.html'):
    h=read(S,f)
    for t in ('og:title','og:description','og:image'): ck(f+' has '+t,h.count('property="%s"'%t)==1)
img=os.path.join(S,'icons','share.jpg')
ck('picture exists and is under 300 KB',os.path.isfile(img) and os.path.getsize(img)<300_000)
raw=lambda *a:open(os.path.join(*a),'rb').read()
for i in ('icon-192.png','icon-512.png','apple-touch-icon.png'):
    ck('live icon kept '+i,os.path.isfile(os.path.join(S,'icons','live',i)) and raw(S,'icons','live',i)!=raw(S,'icons',i))
with tempfile.TemporaryDirectory() as d:
    tool=os.path.join(S,'tools','make_live.py')
    if '-dev' in read(S,'tree.html'):
        ck('make_live writes',subprocess.call([sys.executable,tool,'--write','--out',d],stdout=subprocess.DEVNULL)==0)
        ck('icons folder is not copied',not os.path.exists(os.path.join(d,'icons')))
        ck('live address',all('itoo-kram-vessu/icons/share.jpg' in read(d,f) for f in ('tree.html','index.html')))
        ck('live manifest has no dev blue','#1F66B0' not in read(d,'manifest.webmanifest'))
        ck('make_live --check passes',subprocess.call([sys.executable,tool,'--check',d],stdout=subprocess.DEVNULL)==0)
print('t_preview: %d checks, %d failed'%(n,len(bad)));sys.exit(1 if bad else 0)
