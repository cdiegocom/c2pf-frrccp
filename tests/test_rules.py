import math,os,sys,unittest
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/src')
import numpy as np
from studies6 import admissible,min_class,min_nodes,nodes
CL=('small','medium','large')
class Rules(unittest.TestCase):
    def test_eight_nodes(self):                      # section 3.2 of the paper
        a,b=min_class(np.array([8]),99),min_nodes(np.array([8]),99); self.assertEqual((CL[a[0][0]],a[1][0]),('medium',16)); self.assertEqual((CL[b[0][0]],b[1][0]),('large',12))
    def test_floor_when_n_is_smaller_than_z(self):   # by hand: n is raised to z, so 2*2/1 = 4 and ceil(3*3/2) = 5
        self.assertEqual(nodes([1,5],0).tolist(),[1,5]); self.assertEqual(nodes([1,2],1).tolist(),[4,4]); self.assertEqual(nodes([1,2,3],2).tolist(),[5,5,5])
    def test_plan_survives_and_when_it_is_smallest(self):    # equation 2, from the smallest n
        from studies6 import fewest
        for i,z in ((1,2),(2,3)):
            for n in range(1,400):
                N=int(nodes(n,i)); left=lambda U:U-math.ceil(U/z); self.assertGreaterEqual(left(N),n); best=next(U for U in range(z,3*n+9) if left(U)>=n)
                self.assertEqual(int(fewest(n,i)),best); (self.assertEqual if n>=z else self.assertGreater)(N,best)
    def test_no_class(self): self.assertEqual(admissible(99.99),[]); self.assertIsNone(min_nodes(np.array([3]),99.99))
    def test_ties_go_to_the_smaller_class(self):
        for n in range(1,60):
            c,N=min_nodes(np.array([n]),99); alt=[int(nodes(n,i)) for i in admissible(99)]; self.assertEqual(N[0],min(alt)); self.assertEqual(c[0],admissible(99)[alt.index(min(alt))])
    def test_equation_4(self):                       # keeps the declared unavailability of every layer
        f=lambda u,k,m,b:(1-u)*((1-m*u)/(1-b*u))**(k-1); layer=lambda u,m,b:1-(1-b*u)*(1-m*u)/(1-b*u)
        self.assertAlmostEqual(f(.0001,5,1,0),.9999**5,15); self.assertAlmostEqual(f(.001,5,1,1),.999,15)
        for m,b in ((1,0),(1,.5),(2,.25),(5,1)): self.assertAlmostEqual(layer(.001,m,b),m*.001,15)
        q=.5*.001; r=1-(1-.001)/(1-q); x=(1-q)*(1-r)**2; self.assertAlmostEqual(f(.001,2,1,.5),x,15)   # built from the common event and the conditional failures
    def test_limit_of_equation_3(self):              # a = c - 1
        import re; s=open(R+'/src/study.py').read(); g={}; exec("import math\n"+s[s.index('def erlang_c'):s.index('CAP=1.0')]+"T=0.5\n"+s[s.index('def attain'):s.index('def lmax')],g)
        self.assertAlmostEqual(g['attain'](30.,4,.1),(g['attain'](30.-1e-6,4,.1)+g['attain'](30.+1e-6,4,.1))/2,6)
if __name__=='__main__': unittest.main()
