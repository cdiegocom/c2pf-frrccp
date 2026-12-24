"""PROTOCOL3.md. Usage: python3 studies3.py -> results/studies3.json (deterministic)."""
import csv, json, math, os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import study as st
H=os.environ.get('C2PF_HOME') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC=os.path.dirname(os.path.abspath(__file__)); N=st.N; T=st.tabs[.1]; G=(1.,1.26,1.41); SG=(.1,.2,.4); UP=np.array([2,8,16]); R={'equal':[],'zones':[],'margin':[]}
need=lambda l:np.searchsorted(T,l*(1-1e-12))+1
r=np.random.default_rng(st.SEED); lo,hi=math.log(T[0]),math.log(T[15]); e=np.exp(r.uniform(lo,hi,N)); z=r.standard_normal(N); ne=need(e)
left=lambda U,zn:np.floor(U*(zn-1)/zn+1e-9)
def anchored(margin,zn): return np.ceil(np.maximum(need((1+margin)*e),zn)*zn/(zn-1)-1e-9).astype(int)
def calib(target,zn):
    a,b=0.,20.
    for _ in range(50):
        m=(a+b)/2
        if np.maximum(need((1+m)*e),zn).mean()<target: a=m
        else: b=m
    return b,np.maximum(need((1+b)*e),zn)
def multiple(target,zn):
    a,b=0.,20.; f=lambda m:np.ceil(np.maximum(need((1+m)*e),zn)/zn)*zn
    for _ in range(50):
        m=(a+b)/2
        if f(m).mean()<target: a=m
        else: b=m
    return f(b)
for rlo,up,zn in (('99%',8,2),('99.9%',16,3)):
    C=np.maximum(UP[np.minimum(np.searchsorted(UP,ne),2)],up); zc=np.where(C==16,3,2); A=anchored(.5,zn); hC,HC=calib(C.mean(),zn); hA,HA=calib(A.mean(),zn); HM=multiple(A.mean(),zn)
    for g in G:
        for s in SG:
            nt=need(e*g*np.exp(s*z)); m=lambda U,zz:{'nodes':float(U.mean()),'rev':float((nt>U).mean()),'zone_ok':float((nt<=left(U,zz)).mean())}
            d=st.ci((nt<=left(A,zn)).astype(float)-(nt<=left(HA,zn)).astype(float))
            R['equal'].append({'rlo':rlo,'g':g,'sigma':s,'class':m(C,zc),'head_class':m(HC,zn),'h_class':float(hC),'anchored':m(A,zn),'head_anchored':m(HA,zn),'h_anchored':float(hA),'head_multiple':m(HM,zn),'anchored_minus_head':d})
            for mg in (.25,.5,1.): R['margin'].append({'rlo':rlo,'g':g,'sigma':s,'margin':mg,**m(anchored(mg,zn),zn)})
            if zn==3: R['zones'].append({'g':g,'sigma':s,**{str(k):m(A,k)['zone_ok'] for k in (1,2,3)}})
X=list(csv.DictReader(open(H+'/results/iac_commits.csv'))); repo={}; seen=set()
for x in X:
    if x['commit'] not in seen: seen.add(x['commit']); repo.setdefault(x['repository'],[]).append(int(bool(x['sizing_change'])))
repo=[v for v in repo.values() if len(v)>=20]; q=np.quantile([len(v) for v in repo],.99); sh=lambda L:[len(L),sum(map(len,L)),sum(map(sum,L))/sum(map(len,L))]
R['public']={'min20':sh(repo),'min50':sh([v for v in repo if len(v)>=50]),'no_top1pct':sh([v for v in repo if len(v)<=q])}
json.dump(R,open(H+'/results/studies3.json','w'),indent=1)
if __name__=='__main__':
    p=lambda d:[round(d['nodes'],1),round(100*d['rev'],1),round(100*d['zone_ok'],1)]
    for x in R['equal']: print(x['rlo'],x['g'],x['sigma'],'class',p(x['class']),'head=class',p(x['head_class']),'anch',p(x['anchored']),'head=anch',p(x['head_anchored']),'h %.2f %.2f'%(x['h_class'],x['h_anchored']),[round(100*v,2) for v in x['anchored_minus_head']])
    for x in R['zones']: print({k:round(v,3) for k,v in x.items()})
    for x in R['margin']:
        if (x['g'],x['sigma'])==(1.26,.2): print(x['rlo'],x['margin'],p(x))
    print(R['public'])
