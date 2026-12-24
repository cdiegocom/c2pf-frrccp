# Second protocol (C2PF, CIbSE 2027) - fixed on 2026-12-24, before any result below was computed

Status: exploratory, not registered externally. SHA-256 in PROTOCOL2.sha256. PROTOCOL.md is unchanged and its results are known at this point.
Known when this was written: file formats, the number of repositories in the sampling frame, and the results of robustness.py. No trace value and no commit was analysed.

## Study A. Classes as carriers of architecture (RQ4)
Question: what does it cost to bind node count and architecture in one class, and what does the class add when the node count is set apart?
Same model, seed, draws and g x sigma grid as PROTOCOL.md, S = 100 ms. RLO in {99%, 99.9%}. Minimum class for the RLO as in the class map (medium, 2 zones; large, 3 zones).
- Load only: headroom of 50%, no architecture attached.
- Class: the selection rule of the paper (least class that serves the estimate and attains the RLO); planned nodes = upper bound.
- Anchored class: the least class that attains the RLO fixes the architecture (49 of the 50 attributes); only the compute scaling attribute is replaced, by the nodes for 1.5 times the estimate, at least one node per zone.
- Anchored class, zone-safe: the same, with nodes multiplied by z/(z-1) and rounded up, so that the plan holds after the loss of one of z zones.
Measures: attains RLO by design (yes/no), mean planned nodes, revision probability, probability that the plan still meets the PLO for the true load after losing one zone (nodes left = floor(U(z-1)/z)).
All are reported, whichever strategy they favour.

## Study B. Sizing changes in public infrastructure code (RQ2)
Question: how often do commits change sizing in repositories that do not use C2PF?
Frame: TerraDS (Zenodo 10.5281/zenodo.14217386), repositories with a managed AWS resource that has a size: aws_instance, aws_db_instance, aws_rds_cluster_instance, aws_launch_configuration, aws_launch_template, aws_autoscaling_group, aws_ecs_service, aws_ecs_task_definition, aws_eks_node_group; repository size up to 50 MB. Random order with seed 20261224; the first 2,000 are cloned.
Commit set: non-merge commits on the default branch that modify (not only create or delete) a .tf or .tfvars file, within 365 days of the first commit in which a sized resource appears.
Inclusion: at least 20 such commits.
Sizing change: in one file of the commit, a removed and an added line in the same hunk assign the same attribute different literal values, and either (i) the attribute is instance_type, instance_class, node_type, instance_types, cpu, memory, allocated_storage, max_allocated_storage, volume_size, min_size, max_size, desired_size, desired_capacity, desired_count, min_capacity, max_capacity, or a variable whose name ends with one of these, or (ii) both values are AWS instance types (also in a variable default). Quotes, comments and spacing are ignored.
Denominators: (1) all commits in the set, compared with 2 of 82; (2) commits that modify a file declaring a sized resource, compared with 2 of 44.
Estimates: pooled share and median repository share, 95% cluster bootstrap over repositories (10,000 resamples). Case C keeps its Clopper-Pearson interval.
Check: 50 detected and 50 undetected commits drawn at random are read against the definition, and precision and misses are reported.
Interpretation fixed in advance: overlap of intervals means that Case C cannot be told apart from ordinary practice. A lower rate in Case C is an association, not an effect of C2PF.

## Study C. Real demand (RQ3)
Data: Huawei Private 2023, requests per minute, 200 functions, 235 days (SoCC 2023, 10.1145/3620678.3624783).
For each function and planning origin t in {0, 28, 56, 84, 112} days: estimate = largest hourly mean request rate in days [t, t+28); true demand = the same statistic in days [t+90, t+118), after the 90-day review of Cases A and B. Kept when both windows have data on at least 20 days and the estimate is at least 1 request per minute. r = true / estimate.
- C1: estimates log-uniform as in PROTOCOL.md, true load = estimate x r, r drawn with functions equally weighted.
- C2: the trace's own estimates, scaled so that their median falls at the geometric middle of the range from 1 to 16 nodes; estimates outside the range are dropped.
Strategies direct, class and headroom of equal cost. 95% intervals by cluster bootstrap over functions (2,000 resamples, headroom recalibrated on the full sample only).

## Study D. Combined assumptions (RQ3)
Full factorial: arrivals (Poisson; renewal with lognormal gaps, squared coefficient of variation 4) x service time C2 {0.25, 1 (exponential), 4} x loads {small frequent, log-uniform, large frequent} x headroom limit {none, 16 nodes} x g x sigma grid = 324 scenarios, S = 100 ms. Report: scenarios in which headroom of equal cost has fewer revisions, those in which classes have, and the range.

## Amendment 1 (2026-12-24, before any rate was computed)
Study B: a timing test on the first 60 repositories showed that about 2% meet the inclusion rule. The number cloned goes from 2,000 to 8,000, same order and same rules. Only the counts of inclusion were seen.

## Amendment 2 (2026-12-24, before any trace value was read)
Study C: the Huawei file could not be downloaded (download quota of its host, two attempts). It is replaced by the Google cluster trace 2011-2 (gs://clusterdata-2011-2, task_usage, 29 days; Reiss et al., SoCC 2012, 10.1145/2391229.2391236).
Unit: job. CPU of a job = sum over its tasks of the mean CPU usage rate, averaged over each hour. Estimate = largest hourly value on trace day 0; true demand = the same on day 28, the same weekday four weeks later. Kept when the job has usage in at least 20 of the 24 hours of both days and the estimate is above 0. r = true / estimate. C1, C2, strategies and intervals as above, with jobs in place of functions.
Consequences to state in the paper: CPU use stands for load, the horizon is four weeks and not 90 days, the trace is from 2011 and comes from internal jobs of one company.

## Amendment 3 (2026-12-24, after the validation sample of Study B was read, before any rate was computed)
Study B: the sample showed the same commit in several repositories, because the frame contains copies of other repositories. Each commit hash is now counted once, in the first repository of the random order, and a repository enters only if at least 20 commits remain. The estimate without this correction is also kept in the results.
Result of the check: 49 of 50 detected commits meet the definition (the exception is a reported memory figure in a different unit) and none of 50 undetected commits does. The reading was done by the AI model that wrote the scripts, not by a person.
