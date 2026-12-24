"""PROTOCOL7.md. Usage: python3 studies4.py -> results/studies4.json (deterministic)."""
import csv,json,math,os,sys
from collections import Counter
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import study as st
H=os.environ.get('C2PF_HOME') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC=os.path.dirname(os.path.abspath(__file__)); N=st.N; T=st.tabs[.1]; G=(1.,1.26,1.41); SG=(.1,.2,.4); CL=('small','medium','large'); UN=(.01,.001,.0001); ZN=(1,2,3)
need=lambda l:np.searchsorted(T,l*(1-1e-12))+1
r=np.random.default_rng(st.SEED); e=np.exp(r.uniform(math.log(T[0]),math.log(T[15]),N)); z=r.standard_normal(N); n=need(1.5*e)
plan={1:n.astype(float),2:np.ceil(np.maximum(n,2)*2-1e-9),3:np.ceil(np.maximum(n,3)*1.5-1e-9)}
left=lambda U,zn:np.floor(U*(zn-1)/zn+1e-9)
def meas(U,zn):
    M=[]
    for g in G:
        for s in SG:
            nt=need(e*g*np.exp(s*z)); M.append((float((nt>U).mean()),float((nt<=left(U,zn)).mean())))
    return {'nodes':float(U.mean()),'zones':zn,'rev':[M[4][0],min(m[0] for m in M),max(m[0] for m in M)],'zone_ok':[M[4][1],min(m[1] for m in M),max(m[1] for m in M)]}
def avail(u,k,b=0.,m=1.): return (1-b*u)*(1-(1-b)*u)*(1-(1-b)*m*u)**(k-1)
def admissible(t,k,b=0.,m=1.): return [i for i in range(3) if avail(UN[i],k,b,m)>=t/100-1e-12]
S={'conv3':meas(plan[3],3),'conv3_no_reserve':meas(np.maximum(n,3).astype(float),3)}; C={zn:meas(plan[zn],zn) for zn in ZN}
R={'policies':S,'by_zone':C,'rlo':[]}
def pick(t,k):
    A=admissible(t,k)
    if not A: return None
    return A[0],min(A,key=lambda i:(C[ZN[i]]['nodes'],i))
for k in (5,1):
    for t in (95.,99.,99.5,99.9,99.95):
        p=pick(t,k); R['rlo'].append({'k':k,'rlo':t,'first':p and CL[p[0]],'fewest':p and CL[p[1]],'nodes_first':p and C[ZN[p[0]]]['nodes'],'nodes_fewest':p and C[ZN[p[1]]]['nodes']})
Q=[float(x['request']) for x in csv.DictReader(open(H+'/data/objectives_DG.csv')) if x['request']]; R['targets']={str(a):b for a,b in sorted(Counter(Q).items())}
R['portfolio']={}
for k in (1,2,3,4,5):
    P=[pick(t,k) for t in Q]; ok=[p for p in P if p]
    R['portfolio'][k]={'none':len(P)-len(ok),'conv3':S['conv3']['nodes'],**{nm:{'nodes':float(np.mean([C[ZN[p[j]]]['nodes'] for p in ok])),'classes':dict(Counter(CL[p[j]] for p in ok)),'reserve':sum(p[j]>0 for p in ok)} for j,nm in enumerate(('first','fewest'))}}
R['availability']=[{'k':k,'b':b,'m':m,**{c:0 for c in CL+('none',)},**Counter((CL[a[0]] if (a:=admissible(t,k,b,m)) else 'none') for t in Q)} for m in (1,2,5,10) for b in (0,.25,.5,1) for k in range(1,6)]
json.dump(R,open(H+'/results/studies4.json','w'),indent=1)
if __name__=='__main__':
    for k in ('policies','by_zone'): 
        for a,b in R[k].items(): print(k,a,b)
    for x in R['rlo']: print(x)
    print(R['targets']); 
    for a,b in R['portfolio'].items(): print(a,b)
    for x in R['availability']: print(x)
