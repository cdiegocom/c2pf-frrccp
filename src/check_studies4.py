# independent recomputation of protocol 7: own Erlang C by recursion, own seed, loops for the class counts
import math,csv,random,numpy as np
mu=10.;t=.5
def F(c,l):
    a=l/mu
    if a>=c:return 0
    B=1.
    for i in range(1,c+1):B=a*B/(i+a*B)
    C=B/(1-(a/c)*(1-B)); x=c-1-a
    g=mu*t if abs(x)<1e-9 else (1-math.exp(-mu*t*x))/x
    return 1-math.exp(-mu*t)*(1+C*g)
def cap(m):
    lo,hi=0,2*m*mu
    for _ in range(60):
        mid=(lo+hi)/2
        if F(2*m,mid)>=.9:lo=mid
        else:hi=mid
    return lo
T=[cap(m) for m in range(1,200)]
print('caps',T[0],T[7],T[15])
g=np.random.default_rng(987);N=400000
e=np.exp(g.uniform(math.log(T[0]),math.log(T[15]),N));s=g.standard_normal(N);need=lambda l:np.searchsorted(T,l)+1
n=need(1.5*e);nt=need(e*1.26*np.exp(.2*s))
for nm,U,z in (('1z',n,1),('2z',2*np.maximum(n,2),2),('3z',-(-3*np.maximum(n,3)//2),3),('3z no reserve',np.maximum(n,3),3)):
    # lose the fullest zone, balanced spread
    left=U-(-(-U//z)); print(nm,U.mean().round(3),(nt>U).mean().round(4),(nt<=left).mean().round(4))
Q=[float(x['request']) for x in csv.DictReader(open('data/objectives_DG.csv')) if x['request']]
def count(k,b,m):
    r=[0]*4
    for q in Q:
        for i,u in enumerate((.01,.001,.0001)):
            A=(1-b*u)*(1-(1-b)*u)
            for _ in range(k-1):A*=1-(1-b)*m*u
            if A*100>=q-1e-9:r[i]+=1;break
        else:r[3]+=1
    return r
import json
R=json.load(open('results/studies4.json'));bad=[x for x in R['availability'] if count(x['k'],x['b'],x['m'])!=[x['small'],x['medium'],x['large'],x['none']]];print('mismatch',len(bad),'of',len(R['availability']))
