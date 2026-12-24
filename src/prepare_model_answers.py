"""Raw answers of the models + the sampled commits -> data/model_answers.csv. Usage: python3 prepare_model_answers.py answers_dir sample.json
literal: both quoted values are in the commit (rule of exclusion). exchange: old value in a removed line and new one in an added line. path: last file of the commit."""
import csv,glob,json,os,re,sys
H=os.environ.get('C2PF_HOME') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC=os.path.dirname(os.path.abspath(__file__)); D=sys.argv[1]; S={x['id']:x['diff'] for x in json.load(open(sys.argv[2]))}
SRC={'GPT-6.2':['modelo-2.csv'],'Gemini 3 Flash Preview':['modelo-3.csv'],'DeepSeek-V3.2':[f'modelo-4-chat-{k}.txt' for k in range(1,8)],'Grok 4.5':['modelo-1-parcial.csv','modelo-1-parcial-arquivo-02.txt','modelo-1-parcial-arquivo-03.txt','modelo-1-parcial-arquivos-04-a-10.txt']}
sq=lambda s:re.sub(r'\s','',s)
def hit(v,L):
    if len(v)<=3 or re.fullmatch(r'[\w.]+',v): return any(re.search(r'(?<![\w.])'+re.escape(v)+r'(?![\w.])',l) for l in L)
    return any(sq(v) in sq(l) for l in L)
rows=[]
for m,fs in SRC.items():
    seen=set()
    for f in fs:
        T=open(f'{D}/{f}',encoding='utf-8-sig').read().splitlines()
        for r in (csv.reader(T) if f.endswith('.csv') else ([x.strip() for x in l.split('|')] for l in T)):
            if not r or not re.fullmatch(r'P\d{3}',r[0].strip()) or r[0] in seen: continue
            r=[x.strip() for x in r]+['']*6; i=r[0]; seen.add(i); y=r[1]=='yes'; L=S[i].split('\n')
            last=re.findall(r'^diff --git a/.+? b/(.+)$',S[i],re.M)[-1]
            rows.append([m,i,r[1],r[2],r[3],r[4],int(all(sq(v) in sq(S[i]) for v in r[3:5])) if y else '',int(hit(r[3].strip('"'),[l[1:] for l in L if l[:1]=='-']) and hit(r[4].strip('"'),[l[1:] for l in L if l[:1]=='+'])) if y else '',int(r[5]==last) if r[5] else ''])
w=csv.writer(open(H+'/data/model_answers.csv','w')); w.writerow('model id answer1 answer2 old new literal exchange path'.split()); w.writerows(rows); print(len(rows))
