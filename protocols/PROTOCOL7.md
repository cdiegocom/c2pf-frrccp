# Seventh protocol (C2PF, CIbSE 2027) - conventional redundancy and availability model, fixed on 2026-12-24 before any result below was computed

Status: exploratory, not registered externally. Reason: a review asked how much of the protection against a zone loss remains when C2PF is replaced by a usual redundancy policy, and how much the class depends on the availability model.
Known when this was written: all earlier results. By construction, C2PF anchored at 99.9% and the three-zone policy below give the same plan. Expected and stated in advance: C2PF adds no protection over that policy at 99.9% or above; any difference is in the lower objectives, where C2PF asks for fewer zones, and two zones need more nodes than three to survive a loss.

## Part A. Conventional policy
Same queue, loads and errors as PROTOCOL.md (S = 100 ms, seed 20261224, 200,000 draws, nine combinations of g and sigma). n = nodes for 1.5 times the estimate.
- Conv3: three zones for every service, ceil(max(n,3) x 3/2) nodes. Usual practice, chosen without looking at the objective.
- Conv3 without reserve: three zones, max(n,3) nodes.
- C2PF anchored, first class: the smallest class that attains the RLO. One zone: n nodes, no reserve, since no plan survives the loss of a single zone.
- C2PF anchored, fewest nodes: among all classes that attain the RLO, the one whose plan has fewest nodes; ties go to the smaller class.
RLO in {95%, 99%, 99.5%, 99.9%, 99.95%}, k = 5 and k = 1. Measures: mean nodes, revised, withstands zone loss (nodes left = floor(U(z-1)/z)).
Portfolio: the 52 request targets of cases D to G, each with the load distribution of the study. Mean nodes per service under each policy, and share of services planned with a reserve for a zone loss.

## Part B. Availability model
Class unavailability u = 1%, 0.1%, 0.01%. Availability with k critical layers of which a fraction b of the unavailability is shared: A = (1 - b u)(1 - (1 - b) u)^k. b in {0, 0.25, 0.5, 1}, k in 1..5. Layers other than networking worse by a factor m in {1, 2, 5, 10}: u_layer = m u, networking keeps u.
Measures: class required by each of the 52 targets, and the number with no class.

All results are reported, whichever side they favour. If C2PF adds no protection, the paper says so and claims only the derivation and the record of the decision.
