"""Post-hoc robustness checks, added on 2026-12-24 after the protocol results were known (see PROTOCOL.md, unchanged).
Needs gcc. Usage: python3 robustness.py -> results/robustness.json (deterministic)."""
import itertools, json, math, os, subprocess, sys, tempfile
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import study as st            # re-runs the protocol study, same seed
H=os.environ.get('C2PF_HOME') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC=os.path.dirname(os.path.abspath(__file__)); N=st.N
exe=os.path.join(tempfile.mkdtemp(),'mgc'); subprocess.check_call(['gcc','-O3','-o',exe,SRC+'/mgc.c','-lm'])
def need(l,tab): return np.searchsorted(tab,l*(1-1e-12))+1      # len(tab)+1 means "more than the table"
def cls(n,up): up=np.array(up); return up[np.minimum(np.searchsorted(up,n),len(up)-1)]
def draws(dist):
    r=np.random.default_rng(st.SEED); u=r.uniform(0,1,N); z=r.standard_normal(N)
    if dist=='small': u=1-np.sqrt(1-u)      # log-density falling linearly: small services dominate
    if dist=='large': u=np.sqrt(u)          # log-density rising linearly
    return u,z
def run(g,s,tab,up=(2,8,16),dist='uniform',base=None,cap=10**6):   # cap: most nodes the headroom plan may use
    u,z=base or draws(dist); lo,hi=math.log(tab[0]),math.log(tab[15]); e=np.exp(lo+u*(hi-lo))
    ne=need(e,tab); nt=need(e*g*np.exp(s*z),tab); C=cls(ne,up); t=C.mean(); a,b=0.,20.
    for _ in range(40):
        m=(a+b)/2
        if np.minimum(need(e*(1+m),tab),cap).mean()<t: a=m
        else: b=m
    h=np.minimum(need(e*(1+b),tab),cap); assert h.max()<=len(tab)
    d=(nt>C).astype(float)-(nt>h).astype(float)
    return {'g':g,'sigma':s,'direct':float((nt>ne).mean()),'class':float((nt>C).mean()),'headroom':float((nt>h).mean()),'nodes':float(t),'h':b,'gap':st.ci(d)}
G=(1.,1.26,1.41); SG=(.1,.2,.4); T=st.tabs[.1]; R={}
R['g132']=[run(442/336,s,T) for s in SG]
R['scv']={}; R['scv_env']={}
for q in (.25,4.):
    tab=np.array([float(l.split()[1]) for l in subprocess.check_output([exe,'0.1',str(q),'60','1000000'],text=True).splitlines()])
    tab=np.maximum.accumulate(tab); R['scv'][str(q)]=[run(g,s,tab) for g in G for s in SG]; R['scv_env'][str(q)]=[tab[n-1] for n in (1,2,8,16)]
R['dist']={d:[run(g,s,T,dist=d) for g in G for s in SG] for d in ('small','large')}
b=draws('uniform'); R['taxonomies']={}
for k in (2,3,4): R['taxonomies'][k]=[{'up':c+(16,),**run(1.26,.2,T,c+(16,),base=b)} for c in itertools.combinations(range(1,16),k-1)]
R['doubling']=[run(g,s,T,(1,2,4,8,16),base=b) for g in G for s in SG]
R['headcap']=[run(g,s,T,base=b,cap=16) for g in G for s in SG]
# RQ4: share of the log load range in which reliability selects the class, by service demand and utilisation cap
sh=lambda t,i: math.log(t[(2,8)[i]-1]/t[0])/math.log(t[15]/t[0])
R['share']={'S50':[sh(st.tabs[.05],i) for i in (0,1)],'S100':[sh(T,i) for i in (0,1)],'S200':[sh(st.tabs[.2],i) for i in (0,1)],'cap80':[sh(st.tc,i) for i in (0,1)]}
json.dump(R,open(H+'/results/robustness.json','w'),indent=1)
if __name__=='__main__':
    f=lambda x:(round(x['g'],2),x['sigma'],*(round(100*x[k],1) for k in ('direct','class','headroom')),round(x['nodes'],1),[round(100*y,1) for y in x['gap']])
    for k in ('g132','doubling','headcap'): print(k,*map(f,R[k]),sep='\n ')
    for a in ('scv','dist'):
        for k,v in R[a].items(): print(a,k,*map(f,v),sep='\n ')
    print(R['scv_env'],R['share'])
    for k,v in R['taxonomies'].items():
        w=[x['gap'][0] for x in v]; lo=min(v,key=lambda x:x['gap'][0]); print(k,len(v),'gap min/max',100*min(w),100*max(w),'lowest',lo['up'],[100*y for y in lo['gap']],'n lower CI<=0',sum(x['gap'][1]<=0 for x in v))
