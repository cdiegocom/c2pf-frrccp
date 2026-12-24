# Ninth protocol (C2PF, CIbSE 2027) - census of the undetected commits, fixed on 2026-12-24 before any result below was computed

Status: exploratory, not registered externally. Reason: a second simulated review pointed out that 10 commits represent the 35,083 of stratum N of PROTOCOL4, and that an interval which ignores this stratum is too narrow. The review is right. The code of PROTOCOL6 sets the rate of N to zero when no "yes" is observed (amendment 1 of PROTOCOL4), so the published intervals of recall and of the corrected proportion leave out the uncertainty of 86% of the commits.
Known when this was written: all earlier results.

Decision taken before the results: the population recall and the corrected proportion of PROTOCOL6 leave the paper. The sample is reported by stratum, with Clopper-Pearson intervals, as an exploratory audit.

## Census
The 710 repositories are cloned again and every commit of the public baseline is read by a script, with the strata of PROTOCOL4. By the definition of question 1, a sizing change replaces a written value by another. A commit is a CANDIDATE when, inside one hunk, it has any of these:
 (a) the same attribute assigned a different literal value, for a bare `count`, an attribute that ends in `_count`, or an attribute or value with a size word (the SIZE expression of sample_human.py);
 (b) a removed and an added assignment, of any names, whose values are different integers;
 (c) a removed and an added line that are equal except for their digits.
Commits without a candidate cannot replace a numeric size or an instance type written in the code, except across hunks or in a form that these three rules do not read, which is a limit.
Measures: candidates in N and in W, attributes involved, repositories no longer available. The candidates of N are then sorted by the attribute that changes. Those whose attribute can mean a number of instances or a size are read one by one by the AI model that assists the author, which is not human coding and is reported as such.
Result for the paper: the number of commits of N that change a size by this reading, and the number of candidates as an upper limit within the rules above. All results are reported, whichever way they go.

## Amendment 1 (2026-12-24, after the counts of candidates and the attribute names of N, and before any candidate was read)
Counts seen: 3,450 candidates in N and 1,104 in W, all 710 repositories available, strata equal to those of PROTOCOL6 (821, 5,061, 35,083). The list of attributes shows that N does contain sizes, such as `count` of machines and memory limits, so the zero assumed by PROTOCOL4 is wrong.
The reading is extended to W, so that the census replaces the sample. For each candidate a second script (census_context.py) takes from the file at that commit the block that encloses the changed value (resource type, variable name, map name). Changes are read as pairs of enclosing block and attribute, with the old and the new value. Attributes that plainly mean something else (versions, images, ports, addresses, times, thresholds, identifiers) are removed by a list of words in the script before the reading.
Decision rule of the reading: "size" when the value is an instance type, processor, memory, storage or number of instances, nodes, tasks or replicas of a compute or database resource, scaling limits included. "Not size" when it counts other things (subnets, addresses, rules, alarms, days, retries, on/off switches from 0 to 1 or from 1 to 0 of a whole resource). "Unclear" when the block does not tell. Changes under different attribute names (renames) are not read, which is a limit.
The new count of sizing commits is reported with and without the unclear ones. It replaces neither the script's rate in the comparison with Case C nor its interval, but is shown beside it.

## Amendment 2 (2026-12-24, after a first look at the list of blocks and before any classification was recorded)
The first list paired lines by the attribute name alone and in order. In rewritten files it paired values of different variables (for example `1` with `t2.small`). The pairs are now formed by attribute AND enclosing block, taken from the old and the new version of the file, across the whole file. Changes whose block does not exist in both versions are not counted. The list is made again and only the new list is classified. The first list already showed that the script misses sizes given as the default of a variable, such as `variable "instance_count" { default = 2 }`, because it looks at the attribute name `default` and not at the name of the variable.

## Result of the reading (2026-12-24)
The list has 589 commits, 233 of W and 356 of N, and 585 pairs of block and attribute after the attributes named in the scripts were removed. The rules that record the reading are in data/census_reading.py, and each decision is in results/census_reading.csv.
Departure from the text above: the paper shows the corrected rate as the main public rate, and the rate of the script beside it, because the script is now known to undercount.

## Amendment 3 (2026-12-24, after the results of PROTOCOL11)
Writing one reason for each of the 589 commits (audit_589.py) showed readings that were wrong. All the changes read as sizes were then read again one by one, and ten rows were corrected in data/census_corrections.csv: an option read as a size, a number of buckets, the same quantity written in another way, resources switched on or off through a map, and values without a named block, now unclear. The rules of the first reading are kept as they were, because PROTOCOL11 tested them. The first count was 317 changes and 13 unclear. The new one is in results/census_result.json and replaces it in the paper. The text of the first count above is not changed.
The words "census" and "corrected rate" are not used in the paper any more. The reading covers all the candidates of the complementary detector, and not all the undetected commits.
