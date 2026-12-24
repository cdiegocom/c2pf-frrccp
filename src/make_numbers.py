"""data/thesis.json + results/*.json -> ../tex/numbers.tex and tables. Every number of the paper comes from here."""
import json,os
H=os.environ.get('C2PF_HOME') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC=os.path.dirname(os.path.abspath(__file__)); T=os.path.join(H,'tex')
d=json.load(open(H+'/data/thesis.json')); r=json.load(open(H+'/results/results.json')); k=json.load(open(H+'/results/check_model.json')); rb=json.load(open(H+'/results/robustness.json'))
M={}
def m(n,v): assert n not in M,n; M[n]=str(v)
sg=lambda x:('+' if x>=0 else '-')+f'{abs(x):.0f}'
var=lambda p:100*(p[1]/p[0]-1)
for c in 'AB':
    for q in ('cpu','ram','sto','comp'): m(c.lower()*1+'Var'+q.capitalize(),'$'+sg(var(d[c][q]))+'\\%$')
    tot=[d[c]['comp'][i]+d[c]['db'][i] for i in (0,1)]
    m(c.lower()+'VarTotal','$'+f'{var(tot):+.1f}'+'\\%$'); m(c.lower()+'Priced',d[c]['vm']*d[c]['priced_vcpu'])
m('cpuLo',f"{var(d['B']['cpu']):.0f}");m('cpuHi',f"{var(d['A']['cpu']):.0f}")
m('ramLo',f"{var(d['A']['ram']):.0f}");m('ramHi',f"{var(d['B']['ram']):.0f}")
m('costLo',f"{var(d['A']['comp']):.0f}");m('costHi',f"{var(d['B']['comp']):.0f}")
C=d['C']; prov=sum(x[1] for x in C); com=sum(x[2] for x in C); siz=sum(x[3] for x in C)
cc=sum(x[2] for x in C if x[6]); 
m('provs',prov);m('commits',com);m('sizings',siz);assert all(x[4]==x[5] for x in C);m('arch',sum(x[4] for x in C));m('classProvs',sum(x[1] for x in C if x[6]));m('classCommits',cc)
m('classCommitsS',cc+C[3][2])
p1=lambda x:f'{100*x:.1f}'
for a,b in (('cpAll','2_82'),('cpClass','2_44'),('cpClassS','2_63')):
    v=r['cp'][b]; m(a,p1(v[0])+'\\%'); m(a+'CI',f'{p1(v[1])}--{p1(v[2])}\\%')
assert (siz,com,cc,cc+19)==(2,82,44,63)
S=r['scenarios']; f=lambda S_,g,s:next(x for x in S if (x['S'],x['g'],x['sigma'])==(S_,g,s))
b=f(.1,1.26,.2); st=b['strategies']
for n,kk in (('Direct','direct'),('Class','class'),('Head','headroom'),('Guard','guarded'),('HeadG','headroom_g')):
    m('rev'+n,p1(st[kk]['rev'][0])+'\\%'); m('mean'+n,f"{st[kk]['meanU']:.1f}")
