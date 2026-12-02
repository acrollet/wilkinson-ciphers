import json,re,difflib,sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import importlib, decode
from decode import get,head,norm
def find(M,p,c,w,r0):
    best=(0,None)
    for r,t in M.get(str(p),{}).get(str(c),{}).items():
        s=difflib.SequenceMatcher(None,norm(head(t)),w.replace('f','s')).ratio()
        if s>best[0] or (s==best[0] and best[1] is not None and abs(int(r)-r0)<abs(best[1]-r0)): best=(s,int(r))
    return best
for name in sys.argv[1:]:
    M=json.load(open(name)); ok=0; bad=[]
    for l in open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'truth.tsv')):
        p,c,r,w=l.split(); r=int(r)
        b=find(M,p,c,w,r)
        if b[1]==r: ok+=1
        else: bad.append(f'{p}.{c}.{r} {w}->{b[1]}')
    print(name.split('/')[-1], ok, 'bad:', '; '.join(bad))
