# Tenth protocol (C2PF, CIbSE 2027) - two variants of the anchored class, fixed on 2026-12-24 before any result below was computed

Status: exploratory, not registered externally. Reason: a second simulated review pointed out that the text used two selection policies without telling them apart. Checking the code showed one more problem. "Fewest nodes" in PROTOCOL7 chose one class for all loads, by the mean number of nodes, while the rule of the paper chooses for each service.
Known when this was written: all earlier results, those of PROTOCOL7 included.

Classes in order: small (1 zone), medium (2), large (3). Admissible: availability (1-u)^5 of the class attains the RLO. n = nodes for 1.5 times the estimate. Anchored nodes: n for one zone; ceil(max(n,z) z/(z-1)) for z >= 2. No upper limit of nodes is taken from the class.
- Anchored-MinClass: the first admissible class in the order.
- Anchored-MinNodes: for each service, the admissible class with fewest anchored nodes; ties go to the first in the order.
Test of the implementation: with n = 8 and an RLO of 99%, MinClass gives medium with 16 nodes and MinNodes gives large with 12.
Same loads, errors and seed as PROTOCOL.md. RLO in {95, 99, 99.5, 99.9, 99.95}%. Measures: mean nodes, revised, withstands zone loss (a plan in one zone never does), share of plans by class, share above the upper node bound of the class (2, 8, 16), and the mean nodes over the 52 request targets of cases D to G.
Expected: the two coincide at 99.9% and above; below, MinNodes picks three zones except for the smallest loads.
All results are reported.

## Amendment 1 (2026-12-24, written after its result was seen)
A check of the smallest cases showed that the formula of the anchored nodes asks for more nodes than the loss of a zone requires when n < z, since it raises n to z before adding the reserve. With n = 2 and three zones it gives 5, and 3 are enough. The formula stays as fixed above, and the paper now says so.
Added as a sensitivity check: the smallest plan with one node per zone that keeps n nodes when a zone is lost, max(z, ceil(n z/(z-1))). With it MinNodes at 99% takes three zones in all plans, instead of 86%, and equals the conventional policy with the same formula. The difference between MinNodes and that policy at 99% therefore comes from the floor.
Our tests had not shown this. One began at n = z, and another had the values of the floor as expected. Both were corrected.
