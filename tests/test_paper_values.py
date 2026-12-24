import csv,glob,hashlib,json,os,re,unittest
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J=lambda f:json.load(open(f'{R}/results/reference/{f}.json')); T=lambda f:open(f'{R}/paper/{f}').read()
N=dict(re.findall(r'\\newcommand\{\\n(\w+)\}\{(.*)\}\n',T('numbers.tex')))
class Paper(unittest.TestCase):
    def test_headroom_324(self):
        g=[x['gap'] for x in J('studies2')['D']]; self.assertEqual((len(g),sum(x[1]>0 for x in g),sum(x[2]<0 for x in g)),(324,319,3)); self.assertEqual((N['FacHead'],N['FacN']),('319','324'))
    def test_share_of_load_range(self): self.assertEqual(round(100*next(x for x in J('results')['map'] if x['rlo']==.999)['share_rlo_decides']),77)
    def test_zone_loss(self): self.assertEqual(round(100*J('studies4')['policies']['conv3']['zone_ok'][0]),91)
    def test_575_divisions(self):
        t=[x for v in J('robustness')['taxonomies'].values() for x in v]; self.assertEqual(len(t),575); self.assertTrue(all(x['gap'][1]>0 for x in t))
    def test_27_scenarios(self): s=J('results')['scenarios']; self.assertEqual(len(s),27); self.assertTrue(all(x['class_minus_headroom'][1]>0 for x in s))
    def test_table_5(self):
        rows=[[int(v) for v in l.replace('\\\\','').split('&')[1:]] for l in T('tab_avail.tex').strip().splitlines()]; self.assertEqual(len(rows),8); self.assertTrue(all(sum(r)==52 for r in rows))
    def test_services(self):
        q=list(csv.DictReader(open(R+'/data/services/objectives_DG.csv'))); self.assertEqual((len(q),sum(bool(x['request']) for x in q)),(71,52))
    def test_catalog(self):
        c=list(csv.reader(open(R+'/models/sizing_classes.csv')))[1:]; self.assertEqual((len(c),sum(bool(v.strip()) for x in c for v in x[-3:])),(50,150))
    def test_candidates(self):
        c=J('census_result'); self.assertEqual((c['commits'],c['detected'],c['missed'],c['read']),(40965,821,305,589)); self.assertEqual(N['CenRate'],'2.7\\%')
        a=list(csv.DictReader(open(R+'/results/audit/audit_589.csv'))); self.assertEqual(([x['decision'] for x in a].count('size'),[x['decision'] for x in a].count('unclear'),len(a)),(305,17,589)); self.assertTrue(all(x['reason'] for x in a))
    def test_three_models(self):
        m=J('models_589'); p=m['positives']; self.assertEqual((m['common'],p['all three']['changes'],p['at least two']['changes'],p['at least one']['changes']),(589,292,315,349)); self.assertEqual((N['MnKappa'],N['MnAgree'],N['MnRateAll'],N['MnRateAny']),('0.85','89\\%','2.7\\%','2.9\\%'))
    def test_sensitivity(self): s=J('studies7'); self.assertTrue(all(x['inside'] for x in s['scenarios'])); self.assertEqual((N['SenAll'],N['SenThousand'],s['missed_to_leave']),('3.4\\%','5.2\\%',2371))
    def test_controlled_changes(self):
        for k in ('first','combined'):
            c=J('benchmark_cases'); y=[x['label']=='size' for x in c]; p=[x[k] for x in c]; b=J('benchmark')[k]; self.assertEqual((b['tp'],b['fp'],b['fn'],b['tn']),(sum(u and v for u,v in zip(y,p)),sum(v and not u for u,v in zip(y,p)),sum(u and not v for u,v in zip(y,p)),sum(not u and not v for u,v in zip(y,p))))
    @unittest.skipUnless(os.path.exists(R+'/paper/main.tex'),'the text of the paper is not distributed')
    def test_every_macro_exists(self): self.assertFalse(set(re.findall(r'\\n([A-Z]\w*)',T('main.tex')))-set(N))
    def test_protocol_hashes(self):
        f=[x for x in glob.glob(R+'/protocols/PROTOCOL*.md')]; self.assertEqual(len(f),12)
        for x in f: self.assertIn(hashlib.sha256(open(x,'rb').read()).hexdigest(),open(x[:-3]+'.sha256').read(),x)
if __name__=='__main__': unittest.main()
