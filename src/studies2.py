"""Studies A, C and D of PROTOCOL2.md and the estimates of Study B. Needs gcc, results/iac_commits.csv (mine.py) and results/trace_jobs.csv (trace_extract.sh).
Usage: python3 studies2.py -> results/studies2.json (deterministic)."""
import csv, json, math, os, subprocess, sys, tempfile
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import study as st
H=os.environ.get('C2PF_HOME') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC=os.path.dirname(os.path.abspath(__file__)); N=st.N; T=st.tabs[.1]; G=(1.,1.26,1.41); SG=(.1,.2,.4); UP=np.array([2,8,16]); R={}
need=lambda l,tab:np.searchsorted(tab,l*(1-1e-12))+1
cls=lambda n:UP[np.minimum(np.searchsorted(UP,n),2)]
def u_z(dist):
    r=np.random.default_rng(st.SEED); u=r.uniform(0,1,N); z=r.standard_normal(N)
    return {'uniform':u,'small':1-np.sqrt(1-u),'large':np.sqrt(u)}[dist],z
def headroom(e,tab,target,cap=10**6):
    a,b=0.,50.
    for _ in range(45):
        m=(a+b)/2
        if np.minimum(need(e*(1+m),tab),cap).mean()<target: a=m
        else: b=m
    return b,np.minimum(need(e*(1+b),tab),cap)
lo,hi=math.log(T[0]),math.log(T[15])
# ---- A
u,z=u_z('uniform'); e=np.exp(lo+u*(hi-lo)); ne=need(e,T); R['A']=[]
for rlo,up,zn in (('99%',8,2),('99.9%',16,3)):
    base=need(1.5*e,T); C=np.maximum(cls(ne),up); zc=np.where(C==16,3,2); A=np.maximum(base,zn); S=np.ceil(A*zn/(zn-1)-1e-9).astype(int)
    for g in G:
        for s in SG:
            nt=need(e*g*np.exp(s*z),T); row={'rlo':rlo,'g':g,'sigma':s}
            for k,U,zz in (('load',base,None),('class',C,zc),('anchored',A,zn),('anchored_zone',S,zn)):
                row[k]={'nodes':float(U.mean()),'rev':float((nt>U).mean()),'zone_ok':None if zz is None else float((nt<=np.floor(U*(zz-1)/zz+1e-9)).mean())}
            R['A'].append(row)
# ---- C
J={}
for d,j,h,p in list(csv.reader(open(H+'/results/trace_jobs.csv')))[1:]: J.setdefault(j,{})[int(d)]=(int(h),float(p or 0))
P=np.array([(v[0][1],v[28][1]) for j,v in sorted(J.items()) if len(v)==2 and v[0][0]>=20 and v[28][0]>=20 and v[0][1]>0]); r=P[:,1]/P[:,0]; n=len(r)
R['C']={'jobs':n,'ratio':{'median':float(np.median(r)),'q10':float(np.quantile(r,.1)),'q25':float(np.quantile(r,.25)),'q75':float(np.quantile(r,.75)),'q90':float(np.quantile(r,.9)),'sd_log':float(np.std(np.log(np.maximum(r,1e-9)))),'iqr_sigma':float((np.quantile(np.log(np.maximum(r,1e-9)),.75)-np.quantile(np.log(np.maximum(r,1e-9)),.25))/1.349),'share_up':float((r>1).mean())}}
rg=np.random.default_rng(st.SEED)
def evalC(e,rr,idx,m):
    ne=need(e,T); C=cls(ne); b,h=headroom(e,T,C.mean()); nt=need(e*rr,T); F=np.stack([nt>ne,nt>C,nt>h]).astype(float)
    cnt=np.bincount(idx,minlength=m).astype(float); sm=np.stack([np.bincount(idx,x,minlength=m) for x in F]); q=[]
    for _ in range(2000):
        w=np.bincount(rg.integers(0,m,m),minlength=m); q.append((sm@w)/(cnt@w))
    q=np.array(q); v=F.mean(1); ci=lambda a:[float(x) for x in np.quantile(a,[.025,.975])]
    return {'n':len(e),'units':int((cnt>0).sum()),'nodes':float(C.mean()),'h':float(b),**{k:[float(v[i]),*ci(q[:,i])] for i,k in enumerate(('direct','class','headroom'))},'gap':[float(v[1]-v[2]),*ci(q[:,1]-q[:,2])]}
