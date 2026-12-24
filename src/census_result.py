"""PROTOCOL9.md. Usage: python3 census_result.py [workdir] -> results/census_reading.csv (needs workdir/context.json) and the counts in results/census_result.json."""
import csv,json,os,re,sys
from collections import Counter
H=os.environ.get('C2PF_HOME') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,SRC); from census_reading import read
head=lambda b:' > '.join(re.sub(r'[\{\[\(=\s]*$','',x).strip() for x in b).replace('resource ','r:').replace('variable ','v:').replace('"','')
CUT=re.compile(r'^v:\S*(version|_ver\b|port\b|cidr|timeout|ttl|days|period|account_id|priority|iops|region|cooldown|retention|interval|matcher|protocol(?!\S*cores_num)|image\b)',re.I)
F=H+'/results/census_reading.csv'
if len(sys.argv)>1:
    with open(F,'w',newline='') as f:
        w=csv.writer(f); w.writerow(['stratum','repository','commit','block','attribute','old','new','reading'])
        for c in json.load(open(sys.argv[1]+'/context.json')):
            for a,o,n,b,_ in c['changes']: h=head(b); w.writerow([c['stratum'],c['repository'],c['commit'],h[:140],a,o,n,'no' if CUT.search(h) else read(h,a,o,n)])
K_=list(csv.DictReader(open(H+'/data/census_corrections.csv')))
def fixed(x):   # second reading, PROTOCOL9 amendment 3
    for k in K_:
        if k['block']==x['block'] and k['attribute']==x['attribute'] and k['old'] in('*',x['old']) and k['new'] in('*',x['new']): return k['reading'],k['why']
    return x['reading'],None
S={}
for x in csv.DictReader(open(F)):
    x['reading']=fixed(x)[0]; S.setdefault((x['stratum'],x['repository'],x['commit']),set()).add(x['reading'])
R={s:Counter('size' if 'size' in v else 'unclear' if 'unclear' in v else 'no' for k,v in S.items() if k[0]==s) for s in 'WN'}
T=json.load(open(H+'/results/census.json'))['counts']; tot=T['D']+T['W']+T['N']; add=R['W']['size']+R['N']['size']; un=R['W']['unclear']+R['N']['unclear']
out={'read':len(S),'reading':R,'missed':add,'unclear':un,'commits':tot,'detected':T['D'],'rate':(T['D']+add)/tot,'rate_with_unclear':(T['D']+add+un)/tot,'share_found_by_script':T['D']/(T['D']+add)}
# bootstrap over repositories, as in PROTOCOL2
import numpy as np
n=Counter(); y=Counter(); seen=set()
for x in csv.DictReader(open(H+'/results/iac_commits.csv')):
    if x['commit'] not in seen: seen.add(x['commit']); n[x['repository']]+=1; y[x['repository']]+=bool(x['sizing_change'])
for (s,r,c),v in S.items(): y[r]+='size' in v
K=[k for k in sorted(n) if n[k]>=20]; a=np.array([(n[k],y[k]) for k in K],float); assert len(K)==710 and a[:,0].sum()==tot
w=np.random.default_rng(20261224).multinomial(len(a),[1/len(a)]*len(a),10000); q=(w@a[:,1])/(w@a[:,0]); out['rate_ci']=[float(v) for v in np.quantile(q,[.025,.975])]; out['repos_without']=float((a[:,1]==0).mean())
# the same with only the commits to files that declare a resource with a size
m=Counter(); z=Counter(); seen=set(); miss={(r,c) for (_,r,c),v in S.items() if 'size' in v}
for x in csv.DictReader(open(H+'/results/iac_commits.csv')):
    if x['commit'] in seen: continue
    seen.add(x['commit'])
    if x['sized_file']=='1' and n[x['repository']]>=20: m[x['repository']]+=1; z[x['repository']]+=bool(x['sizing_change']) or (x['repository'],x['commit']) in miss
b=np.array([(m[k],z[k]) for k in sorted(m)],float); w=np.random.default_rng(20261224).multinomial(len(b),[1/len(b)]*len(b),10000); q=(w@b[:,1])/(w@b[:,0])
out['sized']={'commits':int(b[:,0].sum()),'sizing':int(b[:,1].sum()),'rate':float(b[:,1].sum()/b[:,0].sum()),'ci':[float(v) for v in np.quantile(q,[.025,.975])]}
json.dump(out,open(H+'/results/census_result.json','w'),indent=1); print(json.dumps(out))
