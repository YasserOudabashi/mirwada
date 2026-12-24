"""Anteprima veloce di una figura a griglia, senza scrivere i fogli; segnala i pixel sul bordo della cella.

    python tools/art/anteprima.py OUT.png SCALA figura[,figura] idle,walk,attack 0,2 [colonne]

Le righe sono le direzioni (0 down, 1 up, 2 left, 3 right). Le figure sono gli id di build_griglia.FIGURE."""
import os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
import sys,json; sys.path.insert(0, os.path.join(ROOT, 'tools', 'art'))
from concurrent.futures import ProcessPoolExecutor
import importlib, numpy as np
from PIL import Image
import build_griglia as B
from griglia.pose import frame
A=json.load(open(os.path.join(ROOT, 'data', 'animations.json'))); D='down up left right'.split()
def uno(a):
    fid,an,r=a; m,cat,_=B.FIGURE[fid]; m=importlib.import_module('griglia.figure.'+m); s=A[cat][an]; x=m.ANIM[an]; n=s['frames']
    base={k:v for k,v in x.items() if k not in('chiavi','vista')}
    return [B.rendi(m,p,D[r],getattr(m,'CELLA',64)) for p in frame(x['chiavi'],n,bool(s.get('loop')),base)]
if __name__=='__main__':
    out,k,fids,anims,righe=sys.argv[1],int(sys.argv[2]),sys.argv[3].split(','),sys.argv[4].split(','),[int(i) for i in sys.argv[5].split(',')]
    J=[(f,a,r) for f in fids for a in anims for r in righe]
    with ProcessPoolExecutor(4) as p: R=list(p.map(uno,J))
    for j,fr in zip(J,R):
        for i,im in enumerate(fr):
            al=np.asarray(im)[...,3]>0; b=[n for n,x in zip('su giu sx dx'.split(),(al[0],al[-1],al[:,0],al[:,-1])) if x.any()]
            if b: print('BORDO',*j,i,b)
    c=R[0][0].width; col=int(sys.argv[6]) if len(sys.argv)>6 else 1; ncol=max(len(f) for f in R)
    righe_n=-(-len(R)//col); O=Image.new('RGB',(col*(ncol*(c+2)+6),righe_n*(c+2)),(40,40,50))
    for q,fr in enumerate(R):
        x0=(q//righe_n)*(ncol*(c+2)+6); y=(q%righe_n)*(c+2)
        for i,im in enumerate(fr):
            bg=Image.new('RGBA',(c,c),(190,200,175,255)); bg.alpha_composite(im); O.paste(bg,(x0+i*(c+2)+1,y+1))
    O.resize((O.width*k,O.height*k),0).save(out); print(O.size)
