import json,os,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
H=os.environ.get('C2PF_HOME') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC=os.path.dirname(os.path.abspath(__file__)); r=json.load(open(H+'/results/results.json')); F=os.path.join(H,'tex','figures')
plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Liberation Sans','Arial','DejaVu Sans'],'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42})
O=['small','medium','large']; col={'small':'#e3e3e3','medium':'#a9a9a9','large':'#5a5a5a'}
env=r['envelope']['0.1']; lo=r['lmax1']['0.1']; edges=[lo]+[env[c] for c in O]
fig,ax=plt.subplots(figsize=(5.9,2.45)); R=r['map']; 
for i,x in enumerate(R):
    for j,c in enumerate(O):
        if x['by_rlo'] is None: 
            ax.barh(i,edges[j+1]-edges[j],left=edges[j],height=.86,color='white',edgecolor='#777',hatch='////',lw=0); continue
        k=max(j,O.index(x['by_rlo'])); rel=O.index(x['by_rlo'])>j
        ax.barh(i,edges[j+1]-edges[j],left=edges[j],height=.86,color=col[O[k]],lw=0)
        ax.text(np.sqrt(edges[j]*edges[j+1]),i,O[k]+(' (reliability)' if rel else ' (load)' if O.index(x['by_rlo'])<j else ' (both)'),ha='center',va='center',fontsize=8,color='white' if O[k]=='large' else 'black')
    if x['by_rlo'] is None: ax.text(np.sqrt(edges[0]*edges[-1]),i,'no class attains it',ha='center',va='center',fontsize=8,bbox=dict(fc='white',ec='none',pad=1.5))
for e in edges[1:-1]: ax.axvline(e,color='white',lw=1.5)
ax.set_xscale('log'); ax.set_xlim(edges[0],edges[-1]); ax.set_xticks([round(e) for e in edges]); ax.set_xticklabels([str(round(e)) for e in edges]); ax.minorticks_off()
ax.set_yticks(range(len(R))); ax.set_yticklabels([f"{100*x['rlo']:g}%" for x in R]); ax.set_xlabel('Declared load (requests per second, log scale)'); ax.set_ylabel('Declared RLO')
ax.tick_params(length=2); fig.tight_layout(pad=.4); fig.savefig(F+'/class_map.pdf')
