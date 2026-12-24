# Rules and equations as implemented

## Classes
Order: small, medium, large. Zones z = 1, 2, 3. Upper node bounds 2, 8, 16. Unavailability declared for networking u1 = 1%, u2 = 0.1%, u3 = 0.01%. All 150 values are in `sizing_classes.csv`.

## Response time (equation 3, `src/study.py`, `attain`)
M/M/c with 2 servers per node, t = 0.5 s, target 0.90. The fraction takes its limit mu t when a = c - 1. A class with a >= c attains nothing. `need(load)` is the smallest number of nodes that attains the target.

## Plans
| Name in the paper | Nodes | Zones | Script |
|---|---|---|---|
| Direct | need(estimate) | none | `study.py` |
| Class | upper bound of the smallest class that serves the estimate, and at least the class that the RLO requires in table 4 | of the class | `study.py`, `studies3.py` |
| Headroom | need((1+h) estimate), h calibrated by bisection so that the mean number of nodes equals the target; at least z in table 4 | those of MinClass in table 4 | `study.py`, `studies3.py` |
| Anchored, MinClass | equation 2 with the first admissible class | of the class | `studies3.py`, `studies6.py` |
| Anchored, MinNodes | equation 2 with the admissible class that gives fewest nodes for that service; ties go to the smaller class | of the class | `studies6.py` |
| Conventional | equation 2 with three zones, whatever the RLO | 3 | `studies4.py` |

Equation 2: n = need(1.5 estimate). N = n for one zone. N = ceil(max(n, z) z / (z-1)) for z >= 2. When n < z, n is raised to z, a floor of one demand-bearing node per zone that asks for more nodes than the loss of a zone requires. The smallest plan is max(z, ceil(n z / (z-1))), and `studies6.json`, key `minimal`, has the results with it. The node bounds of the class do not limit N.
Admissible by reliability: (1-u)^k >= RLO, with k = 5 unless stated.
Withstands zone loss: need(true load) <= N - ceil(N/z). One zone never does.
In `studies4.json`, "fewest" chooses one class for all loads by the mean number of nodes. It was replaced by MinNodes of PROTOCOL10, which chooses for each service, and is not used in the paper.

## Availability model (equation 4)
u = q u_z + (1-q) u1 for z >= 2, and u = u1 for z = 1.
A = (1-u) ((1 - m u) / (1 - b u))^(k-1), for m >= b
A common event with probability b u stops all layers. Given that it does not occur, layer i fails with 1 - (1 - u_i)/(1 - b u), so its total unavailability is exactly u_i (u for networking, m u for the others). PROTOCOL7 used (1 - b u)(1 - (1-b) u)(1 - (1-b) m u)^(k-1), which gave networking u - b(1-b)u^2. All rows of table 5 are the same in both forms, and 97 of the 300 cells of the grid of PROTOCOL7 change (`studies7.json`).
q: share of the faults that redundancy masks. b: share of u in common events. m: unavailability of the other layers relative to networking. k: critical layers.

| Row of table 5 | k | b | m | q | Script |
|---|---|---|---|---|---|
| One critical layer | 1 | 0 | 1 | 1 | `studies7.py` |
| Two to five independent layers | 2 to 5 | 0 | 1 | 1 | `studies7.py` |
| Half of the unavailability shared | 5 | 0.5 | 1 | 1 | `studies7.py` |
| All of it shared | 5 | 1 | 1 | 1 | `studies7.py` |
| The other four twice as unavailable | 5 | 0 | 2 | 1 | `studies7.py` |
| The other four five times as unavailable | 5 | 0 | 5 | 1 | `studies7.py` |
| Failover works in 99% | 5 | 0 | 1 | 0.99 | `studies7.py` |
| Failover works in 95% | 5 | 0 | 1 | 0.95 | `studies7.py` |

The class is the first with A >= RLO (MinClass).
