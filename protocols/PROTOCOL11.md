# Eleventh protocol (C2PF, CIbSE 2027) - sensitivity to classification errors, controlled Terraform changes and marginals of the availability model, fixed on 2026-12-24 before any result below was computed

Status: exploratory, not registered externally. Reason: a third simulated review.
Known when this was written: all earlier results. The review itself shows the arithmetic of part A for the additional detections, so part A was known in outline.

## Part A. Sensitivity of the public proportion
Base: 40,965 commits, 821 detected by the first detector, 317 added by the complementary detector, 13 unclear, 589 candidates read.
Scenarios: 0, 50, 75 and 100% of the 317 accepted; plus the 13 unclear; all 589 candidates as positive; the combined count plus 500 and 1,000 hypothetical changes that both detectors missed; false positives of 5, 10 and 20% in the 821, alone (with none of the 317) and in the combined count (821 and 317 alike).
Turning points: how many further missed changes, and what share of false positives in the combined count, would take the public proportion out of the 95% Clopper-Pearson interval of Case C (2 of 82), with the limits not rounded.
These scenarios say nothing about how many errors there are.

## Part B. Controlled changes
The detectors were frozen before the cases were written, and are not changed after the results: mine.py (first detector) and census.py, census_context.py and census_reading.py (complementary detector, whose reading rules were written by the AI model after reading the real candidates). Their hashes are at the end of this protocol. The files are only reorganized so that the same functions can be called on two texts, which is checked by repeating the real list of candidates.
Cases: pairs of an old and a new Terraform text, built by a generator (benchmark.py, seed 20261228) from templates and operators. The label comes from the operator. Sixteen operators change a size and sixteen do not, with 10 cases each and random names and values. Both texts must be read without error by an HCL parser. A change counts as sizing by the definition of PROTOCOL9: instance type, processor, memory, storage or number of instances, nodes, tasks or replicas, scaling limits included; not when it switches a whole resource on or off.
The operators include forms that the detectors are known or expected to miss: renamed variable with a new value, conditional expression, value inside a one-line object, value inside JSON text.
Measures: confusion matrix, precision, recall and F1 of the first detector and of the two combined, and the result by operator.
Limits stated in advance: the author of the cases is the AI model that wrote the detectors, the mix of operators is not that of real code, and the results are not estimates of precision or recall in the 40,965 commits.

## Part C. Availability model
Equation 4 did not keep the declared unavailability of a layer when part of it is shared: for the networking layer it gives u - b(1-b)u^2. The new form keeps it. A common event with probability b u stops all layers, and the remaining failure of each layer is conditional, so that networking has exactly u and each other layer exactly m u:
A = (1-u) ((1 - m u)/(1 - b u))^(k-1), for m >= b.
All rows of table 5 and the whole grid of PROTOCOL7 are computed again in both forms. Measure: rows and cells whose class changes. The new form replaces the old one in the paper whatever the result.

All results are reported.

## Hashes of the detectors when this was fixed
6911e1192d15c7b494a55d8eba9d3d6e8d55af477ab22bd91d6645bcdb73e4cb  mine.py
8f30d9c3e9d05f20044b2d6ee72e4e0e1fb7f600628719bf00d3da01492e9ff6  census.py
161d0cce345e9109fe79d9cbd3402e2c3f7e858ae555c2bc38756a9180373c9e  census_context.py
355289a4196657dc597a3f19f8be473f019a3a51c96058b8228829d473c2de6a  data/census_reading.py

## Notes added after the results (2026-12-24)
- Part B did not need the detectors to be reorganized. They ran unchanged, on a local git repository with one commit for each case. The hashes above are those of the files that ran.
- Writing the records of part A showed wrong readings, corrected in amendment 3 of PROTOCOL9. The base of the scenarios became 305 additional changes and 17 unclear ones, in place of 317 and 13. No scenario crossed the interval of Case C before or after.
- In part B, "combined" means the first detector or the rules of the complementary one, applied without anybody reading the case. In the real commits the changes accepted by the rules were read one by one.
