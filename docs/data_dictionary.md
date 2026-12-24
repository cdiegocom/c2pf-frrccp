# Data dictionary

## data/industrial/thesis.json
Aggregates published in the thesis. `A` and `B`: planned and in use, 90 days after go-live (`cpu` in vCPU, `ram` and `sto` in GB, `comp` and `db` in USD per month by the provider's calculator, not used in the paper). `C`: one row per type of resource, with provisionings, commits, sizing changes, architectural changes (two editions of the thesis) and whether the type carries a class.

## data/services
`objectives_DG.csv`: one row per service of cases D to G, with codes in place of names. `request`: strictest target for successful requests, in percent. `asynchronous`: the same for asynchronous events. `n_*`: number of objectives by type. The RLO of a service is `request`, and that of a product is the largest `request` of its services.
`design_DG.json`: attributes read from the infrastructure templates and compared with the class.

## data/public
`iac_commits.csv`: `repository`, `commit`, `time` (Unix), `sized_file` (1 when a changed file declares a resource with a size), `sizing_change` (what the script detected, empty when nothing). Copies are still here and are removed by the scripts.
`iac_flow.json`: repositories left at each step.
`human_strata.json`: strata of the undetected commits and the 100 sampled commits. D: detected. W: not detected, with a size word in a changed line. N: the others.
`census.json`, `census_candidates.csv`: PROTOCOL9, candidates found by `census.py`.
`census_reading.csv`: `stratum`, `repository`, `commit`, `block` (enclosing block), `attribute`, `old`, `new`, `reading` (size, no, unclear). First reading, by an AI model. The rules are in `src/census_reading.py`.
`census_corrections.csv`: second reading of the positive ones (PROTOCOL9, amendment 3). `*` stands for any value.
The files keep the name "census" of the protocol. They cover the candidates of the complementary detector, and not all the undetected commits.

## data/trace/trace_jobs.csv
`day` (0 or 28), `job`, `hours` with activity, `peak` hourly CPU use in the normalized units of the trace.

## data/model-check
`answers/`: answers as received. `modelo-1`: Grok 4.5 (excluded). `modelo-2`: GPT-6.2. `modelo-3`: Gemini 3 Flash Preview. `modelo-4`: DeepSeek-V3.2. In one file the fourth model calls itself by another name; see the notes of PROTOCOL6.
`model_answers.csv`: the same answers in one table. `literal`: both quoted values are in the commit. `exchange`: the old value is in a removed line and the new one in an added line. `path`: the path quoted is that of the last file.

## data/candidates-for-models
For each of three models, six files with the instructions and the 589 candidates (PROTOCOL12). `answers/` has, for each file, the answer as received (`parte-*.txt`) and the record of each request (`record-*.json`: time, model, parameters, provider, tokens, answer). The identifiers of the author's account at the service were taken out.
`results/reference/models_589.json`: agreement and counts, written by `analyze_589.py`.

## results/audit
`audit_589.csv`, one line per candidate commit: `id` (Q001 to Q589), `stratum`, `repository`, `commit`, `url`, `changes` (number of value changes read), `decision` (size, no, unclear), and the change that decided (`block`, `attribute`, `old`, `new`) with its `reason`.
`audit_589_changes.csv`, one line per value change: `first_reading`, `reading` after the corrections, `reason`. A commit is a sizing change when at least one of its changes is, and unclear when none is but at least one is unclear.

## results/reference/benchmark_cases.json
The 320 controlled changes: `operator`, `label` by construction, `old` and `new` text, `first` (first detector), `complementary`, `combined`.

## models/sizing_classes.csv
Ten characteristics by five layers, and the value of each class.
