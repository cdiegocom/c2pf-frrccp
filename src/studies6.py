"""PROTOCOL10.md. Usage: python3 studies6.py -> results/studies6.json (deterministic)."""
import csv,json,math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
H=os.environ.get('C2PF_HOME') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC=os.path.dirname(os.path.abspath(__file__)); CL=('small','medium','large'); Z=(1,2,3); U=(.01,.001,.0001); BOUND=(2,8,16)
admissible=lambda rlo,k=5:[i for i in range(3) if (1-U[i])**k>=rlo/100-1e-12]
def nodes(n,i):
    n=np.asarray(n); z=Z[i]; return n.astype(int) if z==1 else -(-np.maximum(n,z)*z//(z-1))
def fewest(n,i):                                            # smallest plan with a node per zone that keeps n when one zone is lost
    n=np.asarray(n); z=Z[i]; return n.astype(int) if z==1 else np.maximum(z,-(-n*z//(z-1)))
def min_class(n,rlo,k=5):
    A=admissible(rlo,k)
    return (np.full(np.shape(n),A[0]),nodes(n,A[0])) if A else None
def min_nodes(n,rlo,k=5,nodes=nodes):
    A=admissible(rlo,k)
    if not A: return None
    P=np.stack([nodes(n,i) for i in A]); j=P.argmin(0)      # argmin keeps the first of a tie
    return np.array(A)[j],np.take_along_axis(P,j[None],0)[0]
if __name__=='__main__':
    import study as st
    N=st.N; T=st.tabs[.1]; need=lambda l:np.searchsorted(T,l*(1-1e-12))+1
    r=np.random.default_rng(st.SEED); e=np.exp(r.uniform(math.log(T[0]),math.log(T[15]),N)); s_=r.standard_normal(N); n=need(1.5*e); R={'plans':[],'portfolio':{}}
    for rlo in (95.,99.,99.5,99.9,99.95):
        for name,f in (('MinClass',min_class),('MinNodes',min_nodes)):
            c,P=f(n,rlo); z=np.array(Z)[c]; left=np.where(z==1,0,P-(-(-P//z))); m=[]
            for g in (1.,1.26,1.41):
                for s in (.1,.2,.4): nt=need(e*g*np.exp(s*s_)); m.append((float((nt>P).mean()),float((nt<=left).mean())))
            q=lambda j:[m[4][j],min(x[j] for x in m),max(x[j] for x in m)]
            R['plans'].append({'rlo':rlo,'variant':name,'nodes':float(P.mean()),'rev':q(0),'zone_ok':q(1),'by_class':{CL[i]:float((c==i).mean()) for i in range(3)},'above_bound':float((P>np.array(BOUND)[c]).mean()),'max':int(P.max())})
    Q=[float(x['request']) for x in csv.DictReader(open(H+'/data/objectives_DG.csv')) if x['request']]; mean={(x['rlo'],x['variant']):x['nodes'] for x in R['plans']}
    for v in ('MinClass','MinNodes'): R['portfolio'][v]=float(np.mean([mean[(q,v)] for q in Q]))
    R['minimal']={}                                          # amendment 1 of PROTOCOL10.md
    for rlo in (99.,99.9):
        c,P=min_nodes(n,rlo,nodes=fewest); z=np.array(Z)[c]; nt=need(e*1.26*np.exp(.2*s_)); R['minimal'][str(rlo)]={'nodes':float(P.mean()),'zone_ok':float((nt<=P-(-(-P//z))).mean()),'three_zones':float((z==3).mean())}
    R['test_n8']={'MinClass':[CL[int(min_class(np.array([8]),99)[0][0])],int(min_class(np.array([8]),99)[1][0])],'MinNodes':[CL[int(min_nodes(np.array([8]),99)[0][0])],int(min_nodes(np.array([8]),99)[1][0])]}
    json.dump(R,open(H+'/results/studies6.json','w'),indent=1)
    for x in R['plans']: print(x)
    print(R['portfolio'],R['test_n8'],R['minimal'])
