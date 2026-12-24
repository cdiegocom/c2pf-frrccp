# Third protocol (C2PF, CIbSE 2027) - fixed on 2026-12-24, after a simulated review and before any result below was computed

Status: exploratory. Reason: Table 7 of the previous version compared plans with different numbers of nodes, against the equal-cost rule that the paper itself applies in RQ3. Expected by construction, and stated in advance: a uniform headroom of the same cost, spread over the same zones, should do about as well as the anchored class, because both multiply the estimate. If so, the text must say that the protection comes from the margin and the number of zones, not from the class label.

Same model, seed, draws and g x sigma grid, S = 100 ms, RLO in {99%, 99.9%}.
1. Equal cost: headroom calibrated to the mean nodes of (a) the class and (b) the anchored class, at least one node per zone, spread over the same zones. Measures: revised, withstands zone loss.
2. Equal nodes, different zones: the anchored plan of RLO 99.9% spread over 1, 2 and 3 zones. Measure: withstands zone loss (nodes left = floor(U(z-1)/z)).
3. Margin of the anchored class: 25%, 50% and 100%.
4. Public baseline: the share of commits that change sizing with at least 50 commits per repository, and without the repositories in the top 1% of commits.
All results are reported in the package; the paper reports 1 and 2 whatever they show.

## Amendment 1 (2026-12-24, after items 1 to 3 were known)
Item 1 showed the anchored class ahead of equal-cost headroom in all 18 scenarios. To find the cause, a further control was added: headroom of the same cost with the count rounded up to a multiple of the zones. It was first tried on three scenarios per RLO and is computed here for all 18.
