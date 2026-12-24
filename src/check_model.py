"""Independent check of the closed form in study.py: event simulation of FCFS M/M/c at each class envelope (target 0.90)."""
import json, os, subprocess, tempfile
H=os.environ.get('C2PF_HOME') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC=os.path.dirname(os.path.abspath(__file__)); r=json.load(open(H+'/results/results.json'))
b=os.path.join(tempfile.mkdtemp(),'des'); subprocess.check_call(['gcc','-O3','-o',b,SRC+'/des.c','-lm'])
out={}
for n,c in (('small',4),('medium',16),('large',32)):
    m,se=map(float,subprocess.check_output([b,repr(r['envelope']['0.1'][n]),str(c),'0.1','0.5','20','5000000','200000']).split())
    out[n]={'mean':m,'se':se}; print(n,m,se)
json.dump(out,open(H+'/results/check_model.json','w'),indent=1)
