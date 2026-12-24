"""PROTOCOL8.md. Usage: python3 studies5.py -> results/studies5.json (deterministic)."""
import csv,json,os
from collections import Counter
H=os.environ.get('C2PF_HOME') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC=os.path.dirname(os.path.abspath(__file__)); CL=('small','medium','large'); U=(.01,.001,.0001)
u=lambda i,q:U[i] if i==0 else q*U[i]+(1-q)*U[0]
def cls(t,k,q): return next((CL[i] for i in range(3) if (1-u(i,q))**k>=t/100-1e-12),'none')
Q=[float(x['request']) for x in csv.DictReader(open(H+'/data/objectives_DG.csv')) if x['request']]
R={'classes':[{'k':k,'q':q,**{c:0 for c in CL+('none',)},**Counter(cls(t,k,q) for t in Q)} for k in (1,2,3,5) for q in (1,.999,.99,.95,.9)]}
R['least_q']=[{'k':k,'rlo':t,'q':(U[0]-(1-(t/100)**(1/k)))/(U[0]-U[2])} for k in (1,2,3,5) for t in (99.9,99.95)]
json.dump(R,open(H+'/results/studies5.json','w'),indent=1)
for v in R.values():
    for x in v: print(x)
