# Analytical study protocol (C2PF, CIbSE 2027) - fixed on 2026-12-24, before any result was computed

Status: exploratory. Not registered in an external registry. SHA-256 of this file is in PROTOCOL.sha256.

## Question
RQ3. How much of a low sizing-revision rate is produced by the coarseness of the sizing classes alone?

## Model
- Node: 2 vCPUs (thesis Table 4, compute capacity). Class node ranges: small 1-2, medium 4-8, large 8-16 (thesis Table 4, scaling).
- Service: M/M/c, c = 2 x nodes, mean service demand S. PLO: P(T <= 0.5 s) >= 0.90 (thesis Figure 9).
- n*(l): smallest number of nodes meeting the PLO at arrival rate l.
- Estimate e: log-uniform between the largest rate served by 1 node and the largest rate served by 16 nodes.
- True demand l = e * g * exp(sigma * Z), Z ~ N(0,1).
- g in {1.00, 1.26, 1.41}: no bias and the two executed/planned vCPU ratios of the baseline cases (used as proxies for demand growth).
- sigma in {0.1, 0.2, 0.4}; S in {50, 100, 200} ms. Base scenario: g = 1.26, sigma = 0.2, S = 100 ms.

## Strategies (U = upper node bound of the plan)
- Direct: U = n*(e).
- Class: smallest class whose upper bound is >= n*(e).
- Headroom, equal budget: U = n*((1+h) e), h by bisection so that mean U equals the mean U of Class.
- Guarded class: smallest class whose upper bound is >= n*(1.41 e); large when none is.
- Headroom, equal budget to Guarded class.

## Measures
- Revision probability: P(n*(l) > U), i.e. the plan has to be enlarged.
- Mean U; mean ratio U / n*(l).
- 200,000 draws per scenario, seed 20261224, same draws for all strategies. 95% intervals: normal approximation; paired for differences.

## Companion analyses (deterministic)
- End-to-end availability of a class as the product of five layers in series, each at the class's networking availability (assumption).
- Class selected for each (RLO, load) pair and which objective determines it.
- Clopper-Pearson intervals for the revision counts of the application case.

## Reporting rule
Every scenario is reported, including those where the equal-budget headroom does as well as or better than the classes.
