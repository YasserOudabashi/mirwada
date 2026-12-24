"""Quali file del sito mandare: confronta build/dashboard con l'elenco di list_files (il file JSON che da' lo strumento).

    python tools/dashboard/cambiati.py ELENCO.json

Stampa la lista {as, path} per publish_files, la versione viva (base_version) e scrive build/dashboard/pub/index.html (la pagina con
l'intestazione completa, da mandare come index.html). Al massimo 256 file e 64 MB per volta."""
import json,re,sys,hashlib,os
t=open(sys.argv[1]).read(); i=t.index('"files":['); d=json.JSONDecoder().raw_decode(t[t.index('{'):])[0]; on={f['path']:f.get('sha256') for f in d['files']}
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); R=os.path.join(ROOT,'build','dashboard')+'/'
p=open(os.path.join(ROOT,'tools','dashboard','pagina.html'),encoding='utf-8').read(); r=p.split('\n')
head='<!doctype html><html><head><meta charset="utf-8"><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"><style>:root{color-scheme:light;box-sizing:border-box;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}html{scroll-padding-top:env(safe-area-inset-top,0px)}body{margin:0;padding:0;font:14px -apple-system,BlinkMacSystemFont,sans-serif;background:#fff;color:#000}img{max-width:100%}[hidden]:not([hidden=until-found i]){display:none!important}</style>'
os.makedirs(R+'pub',exist_ok=True)
open(R+'pub/index.html','w',encoding='utf-8').write(head+r[0]+'\n'+r[1]+'</head><body>\n'+'\n'.join(r[2:]).rstrip('\n')+'\n\n</body></html>')
out=[]
for b,_,fs in os.walk(R):
    for f in fs:
        q=os.path.relpath(os.path.join(b,f),R)
        if q.endswith('.import') or q.startswith('pub') or q in('index.html','consumo.json',): continue
        if q=='foto/foto.json' and q not in on: continue
        if on.get(q)!=hashlib.sha256(open(R+q,'rb').read()).hexdigest(): out.append({"as":q,"path":R+q})
idx=hashlib.sha256(open(R+'pub/index.html','rb').read()).hexdigest()
if on.get('index.html')!=idx: out.append({"as":"index.html","path":R+'pub/index.html'})
print(len(out), json.dumps(out)); print('versione',d.get('version'))
loc={os.path.relpath(os.path.join(b,f),R) for b,_,fs in os.walk(R) for f in fs}
print('online non piu qui:',[q for q in on if q not in loc and not q.startswith('foto/')][:20])
