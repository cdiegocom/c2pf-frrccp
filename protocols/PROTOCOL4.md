# Fourth protocol (C2PF, CIbSE 2027) - human coding, fixed on 2026-12-24 before the sample was drawn and before any human answer

Two people code independently, without seeing each other's answers, the script's answers, the author's original classification or the paper.

## Part 1. Public commits (checks mine.py)
Population: the commits of the public baseline after removing copies (studies2.py). Strata, from the changed lines of the modified .tf and .tfvars files: D, detected by the script as a sizing change; W, not detected but with a word or value related to size; N, the rest. Random sample with seed 20261225: 40 from D, 40 from W, 20 from N, shuffled in a different order for each coder. The sample of 100 commits read by the AI model is not reused, because it had copies and few difficult negatives.
Question 1: does the commit replace the written value of an instance type, processor, memory, storage or number of instances by another? yes / no / cannot tell.
Question 2, only for yes: increases / decreases / both / cannot tell.

## Part 2. Case C (82 commits)
Question: sizing / other architectural parameter / neither / cannot tell. More than one may apply to a commit; sizing prevails, then architecture.
The definitions are written for this coding, because the thesis did not record the criterion. The author confirms them before sending and does not change them afterwards.

## Analysis
- Agreement between the two coders before any discussion: percentage and Cohen's kappa, 95% bootstrap interval over commits (10,000 resamples). "Cannot tell" is a category of its own.
- Disagreements are then settled by the two coders together, without the author. What remains unsettled is reported as such.
- Part 1: share of human "yes" in each stratum of the settled coding, weighted by stratum size, gives precision and recall of the script and a corrected rate of sizing changes in public code.
- Part 2: settled counts, their Clopper-Pearson intervals, and kappa of the settled coding with the author's original classification, if he can supply it by commit.
- All results are reported, also if they change the 2 of 82, the 11 architectural changes or the public rate.

## Amendment 1 (2026-12-24, before any human answer and before sending)
A dry run with made-up answers showed that 20 items from N say little and that W decides the precision of recall. The sample becomes 35 from D, 55 from W and 10 from N, same seed. A commit in N has no word or value related to size in its changed lines, so N is a check: it counts as zero in the corrected rate unless a coder answers yes there. Intervals of the stratum proportions use the Beta(y+0.5, n-y+0.5) distribution.

## Amendment 2 (2026-12-24, before any human answer)
PROTOCOL9 found sizing changes in stratum N, so the zero of amendment 1 is wrong. If the human coding is run, the rate of N is not set to zero. The coders also receive part 1b, with 150 changes of PROTOCOL9 (75 read as size and 75 read as not size or unclear, drawn with seed 20261227 from the distinct pairs of block and attribute), without the reading of the model. Question: does the change replace an instance type, processor, memory, storage or number of instances? yes / no / cannot tell.
