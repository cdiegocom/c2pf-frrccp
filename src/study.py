"""Analytical study of PROTOCOL.md. Usage: python3 study.py  -> results/results.json (deterministic)."""
import json, math, os
import numpy as np
from scipy.stats import beta
HERE=os.environ.get('C2PF_HOME') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED,N=20261224,200_000
T,PLO=0.5,0.90
CLASSES=[('small',1,2),('medium',4,8),('large',8,16)]
AVAIL={'small':.99,'medium':.999,'large':.9999}

def erlang_c(c,a):
    b=1.0
    for k in range(1,c+1): b=a*b/(k+a*b)
    r=a/c
    return b/(1-r+r*b)
CAP=1.0  # utilisation cap; 1.0 in the protocol, 0.8 in the post-hoc sensitivity analysis
def attain(l,c,S):
    """P(response time <= T) in M/M/c."""
    a=l*S
    if a>=c: return 0.0
    mu=1/S; pw=erlang_c(c,a); d=c-1-a
    extra = mu*T if abs(d)<1e-9 else (1-math.exp(-mu*T*d))/d
    return 1-math.exp(-mu*T)*(1+pw*extra)
def lmax(n,S):
    lo,hi=0.0,CAP*2*n/S
    for _ in range(100):
        m=(lo+hi)/2
        if attain(m,2*n,S)>=PLO: lo=m
        else: hi=m
    return lo
NMAX=400
def table(S): return np.array([lmax(n,S) for n in range(1,NMAX+1)])
def need(l,tab): 
    r=np.searchsorted(tab,l*(1-1e-12))+1
    assert r.max()<=NMAX; return r
UP=np.array([c[2] for c in CLASSES])
def cls(n): return UP[np.minimum(np.searchsorted(UP,n),2)]
def calibrate(e,tab,target):
    lo,hi=0.0,5.0
    for _ in range(60):
        m=(lo+hi)/2
        if need(e*(1+m),tab).mean()<target: lo=m
        else: hi=m
    return hi
def ci(x):
    m=float(x.mean()); return [m,m-1.96*float(x.std(ddof=1))/math.sqrt(len(x)),m+1.96*float(x.std(ddof=1))/math.sqrt(len(x))]
def scenario(g,s,S,tab):
    rng=np.random.default_rng(SEED)
    e=np.exp(rng.uniform(math.log(tab[0]),math.log(tab[15]),N)); z=rng.standard_normal(N)
    nt=need(e*g*np.exp(s*z),tab); ne=need(e,tab)
    P={'direct':ne,'class':cls(ne),'guarded':cls(need(1.41*e,tab))}
    h1=calibrate(e,tab,P['class'].mean()); h2=calibrate(e,tab,P['guarded'].mean())
    P['headroom']=need((1+h1)*e,tab); P['headroom_g']=need((1+h2)*e,tab)
    out={'g':g,'sigma':s,'S':S,'h':h1,'h_g':h2,'strategies':{}}
    for k,U in P.items():
        out['strategies'][k]={'rev':ci((nt>U).astype(float)),'meanU':float(U.mean()),'ratio':float((U/nt).mean())}
    d=lambda a,b: ci((nt>P[a]).astype(float)-(nt>P[b]).astype(float))
    out['class_minus_headroom']=d('class','headroom'); out['guarded_minus_headroom_g']=d('guarded','headroom_g'); out['class_minus_direct']=d('class','direct')
    out['by_class']={}
    c0=P['class']
    for name,_,u in CLASSES:
        m=c0==u; out['by_class'][name]={'share':float(m.mean()),'rev':float((nt[m]>u).mean())}
    # position of the estimate inside the class's load interval (upper half in log scale)
    return out
res={'seed':SEED,'N':N}
tabs={S:table(S) for S in (.05,.1,.2)}
res['envelope']={str(S):{n:float(tabs[S][u-1]) for n,_,u in CLASSES} for S in tabs}
res['lmax1']={str(S):float(tabs[S][0]) for S in tabs}
res['scenarios']=[scenario(g,s,S,tabs[S]) for S in (.05,.1,.2) for g in (1.,1.26,1.41) for s in (.1,.2,.4)]
CAP=0.8; tc=table(.1); res['cap80']=[scenario(g,s,.1,tc) for g in (1.,1.26,1.41) for s in (.1,.2,.4)]; res['envelope_cap80']={n:float(tc[u-1]) for n,_,u in CLASSES}; CAP=1.0
res['util']={n:float(tabs[.1][u-1]*.1/(2*u)) for n,_,u in CLASSES}
res['availk']={k:[v**d for d in range(1,6)] for k,v in AVAIL.items()}
res['avail5']={k:v**5 for k,v in AVAIL.items()}
# class map
A=res['avail5']; tab=tabs[.1]
def pick_load(l): 
    n=int(need(np.array([l]),tab)[0]); return next((i for i,c in enumerate(CLASSES) if c[2]>=n),None)
def pick_rlo(r): return next((i for i,c in enumerate(CLASSES) if A[c[0]]>=r-1e-12),None)
rl=[.95,.99,.995,.999,.9995,.9999]
loads=np.exp(np.linspace(math.log(tab[0]),math.log(tab[15]),1001))
res['map']=[{'rlo':r,'by_rlo':None if pick_rlo(r) is None else CLASSES[pick_rlo(r)][0],
  'share_load_only_short':None if pick_rlo(r) is None else float(np.mean([pick_load(l)<pick_rlo(r) for l in loads])),'by_depth':[next((c[0] for c in CLASSES if AVAIL[c[0]]**d>=r-1e-12),None) for d in range(1,6)],
  'share_rlo_decides':None if pick_rlo(r) is None else float(np.mean([pick_rlo(r)>pick_load(l) for l in loads]))} for r in rl]
# worked example, Store Integration
l=60.0; ex=[]
for n,_,u in CLASSES:
    p=attain(l,2*u,.1); a=A[n]
    ex.append({'class':n,'P':p,'A':a,'SLOc':min(1,a/.95),'Pc':min(1,p/.90),'Rc':min(1,(1-.9995)/(1-a))})
for x in ex: x['score']=(x['SLOc']+x['Pc']+x['Rc'])/3
res['example']={'load':l,'S':.1,'rows':ex,'need':int(need(np.array([l]),tab)[0])}
def cp(k,n): return [k/n, float(beta.ppf(.025,k,n-k+1)), float(beta.ppf(.975,k+1,n-k))]
res['cp']={'2_82':cp(2,82),'2_44':cp(2,44),'2_63':cp(2,63)}
json.dump(res,open(HERE+'/results/results.json','w'),indent=1)
if __name__=='__main__':
    print(res['envelope'],res['lmax1']); print(res['avail5']); 
    for m in res['map']: print(m)
    for x in ex: print(x)
    print(res['cp'],res['util'],res['envelope_cap80'])
    for s in res['cap80']: print('cap80',s['g'],s['sigma'],{k:(round(v['rev'][0],4),round(v['meanU'],2)) for k,v in s['strategies'].items()})
    for s in res['scenarios']:
        t=s['strategies']; print(s['S'],s['g'],s['sigma'],'h=%.2f hg=%.2f'%(s['h'],s['h_g']),{k:(round(v['rev'][0],4),round(v['meanU'],2),round(v['ratio'],2)) for k,v in t.items()},'d',[round(x,4) for x in s['class_minus_headroom']],{k:(round(v['share'],2),round(v['rev'],3)) for k,v in s['by_class'].items()})
