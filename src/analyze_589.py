"""PROTOCOL12.md. Usage: python3 analyze_589.py [answers_dir] -> results/models_589.json, results/models_589_answers.csv. answers_dir has <model>/parte-1.txt to parte-6.txt with the answers as received."""
import csv,glob,json,os,re,sys
from collections import Counter,OrderedDict
import numpy as np
H=os.environ.get('C2PF_HOME') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC=os.path.dirname(os.path.abspath(__file__)); C=OrderedDict(); V=('positive','negative','unclear')
for x in csv.DictReader(open(H+'/results/audit_589_changes.csv')): C.setdefault(x['id'],[]).append(x)
base={x['id']:{'size':'positive','no':'negative','unclear':'unclear'}[x['decision']] for x in csv.DictReader(open(H+'/results/audit_589.csv'))}; D,T=821,40965
sq=lambda s:re.sub(r'[\s"\'`]','',s).lower()
def load(d):
    A={}
    for f in sorted(glob.glob(d+'/*.txt')):
        for l in open(f,encoding='utf-8-sig'):
            p=[t.strip().strip('*`') for t in l.strip().strip('|').split('|')]
            if len(p)>=2 and re.fullmatch(r'Q\d{3}',p[0]) and p[1].lower() in V and p[0] in C and p[0] not in A: A[p[0]]=(p[1].lower(),(p+['',''])[2],(p+['',''])[3])
    return A
def fleiss(M):
    n=M.sum(1)[0]; p=M.sum(0)/M.sum(); P=((M**2).sum(1)-n)/(n*(n-1)); e=(p**2).sum(); return float('nan') if e==1 else float((P.mean()-e)/(1-e))
def cohen(a,b): po=np.mean([x==y for x,y in zip(a,b)]); pe=sum(np.mean([x==k for x in a])*np.mean([y==k for y in b]) for k in V); return float((po-pe)/(1-pe))
def analyze(root):
    A={os.path.basename(d.rstrip('/')):load(d) for d in sorted(glob.glob(root+'/*/'))}; R={'models':{}}
    for m,a in A.items():
        pos=[i for i,v in a.items() if v[0]=='positive']; bad=sum(sq(a[i][1]) not in {sq(x['new']) for x in C[i]} for i in pos); miss=len(C)-len(a)
        R['models'][m]={'answers':len(a),'missing':miss,**{k:sum(v[0]==k for v in a.values()) for k in V},'failed_quotes':bad,'excluded':miss>.05*len(C) or bad>.1*max(1,len(pos)),'agree_with_reading':sum(a[i][0]==base[i] for i in a)}
    U=[m for m in A if not R['models'][m]['excluded']]; R['used']=U
    if len(U)==3:
        I=[i for i in C if all(i in A[m] for m in U)]; M=np.array([[sum(A[m][i][0]==k for m in U) for k in V] for i in I]); g=np.random.default_rng(20261229); q=[fleiss(M[g.integers(0,len(M),len(M))]) for _ in range(10000)]; pos=M[:,0]
        maj=[V[int(r.argmax())] if r.max()>=2 else 'unclear' for r in M]; R.update(common=len(I),raw_agreement=float((M.max(1)==3).mean()),fleiss=[fleiss(M),*map(float,np.nanquantile(q,[.025,.975]))],positives={n:{'changes':int((pos>=k).sum()),'share':float((D+(pos>=k).sum())/T)} for n,k in (('all three',3),('at least two',2),('at least one',1))},majority_against_reading=cohen(maj,[base[i] for i in I]))
    return R,A
if __name__=='__main__':
    R,A=analyze(sys.argv[1] if len(sys.argv)>1 else H+'/data/answers-589'); json.dump(R,open(H+'/results/models_589.json','w'),indent=1); print(json.dumps(R,indent=1))
    with open(H+'/results/models_589_answers.csv','w',newline='') as f:
        w=csv.writer(f); w.writerow('model id answer value reason'.split()); w.writerows([m,i,*v] for m,a in A.items() for i,v in a.items())