m('hBase',f"{100*b['h']:.0f}\\%"); m('hGuard',f"{100*b['h_g']:.0f}\\%")
m('extraCap',f"{100*(st['class']['meanU']/st['direct']['meanU']-1):.0f}\\%"); m('extraCapG',f"{100*(st['guarded']['meanU']/st['class']['meanU']-1):.0f}\\%")
x=b['class_minus_headroom']; m('diffBase',p1(x[0])); m('diffBaseCI',f'{p1(x[1])}--{p1(x[2])}')
allS=S+r['cap80']
D=[x['class_minus_headroom'] for x in S]; assert all(z[1]>0 for z in D); assert all(x['class_minus_headroom'][1]>0 for x in r['cap80'])
assert all(x['class_minus_direct'][2]<0 for x in allS); G=[x['guarded_minus_headroom_g'] for x in allS]; assert all(z[1]>0 for z in G)
m('nScen',len(S)); m('nCap',len(r['cap80'])); m('diffMin',p1(min(z[0] for z in D))); m('diffMax',p1(max(z[0] for z in D)))
CL=[x['strategies']['class']['rev'][0] for x in S]; m('classRevMin',p1(min(CL))+'\\%'); m('classRevMax',p1(max(CL))+'\\%')
n=f(.1,1.,.1); m('quietClass',p1(n['strategies']['class']['rev'][0])+'\\%'); m('quietDirect',p1(n['strategies']['direct']['rev'][0])+'\\%')
c80=next(x for x in r['cap80'] if (x['g'],x['sigma'])==(1.26,.2))['strategies']
for a,q in (('Direct','direct'),('Class','class'),('Head','headroom')): m('cap'+a,p1(c80[q]['rev'][0])+'\\%')
for q in ('small','medium','large'):
    Q=q.capitalize(); m('byRev'+Q,p1(b['by_class'][q]['rev'])+'\\%'); m('env'+Q,f"{r['envelope']['0.1'][q]:.0f}"); m('avail'+Q,f"{100*r['avail5'][q]:.2f}\\%"); m('util'+Q,f"{100*r['util'][q]:.0f}\\%"); m('chk'+Q,f"{k[q]['mean']:.3f}")