idx=rg.integers(0,n,N); R['C']['C1']=evalC(e,r[idx],idx,n)
sc=math.exp((lo+hi)/2)/np.median(P[:,0]); e2=P[:,0]*sc; k=(e2>=T[0])&(e2<=T[15]); R['C']['C2']=evalC(e2[k],r[k],np.arange(k.sum()),int(k.sum()))
# ---- D
exe=os.path.join(tempfile.mkdtemp(),'mgc'); subprocess.check_call(['gcc','-O3','-o',exe,SRC+'/mgc.c','-lm']); R['D']=[]
for qa in (1,4):
    for qs in (.25,1,4):
        tab=T if (qa,qs)==(1,1) else np.maximum.accumulate([float(l.split()[1]) for l in subprocess.check_output([exe,'0.1',str(-1 if qs==1 else qs),'60','1000000']+(['4'] if qa==4 else []),text=True).splitlines()])
        for dist in ('small','uniform','large'):
            u,z=u_z(dist); a,b=math.log(tab[0]),math.log(tab[15]); ee=np.exp(a+u*(b-a)); ne=need(ee,tab); C=cls(ne)
            for cap in (10**6,16):
                _,h=headroom(ee,tab,C.mean(),cap); assert h.max()<=len(tab)
                for g in G:
                    for s in SG:
                        nt=need(ee*g*np.exp(s*z),tab); R['D'].append({'ca2':qa,'cs2':qs,'loads':dist,'cap':cap if cap==16 else None,'g':g,'sigma':s,'class':float((nt>C).mean()),'headroom':float((nt>h).mean()),'gap':st.ci((nt>C).astype(float)-(nt>h).astype(float))})
# ---- B
X=list(csv.DictReader(open(H+'/results/iac_commits.csv'))); raw={}; repo={}; seen=set()
for x in X:
    v=(int(x['sized_file']),int(bool(x['sizing_change']))); raw.setdefault(x['repository'],[]).append(v)
    if x['commit'] not in seen: seen.add(x['commit']); repo.setdefault(x['repository'],[]).append(v)   # copies of a repository repeat its commits
repo={k:v for k,v in repo.items() if len(v)>=20}
def pooled(rows):
    a=np.array(rows,float); w=np.random.default_rng(st.SEED).multinomial(len(a),[1/len(a)]*len(a),10000); q=(w@a[:,1])/(w@a[:,0]); s=a[:,1]/a[:,0]
    return {'repos':len(a),'commits':int(a[:,0].sum()),'sizing':int(a[:,1].sum()),'share':[float(a[:,1].sum()/a[:,0].sum()),*[float(v) for v in np.quantile(q,[.025,.975])]],'repo_median':float(np.median(s)),'repo_q25':float(np.quantile(s,.25)),'repo_q75':float(np.quantile(s,.75)),'repo_zero':float((s==0).mean())}
tot=lambda D:pooled([(len(v),sum(c for _,c in v)) for v in D.values()])
R['B']={'all_with_copies':tot(raw),'all':pooled([(len(v),sum(c for _,c in v)) for v in repo.values()]),'sized':pooled([(sum(f for f,_ in v),sum(c for f,c in v if f)) for v in repo.values() if sum(f for f,_ in v)])}
json.dump(R,open(H+'/results/studies2.json','w'),indent=1)
if __name__=='__main__':
    for x in R['A']: print(x['rlo'],x['g'],x['sigma'],{k:[None if v is None else round(v,3) for v in x[k].values()] for k in ('load','class','anchored','anchored_zone')})
    print(json.dumps(R['C'])); print(json.dumps(R['B']))
    d=[x['gap'] for x in R['D']]; print('D',len(d),'headroom better',sum(x[1]>0 for x in d),'class better',sum(x[2]<0 for x in d),'unclear',sum(x[1]<=0<=x[2] for x in d),min(x[0] for x in d),max(x[0] for x in d))
    for x in R['D']:
        if x['gap'][1]<=0: print({k:v for k,v in x.items()})
