"""PROTOCOL11.md, parts A and C. Usage: python3 studies7.py -> results/studies7.json (deterministic)."""
import csv,json,math,os
from collections import Counter
from scipy.stats import beta
H=os.environ.get('C2PF_HOME') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC=os.path.dirname(os.path.abspath(__file__)); J=lambda f:json.load(open(f'{H}/results/{f}.json'))
c=J('census_result'); T,D,A,U,L=c['commits'],c['detected'],c['missed'],c['unclear'],c['read']; lo,hi=beta.ppf(.025,2,81),beta.ppf(.975,3,80)
S=[('first detector alone',D),('and 50% of the additional ones',D+.5*A),('and 75% of the additional ones',D+.75*A),('both detectors',D+A),('and the unclear ones',D+A+U),('all candidates as sizing changes',D+L),('both detectors and 500 missed by both',D+A+500),('both detectors and 1,000 missed by both',D+A+1000)]
S+=[(f'{p}% false positives in the first detector, alone',D*(1-p/100)) for p in (5,10,20)]+[(f'{p}% false positives in both detectors',(D+A)*(1-p/100)) for p in (5,10,20)]
R={'case_c':[2/82,lo,hi],'scenarios':[{'name':n,'changes':x,'share':x/T,'inside':bool(lo<=x/T<=hi)} for n,x in S],'missed_to_leave':math.floor(hi*T)-(D+A)+1,'false_share_to_leave':1-lo*T/(D+A)}
u=(.01,.001,.0001); CL=('small','medium','large'); Q=[float(x['request']) for x in csv.DictReader(open(H+'/data/objectives_DG.csv')) if x['request']]
eff=lambda i,q:u[i] if i==0 else q*u[i]+(1-q)*u[0]
old=lambda x,k,b,m:(1-b*x)*(1-(1-b)*x)*(1-(1-b)*m*x)**(k-1)
new=lambda x,k,b,m:(1-x)*((1-m*x)/(1-b*x))**(k-1)
def count(f,k,b,m,q): return dict(Counter(next((CL[i] for i in range(3) if f(eff(i,q),k,b,m)>=t/100-1e-12),'none') for t in Q))
rows={'one':(1,0,1,1),'five':(5,0,1,1),'half':(5,.5,1,1),'all':(5,1,1,1),'twice':(5,0,2,1),'fivetimes':(5,0,5,1),'fo99':(5,0,1,.99),'fo95':(5,0,1,.95)}
R['table5']={n:{'new':count(new,*a),'old':count(old,*a)} for n,a in rows.items()}
grid=[{'k':k,'b':b,'m':m,'q':q,'new':count(new,k,b,m,q),'old':count(old,k,b,m,q)} for m in (1,2,5,10) for b in (0,.25,.5,.75,1) for k in range(1,6) for q in (1,.99,.95)]
R['grid']=grid; R['grid_cells']=len(grid); R['grid_changed']=sum(x['new']!=x['old'] for x in grid); R['two_to_five_equal']=len({json.dumps(count(new,k,0,1,1),sort_keys=True) for k in (2,3,4,5)})==1
R['availability']={n:[new(eff(i,a[3]),*a[:3]) for i in range(3)] for n,a in rows.items()}
json.dump(R,open(H+'/results/studies7.json','w'),indent=1)
if __name__=='__main__':
    for x in R['scenarios']: print(x)
    print(R['case_c'],R['missed_to_leave'],R['false_share_to_leave']); [print(k,v) for k,v in R['table5'].items()]; print(R['grid_cells'],R['grid_changed'],R['two_to_five_equal'],[(x['k'],x['b'],x['m'],x['q'],x['old'],x['new']) for x in grid if x['new']!=x['old']][:12])
