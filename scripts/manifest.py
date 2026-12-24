"""python scripts/manifest.py         checks MANIFEST.sha256
python scripts/manifest.py --write writes it again"""
import hashlib,os,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F=[]
for d,s,f in os.walk(R):
    s[:]=[x for x in s if x not in ('.git','regenerated','__pycache__','.venv')]; F+=[os.path.relpath(os.path.join(d,x),R).replace(os.sep,'/') for x in f if x!='MANIFEST.sha256']
T=''.join(f"{hashlib.sha256(open(os.path.join(R,x),'rb').read()).hexdigest()}  {x}\n" for x in sorted(F)); M=os.path.join(R,'MANIFEST.sha256')
if '--write' in sys.argv: open(M,'w').write(T); print(len(F),'files')
else:
    a=set(open(M).read().splitlines()); b=set(T.splitlines()); print('manifest ok' if a==b else f'differences: {sorted(x.split()[-1] for x in a^b)}'); sys.exit(a!=b)
