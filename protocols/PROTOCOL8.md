# Eighth protocol (C2PF, CIbSE 2027) - failover that does not work, fixed on 2026-12-24 before any result below was computed

Status: exploratory, not registered externally. Reason: the availability of a class with several zones assumes that every failover works, and a review asked for this assumption to be varied.
Known when this was written: all results of PROTOCOL7.

Unavailability by class: u1 = 1% (one zone), u2 = 0.1%, u3 = 0.01%. A share q of the faults that redundancy should mask is masked. For classes with two or three zones the unavailability becomes q u_z + (1 - q) u1. The class with one zone does not change.
Layers in series, independent, all at the availability of the class: A = (1 - u)^k, k in {1, 2, 3, 5}. q in {1, 0.999, 0.99, 0.95, 0.9}.
Measures: class required by each of the 52 request targets of cases D to G, the number with no class, and the smallest q at which the large class still attains 99.9% and 99.95%.
All results are reported.