mp={x['rlo']:x for x in r['map']}
assert mp[.99]['share_rlo_decides']==mp[.995]['share_rlo_decides'] and mp[.999]['share_rlo_decides']==mp[.9995]['share_rlo_decides'] and mp[.9999]['by_rlo'] is None
assert set(mp[.9995]['by_depth'])=={'large'} and mp[.999]['by_depth']==['medium']+['large']*4
m('shareMed',f"{100*mp[.99]['share_rlo_decides']:.0f}\\%"); m('shareLarge',f"{100*mp[.999]['share_rlo_decides']:.0f}\\%")
m('exLoad',f"{r['example']['load']:.0f}"); m('exNodes',r['example']['need']); m('draws',f"{r['N']:,}"); m('seed',r['seed'])
for w in r['example']['rows']: m('score'+w['class'].capitalize(),f"{w['score']:.2f}")
# post-hoc robustness checks
m('cpuAlt',f"{100*(d['B']['cpu_alt']/d['B']['cpu'][0]-1):.0f}"); m('cpuAltG',f"{d['B']['cpu_alt']/d['B']['cpu'][0]:.2f}"); m('cpuAltAbs',d['B']['cpu_alt'])
sets=[('Growth of 1.32 (Case B with 442 vCPUs)',rb['g132']),('Utilization capped at 80\\%',r['cap80']),('Service time less variable ($C^2=0.25$)',rb['scv']['0.25']),('Service time more variable ($C^2=4$)',rb['scv']['4.0']),('Small services more frequent',rb['dist']['small']),('Large services more frequent',rb['dist']['large']),('Headroom limited to 16 nodes',rb['headcap'])]
gp=lambda x: x['gap'] if 'gap' in x else x['class_minus_headroom']
sg1=lambda v: f"${'-' if v<0 else ''}{abs(100*v):.1f}$"
allR=[gp(x) for _,v in sets for x in v]; rev=[(n,x) for n,v in sets for x in v if gp(x)[0]<=0]
assert len(rev)==1 and rev[0][0].startswith('Large') and (rev[0][1]['g'],rev[0][1]['sigma'])==(1.41,.4); assert all(z[1]>0 or z[0]<0 for z in allR)
m('robN',len(allR)); m('robRev',len(rev)); m('robRevGap',f"{abs(100*gp(rev[0][1])[0]):.1f}")
t=''.join(f"{n} & {len(v)} & {sg1(min(gp(x)[0] for x in v))} & {sg1(max(gp(x)[0] for x in v))} & {sum(gp(x)[0]>0 for x in v)} \\\\\n" for n,v in [('Protocol',S)]+sets)
tx=[x for v in rb['taxonomies'].values() for x in v]; assert all(x['gap'][1]>0 for x in tx)
m('taxN',len(tx)); m('taxMin',p1(min(x['gap'][0] for x in tx))); m('taxMax',p1(max(x['gap'][0] for x in tx)))
t3=rb['taxonomies']['3']; b3=min(t3,key=lambda x:x['gap'][0]); assert b3['up']==[4,9,16]; m('taxThreeGap',p1(b3['gap'][0]))
sh=[v for v in rb['share'].values()]; assert abs(rb['share']['S100'][1]-mp[.999]['share_rlo_decides'])<.002
m('shLargeLo',f"{100*min(x[1] for x in sh):.0f}");m('shLargeHi',f"{100*max(x[1] for x in sh):.0f}\\%");m('shMedLo',f"{100*min(x[0] for x in sh):.0f}");m('shMedHi',f"{100*max(x[0] for x in sh):.0f}\\%")
# second protocol
s2=json.load(open(H+'/results/studies2.json')); fl=json.load(open(H+'/results/iac_flow.json')); pc=lambda x:f"{100*x:.1f}\\%"; c_=lambda v:f"{v:,}"; ci2=lambda v:f"{100*v[1]:.1f}--{100*v[2]:.1f}\\%"
B_=s2['B']; m('pubFrame',c_(fl['frame'])); m('pubCloned',c_(fl['cloned'])); m('pubAvail',c_(fl['cloned']-fl['not available'])); m('pubIncl',fl['included']); m('pubRepos',B_['all']['repos']); m('pubCommits',c_(B_['all']['commits'])); m('pubSizing',B_['all']['sizing']); m('pubShare',pc(B_['all']['share'][0])); m('pubCI',ci2(B_['all']['share'])); m('pubSized',pc(B_['sized']['share'][0])); m('pubSizedCI',ci2(B_['sized']['share'])); m('pubZero',f"{100*B_['all']['repo_zero']:.0f}\\%"); m('pubRaw',pc(B_['all_with_copies']['share'][0]))
assert B_['all']['share'][1]>r['cp']['2_82'][1] and B_['all']['share'][2]<r['cp']['2_82'][2] and B_['sized']['share'][1]>r['cp']['2_44'][1] and B_['sized']['share'][2]<r['cp']['2_44'][2]
C_=s2['C']; m('trJobs',c_(C_['jobs'])); m('trMed',f"{C_['ratio']['median']:.2f}"); m('trQlo',f"{C_['ratio']['q10']:.2f}"); m('trQhi',f"{C_['ratio']['q90']:.2f}")
for a in ('direct','class','headroom'): m('tr'+a.capitalize(),pc(C_['C1'][a][0]))
m('trGap',p1(C_['C1']['gap'][0])); m('trGapCI',f"{100*C_['C1']['gap'][1]:.1f}--{100*C_['C1']['gap'][2]:.1f}"); m('trGapTwo',p1(C_['C2']['gap'][0])); m('trGapTwoCI',f"{100*C_['C2']['gap'][1]:.1f}--{100*C_['C2']['gap'][2]:.1f}"); m('trNTwo',C_['C2']['n'])
D_=s2['D']; hw=[x for x in D_ if x['gap'][1]>0]; cw=[x for x in D_ if x['gap'][2]<0]; un=[x for x in D_ if x['gap'][1]<=0<=x['gap'][2]]
assert len(hw)+len(cw)+len(un)==len(D_); assert all(x['loads']=='large' and x['g']==1.41 and x['sigma']==.4 and x['cap'] is None for x in cw+un)
m('facN',len(D_)); m('facHead',len(hw)); m('facClass',len(cw)); m('facUn',len(un)); m('facClassMax',p1(-min(x['gap'][0] for x in cw)))
assert all(x['guarded_minus_headroom_g'][1]>0 for x in S)
s3=json.load(open(H+'/results/studies3.json')); E_=s3['equal']; t=''; base=lambda x:(x['g'],x['sigma'])==(1.26,.2)
for rl,q in (('99%','Lo'),('99.9%','Hi')):
    al=[x for x in E_ if x['rlo']==rl]; b_=next(x for x in al if base(x))
    for kk,n in (('class','Class'),('head_class','Headroom, as many nodes as Class'),('anchored','Anchored, MinClass'),('head_anchored','Headroom, as many nodes as MinClass')):
        w=b_[kk]; rg_=lambda f:f"{100*min(x[kk][f] for x in al):.0f}--{100*max(x[kk][f] for x in al):.0f}"
        t+=(rl.replace('%','\\%') if kk=='class' else '')+f" & {n} & {w['nodes']:.1f} & {100*w['rev']:.1f} & {rg_('rev')} & {100*w['zone_ok']:.1f} & {rg_('zone_ok')} \\\\\n"
    if rl=='99%':
        s6=json.load(open(H+'/results/studies6.json')); p6={(x['rlo'],x['variant']):x for x in s6['plans']}; w6=p6[(99.,'MinNodes')]; r6=lambda v:f"{100*v[1]:.0f}--{100*v[2]:.0f}"
        assert abs(p6[(99.,'MinClass')]['nodes']-b_['anchored']['nodes'])<1e-9
        t+=f" & Anchored, MinNodes & {w6['nodes']:.1f} & {100*w6['rev'][0]:.1f} & {r6(w6['rev'])} & {100*w6['zone_ok'][0]:.1f} & {r6(w6['zone_ok'])} \\\\\n"+'\\midrule\n'
    for kk,a in (('class','Cls'),('head_class','HCls'),('anchored','Anc'),('head_anchored','HAnc')): m('hold'+a+q,f"{100*b_[kk]['zone_ok']:.0f}\\%"); m('nodes'+a+q,f"{b_[kk]['nodes']:.1f}")
    m('ancVsCls'+q,f"{abs(100*(b_['anchored']['nodes']/b_['class']['nodes']-1)):.0f}\\%"); m('ancGap'+q,p1(b_['anchored_minus_head'][0]))
