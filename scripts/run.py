"""Reruns the study in results/regenerated and compares it with results/reference.
  python scripts/run.py --quick   without the three slow scripts
  python scripts/run.py --full    everything that needs no network
  python scripts/run.py --only studies5.py
Exit code 0 only when every script ends well and every compared file agrees."""
import json,os,platform,shutil,subprocess,sys,time
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O=os.path.join(R,'results','regenerated'); REF=os.path.join(R,'results','reference')
SLOW=['check_model.py','robustness.py','studies2.py']; TOL=1e-9
STEPS=['study.py','check_model.py','robustness.py','studies2.py','studies3.py','cases_dg.py','analyze_models.py','studies4.py','check_studies4.py','studies5.py','census_result.py','audit_589.py','analyze_589.py','studies7.py','benchmark.py','studies6.py','make_numbers.py','make_figures.py']
def close(a,b,p=''):
    if isinstance(a,dict) and isinstance(b,dict): return [p+'/keys'] if a.keys()!=b.keys() else [x for k in a for x in close(a[k],b[k],f'{p}/{k}')]
    if isinstance(a,list) and isinstance(b,list): return [p+'/length'] if len(a)!=len(b) else [x for i,(u,v) in enumerate(zip(a,b)) for x in close(u,v,f'{p}/{i}')]
    if isinstance(a,(int,float)) and isinstance(b,(int,float)) and not isinstance(a,bool): return [] if a==b or abs(a-b)<=TOL*max(1,abs(a)) else [f'{p}: {a} / {b}']
    return [] if a==b else [f'{p}: {a!r} / {b!r}']
def main(a):
    only=a[a.index('--only')+1] if '--only' in a else None; full='--full' in a
    shutil.rmtree(O,ignore_errors=True)
    for d in ('data','results','tex/figures'): os.makedirs(os.path.join(O,d))
    for f in ('industrial/thesis.json','services/objectives_DG.csv','services/design_DG.json','model-check/model_answers.csv'): shutil.copy(os.path.join(R,'data',f),O+'/data/')
    for f in ('iac_commits.csv','iac_flow.json','human_strata.json','census.json','census_reading.csv'): shutil.copy(os.path.join(R,'data/public',f),O+'/results/')
    shutil.copy(R+'/data/public/census_corrections.csv',O+'/data/'); shutil.copytree(R+'/data/candidates-for-models/answers',O+'/data/answers-589')
    shutil.copy(R+'/data/trace/trace_jobs.csv',O+'/results/')
    skip=[] if full else SLOW
    # outputs that a step needs and that are not regenerated in this run come from the reference
    for f in os.listdir(REF):
        s={'results.json':'study.py','model_check.json':'analyze_models.py','benchmark_cases.json':'benchmark.py','models_589.json':'analyze_589.py'}.get(f,f[:-5]+'.py')
        if s in skip or (only and s!=only): shutil.copy(os.path.join(REF,f),O+'/results/')
    import numpy,scipy,matplotlib
    log=[f'python {platform.python_version()} on {platform.system()} {platform.machine()}; numpy {numpy.__version__}, scipy {scipy.__version__}, matplotlib {matplotlib.__version__}',f'mode: {"only "+only if only else "full" if full else "quick"}']; bad=0; print(*log,sep='\n')
    for s in ([only] if only else [x for x in STEPS if x not in skip]):
        t=time.time(); p=subprocess.run([sys.executable,os.path.join(R,'src',s)],cwd=O,env={**os.environ,'C2PF_HOME':O,'PYTHONDONTWRITEBYTECODE':'1'},capture_output=True,text=True)
        log.append(f'{s}: exit {p.returncode}, {time.time()-t:.0f} s'); print(log[-1],flush=True)
        if p.returncode: bad+=1; log.append(p.stderr[-2000:]); print(p.stderr[-2000:])
        if s=='check_studies4.py': log.append(p.stdout.strip())
    for f in sorted(os.listdir(REF)):
        s={'results.json':'study.py','model_check.json':'analyze_models.py','benchmark_cases.json':'benchmark.py','models_589.json':'analyze_589.py'}.get(f,f[:-5]+'.py')
        if s in skip or (only and s!=only): log.append(f'{f}: not regenerated in this mode'); continue
        q=os.path.join(O,'results',f); d=close(json.load(open(os.path.join(REF,f))),json.load(open(q))) if os.path.exists(q) else ['missing']
        log.append(f'{f}: '+('equal' if not d else f'{len(d)} differences, first {d[:3]}')); bad+=bool(d)
    if not only:
        T=R+'/results/reference-tex'
        for f in sorted(os.listdir(T)):
            e=os.path.exists(O+'/tex/'+f) and open(T+'/'+f).read()==open(O+'/tex/'+f).read(); log.append(f'{f}: '+('equal' if e else 'DIFFERENT')); bad+=not e
        for f in sorted(os.listdir(R+'/results/audit')):
            e=os.path.exists(O+'/results/'+f) and open(R+'/results/audit/'+f).read()==open(O+'/results/'+f).read(); log.append(f'{f}: '+('equal' if e else 'DIFFERENT')); bad+=not e
    log.append('RESULT: '+('everything compared is equal' if not bad else f'{bad} problems')); open(O+'/log.txt','w').write('\n'.join(log)+'\n'); print(*log[-30:],sep='\n'); return bool(bad)
if __name__=='__main__':
    if not any(x in sys.argv for x in ('--quick','--full','--only')): sys.exit(__doc__)
    sys.exit(main(sys.argv[1:]))