assert all(x['anchored_minus_head'][1]>0 for x in E_); m('ancN',len(E_)); m('ancGapMin',p1(min(x['anchored_minus_head'][0] for x in E_))); m('ancGapMax',p1(max(x['anchored_minus_head'][0] for x in E_)))
assert all(x['head_class']['zone_ok']>x['class']['zone_ok'] for x in E_ if x['rlo']=='99.9%') and all(x['head_class']['zone_ok']<x['class']['zone_ok'] for x in E_ if x['rlo']=='99%')
mu=[abs(x['head_multiple']['zone_ok']-x['anchored']['zone_ok']) for x in E_]; m('multMax',p1(max(mu)))
z_=next(x for x in s3['zones'] if base(x)); assert all(x['1']==0 for x in s3['zones']); m('zoneTwo',f"{100*z_['2']:.0f}\\%"); m('zoneThree',f"{100*z_['3']:.0f}\\%"); assert all(x['3']>x['2'] for x in s3['zones'])
mg=[x['zone_ok'] for x in s3['margin'] if x['rlo']=='99.9%' and base(x)]; m('mgLo',f"{100*mg[0]:.0f}\\%"); m('mgHi',f"{100*mg[2]:.1f}\\%")
assert abs(s3['public']['min50'][2]-.0178)<.001; m('pubFifty',pc(s3['public']['min50'][2]))
# seventh and eighth protocols
s4=json.load(open(H+'/results/studies4.json')); s5=json.load(open(H+'/results/studies5.json')); c3=s4['policies']['conv3']; pf=s4['portfolio']; rl4={(x['k'],x['rlo']):x for x in s4['rlo']}
w3=next(x for x in E_ if x['rlo']=='99.9%' and base(x))['anchored']; assert abs(w3['nodes']-c3['nodes'])<1e-9 and abs(w3['zone_ok']-c3['zone_ok'][0])<1e-9 and all(rl4[(5,a)]['nodes_first']==c3['nodes'] for a in (99.9,99.95))
rg4=lambda v:f"{100*v[1]:.0f}--{100*v[2]:.0f}"
t+='\\midrule\n'+f"None & Conventional, three zones & {c3['nodes']:.1f} & {100*c3['rev'][0]:.1f} & {rg4(c3['rev'])} & {100*c3['zone_ok'][0]:.1f} & {rg4(c3['zone_ok'])} \\\\\n"
c0=s4['policies']['conv3_no_reserve']; m('bareNodes',f"{c0['nodes']:.1f}"); m('bareHold',f"{100*c0['zone_ok'][0]:.0f}\\%")
m('portFirst',f"{s6['portfolio']['MinClass']:.1f}"); m('portFew',f"{s6['portfolio']['MinNodes']:.1f}"); assert abs(s6['portfolio']['MinClass']-pf['5']['first']['nodes'])<1e-9 and s6['test_n8']=={'MinClass':['medium',16],'MinNodes':['large',12]}; assert all(p6[(a,'MinNodes')]['nodes']==p6[(a,'MinClass')]['nodes'] for a in (99.9,99.95)); m('minNodes',f"{w6['nodes']:.1f}"); m('minNodesThree',f"{100*w6['by_class']['large']:.0f}\\%"); assert s6['minimal']['99.0']['three_zones']==1 and s6['minimal']['99.0']['nodes']==s6['minimal']['99.9']['nodes']; m('fewNodes',f"{s6['minimal']['99.0']['nodes']:.1f}"); m('aboveBound',f"{100*p6[(99.9,'MinClass')]['above_bound']:.0f}\\%")
m('largeSpare',f"{((1-.0001)**5-.9995)*365.25*86400:.0f}")
AV={(x['k'],x['b'],x['m']):x for x in s4['availability']}; FO={(x['k'],x['q']):x for x in s5['classes']}; row=lambda x:' & '.join(str(x[c]) for c in ('small','medium','large','none'))
assert len({row(AV[(k,0,1)]) for k in (2,3,4,5)})==1 and row(FO[(5,1)])==row(AV[(5,0,1)])
s7=json.load(open(H+'/results/studies7.json')); t5=s7['table5']; z5=lambda d:' & '.join(str(d.get(c,0)) for c in ('small','medium','large','none')); assert s7['two_to_five_equal'] and all(v['new']==v['old'] for v in t5.values())
assert z5(t5['five']['new'])==row(AV[(5,0,1)]) and z5(t5['fo95']['new'])==row(FO[(5,.95)])
ta=''.join(f"{n} & {z5(t5[k]['new'])} \\\\\n" for n,k in (('One critical layer','one'),('Two to five independent layers','five'),('Five layers, half of the unavailability shared','half'),('Five layers, all of it shared','all'),('Five layers, the other four twice as unavailable as networking','twice'),('Five layers, the other four five times as unavailable','fivetimes'),('Five layers, failover works in 99\\% of the faults','fo99'),('Five layers, failover works in 95\\% of the faults','fo95')))
m('gridCells',s7['grid_cells']); m('gridChanged',s7['grid_changed'])
sc={x['name']:x for x in s7['scenarios']}; f7=lambda n:f"{100*sc[n]['share']:.1f}\\%"; assert all(x['inside'] for x in s7['scenarios'])
m('senAll',f7('all candidates as sizing changes')); m('senThousand',f7('both detectors and 1,000 missed by both')); m('senFalse',f7('20% false positives in the first detector, alone')); m('senLeave',f"{s7['missed_to_leave']:,}")
bm=json.load(open(H+'/results/benchmark.json')); m('bmCases',bm['cases']); m('bmHalf',bm['combined']['tp']+bm['combined']['fn']); assert bm['cases']==2*(bm['combined']['tp']+bm['combined']['fn'])
for a,k in (('One','first'),('Two','combined')): m('bmTp'+a,bm[k]['tp']); m('bmFp'+a,bm[k]['fp']); m('bmPre'+a,f"{100*bm[k]['precision']:.0f}\\%"); m('bmRec'+a,f"{100*bm[k]['recall']:.0f}\\%")
m('bmOps',len(bm['operators']))
m9=json.load(open(H+'/results/models_589.json')); assert len(m9['used'])==3 and m9['common']==589; q9=[m9['positives'][k]['share'] for k in m9['positives']]; assert len(q9)==3; m('mnSpan',f'{100*(max(q9)-min(q9)):.2f}'); c9=json.load(open(H+'/results/census_result.json'))['rate_ci']; assert c9[0]<m9['positives']['at least two']['share']<c9[1]
m('mnAgree',f"{100*m9['raw_agreement']:.0f}\\%"); m('mnKappa',f"{m9['fleiss'][0]:.2f}"); m('mnKappaCI',f"{m9['fleiss'][1]:.2f}--{m9['fleiss'][2]:.2f}")
for a,k in (('All','all three'),('Maj','at least two'),('Any','at least one')): m('mn'+a,m9['positives'][k]['changes']); m('mnRate'+a,f"{100*m9['positives'][k]['share']:.1f}\\%")
import csv as _c
_a=list(_c.DictReader(open(H+'/results/audit_589_changes.csv'))); m('cenDefault',len({x['id'] for x in _a if x['reading']=='size' and x['attribute']=='default'}))
open(T+'/tab_avail.tex','w').write(ta)
lq={(x['k'],x['rlo']):x['q'] for x in s5['least_q']}; m('foThree',f"{100*lq[(5,99.9)]:.1f}\\%"); assert lq[(5,99.95)]>.99999
m('shiftNone',AV[(5,0,5)]['none']); m('shiftNoneFo',FO[(5,.95)]['none'])
open(T+'/tab_anchor.tex','w').write(t)
dg=json.load(open(H+'/results/cases_dg.json')); t=''
g=lambda x:f"{float(x):g}\\%"
for c,x in dg['cases'].items(): t+=f"{c} & {x['units']} & {x['request']} & {x['latency']} & {x['recovery']} & {g(x['strictest'])} & {x['product']['1']} & {x['product']['5']} \\\\\n"
open(T+'/tab_cases.tex','w').write(t)
m('dgUnits',dg['units']); m('dgReq',dg['request']); m('dgLargeFive',dg['services']['5']['large']); m('dgLargeOne',dg['services']['1']['large']); m('dgMedFive',dg['services']['5']['medium']); m('dgNoReqD',dg['cases']['D']['units']-dg['cases']['D']['request'])
_d=[x['design'] for x in dg['cases'].values()]; assert all(x['zones']==3 and x['db_backup_days']>=14 and x['pitr'] and x['run_regions']==1 and x['cdn'] and not x['origin_failover'] and x['cache_nodes']==0 and 'serverless' in x['compute'] for x in _d) and [c for c,x in dg['cases'].items() if x['design']['in_production']]==['E'] and sum(x['copy_region'] for x in _d)==2
assert all(x['product'][k]=='large' for c,x in dg['cases'].items() if c!='D' for k in '12345') and [dg['cases']['D']['product'][k] for k in '125']==['medium','large','large'] and [c for c,x in dg['cases'].items() if x['product_async']['5']=='none']==['E']
m('dgUnitsNew',dg['units']-dg['cases']['E']['units']); m('dgReqNew',dg['request']-dg['cases']['E']['request'])
m('dgBackLo',min(x['db_backup_days'] for x in _d)); m('dgBackHi',max(x['db_backup_days'] for x in _d))
mc=json.load(open(H+'/results/model_check.json'))
m('mcEqual',mc['all_equal']); m('mcKappa',f"{mc['fleiss'][0]:.2f}"); m('mcKappaCI',f"{mc['fleiss'][1]:.2f}--{mc['fleiss'][2]:.2f}"); m('mcRate',f"{100*mc['rate'][0]:.1f}\\%"); m('mcRateCI',f"{100*mc['rate'][1]:.1f}--{100*mc['rate'][2]:.1f}\\%"); m('mcN',mc['majority']['n'])
_n=json.load(open(H+'/results/human_strata.json'))['strata']; _t=mc['strata']; assert [_t[a][1] for a in 'DWN']==[35,55,10] and _t['D'][0]==35 and _t['W'][0]==1 and _t['N'][0]==0
m('strD',_t['D'][1]); m('strW',_t['W'][1]); m('strN',_t['N'][1]); m('popW',c_(_n['W'])); m('popN',c_(_n['N']))
from scipy.stats import beta as _b
def _cp(y,k): return f"{0 if y==0 else 100*_b.ppf(.025,y,k-y+1):.0f}--{100 if y==k else 100*_b.ppf(.975,y+1,k-y):.0f}\\%"
m('cpD',_cp(35,35)); m('cpW',_cp(1,55)); m('cpN',_cp(0,10))
ce=json.load(open(H+'/results/census_result.json')); m('cenRead',ce['read']); m('cenMiss',ce['missed']); m('cenW',ce['reading']['W']['size']); m('cenN',ce['reading']['N']['size']); m('cenUn',ce['unclear']); m('cenRate',f"{100*ce['rate']:.1f}\\%"); m('cenCI',f"{100*ce['rate_ci'][0]:.1f}--{100*ce['rate_ci'][1]:.1f}\\%"); m('cenSized',f"{100*ce['sized']['rate']:.1f}\\%"); m('cenSizedCI',f"{100*ce['sized']['ci'][0]:.1f}--{100*ce['sized']['ci'][1]:.1f}\\%"); m('cenTotal',c_(ce['detected']+ce['missed'])); m('cenFound',f"{100*ce['share_found_by_script']:.0f}\\%")
assert ce['rate_ci'][0]>r['cp']['2_82'][1] and ce['rate_ci'][1]<r['cp']['2_82'][2] and ce['sized']['ci'][0]>r['cp']['2_44'][1] and ce['sized']['ci'][1]<r['cp']['2_44'][2]
assert mc['majority']['differ']==[['P072','W','no','yes']] and mc['used']==['GPT-6.2','Gemini 3 Flash Preview','DeepSeek-V3.2'] and mc['models']['Grok 4.5']['excluded']
open(T+'/numbers.tex','w').write('% generated by experiments/make_numbers.py; do not edit\n'+''.join(f'\\newcommand{{\\n{a[0].upper()+a[1:]}}}{{{v}}}\n' for a,v in M.items()))
# tables
def num(v): return f'{v:,}'
rows=[('CPU (vCPU)','cpu'),('RAM (GB)','ram'),('Storage (GB)','sto')]
t=''.join(f"{l} & {num(d['A'][q][0])} & {num(d['A'][q][1])} & {M['aVar'+q.capitalize()]} & {num(d['B'][q][0])} & {num(d['B'][q][1])} & {M['bVar'+q.capitalize()]} \\\\\n" for l,q in rows)
t+='\\midrule\n'+"Compute cost (USD/month) & "+' & '.join(f"{d[c]['comp'][0]:,.0f} & {d[c]['comp'][1]:,.0f} & {M[c.lower()+'VarComp']}" for c in 'AB')+' \\\\\n'
open(T+'/tab_baseline.tex','w').write(t)
t=''.join(f"{x[0]} & {'yes' if x[6] else 'no'} & {x[1]} & {x[2]} & {x[3]} & {x[4] if x[4]==x[5] else str(x[4])+'/'+str(x[5])} \\\\\n" for x in C)+f"\\midrule\nTotal & & {prov} & {com} & {siz} & {M['arch']} \\\\\n"
open(T+'/tab_app.tex','w').write(t)
t=''.join(f"\\texttt{{c2pf1.{w['class']}}} & {100*w['A']:.2f} & {100*w['P']:.1f} & {w['SLOc']:.2f} & {w['Pc']:.2f} & {w['Rc']:.2f} & {w['score']:.2f} \\\\\n" for w in r['example']['rows'])
# tab_example: dropped from the paper, scores are macros
t=''
for w in (.1,.2,.4):
    t+=f"{w:.1f} & "+' & '.join(p1(f(.1,g,w)['strategies'][q]['rev'][0]) for g in (1.,1.26,1.41) for q in ('direct','class','headroom'))+' \\\\\n'
open(T+'/tab_rev.tex','w').write(t)
print(len(M),'macros')
for a,v in M.items(): print(a,v,end=' | ')
