# How public commits were classified

## What counts as a sizing change
A commit that replaces the value of an instance type, processor, memory, storage or number of instances, nodes, tasks or replicas of a compute or database resource. Scaling limits count. Switching a whole resource on or off (its count from 0 to 1 or back) does not, nor do subnets, addresses, alarms, retries, versions, or settings of an application. The change is "unclear" when block and attribute do not tell.

## What entered
| Step | Rule | Left |
|---|---|---|
| Frame | TerraDS repositories that declare an AWS resource with a size, up to 50 MB | 17,463 |
| Draw | at random, seed 20261224 | 8,000 |
| Available | could still be cloned | 7,407 |
| Eligible | at least 20 commits modifying existing infrastructure definitions in the year that starts with the first sized resource, whether or not these commits change sizes | 991 |
| Copies | commits repeated in copies of a repository counted once | 710 repositories, 40,965 commits |

Merge commits, and commits that only add or delete files, are not in the count.

## The two detectors
1. First detector, `src/mine.py`: a changed line replaces the literal value of an attribute with a size name. 821 commits.
2. Complementary detector, applied to the 40,144 commits left: `src/census.py` lists those that replace a literal value under the same attribute, and `src/census_context.py` pairs the values by enclosing block and drops attributes that plainly mean something else (the lists are in the scripts). 589 commits remain as candidates.

The AI model that assisted the author classified the candidates by pair of block and attribute, written as ordered rules in `src/census_reading.py`. While a reason was written for each commit, wrong readings were found, so all the changes read as sizes were read again one by one, and ten corrections entered `data/public/census_corrections.csv`. Result: 305 sizing changes (317 before the corrections), 17 unclear (13 before), 267 others.

## What is known about the errors
- There is no independent human reference, so neither precision nor recall is known for the 40,965 commits. The combined detection rate describes the output of this procedure. It is not a lower limit, since false positives are possible.
- Three models of other vendors coded a sample of 100 commits (PROTOCOL6). Their agreement measures consistency, and they may share biases.
- The same three vendors' models classified the 589 candidates through an API (PROTOCOL12), without the reading above. They agree in 89% of the cases (Fleiss' kappa of 0.85). All three mark 292, a majority 315 and at least one 349. By a rule fixed before the answers, the reading stays as the main count. The disagreements are in `results/audit/audit_589.csv` and in the answers, by the same code.
- A random sample of 60 of the 267 candidates read as something else was read again (seed 20261230). None was clearly wrong, and five are at the limit of the definition: throughput of a disk or file system (Q007, Q075), memory replaced by null (Q160) and limits of pods or of a streaming service (Q488, Q520).
- In 320 controlled changes (PROTOCOL11, part B), the first detector had precision of 90% and recall of 58%, and the two together 81% and 81%. The mix of cases is not that of real code, and its author is the model that wrote the detectors.
- Neither detector finds a renamed variable with a new value, a conditional expression or an object written in one line. The first takes blocks in another order for a change. The rules of the second take numbers of subnets and settings of applications for sizes when the name is not in their lists.
- Sensitivity (PROTOCOL11, part A) is in `results/reference/studies7.json`.

## Models
| Use | Model | Access | Parameters |
|---|---|---|---|
| classification of the candidates, controlled changes | Claude Opus 5.6 | chat application | not exposed |
| sample of 100 commits | GPT-6.2, Gemini 3 Flash Preview, DeepSeek-V3.2; Grok 4.5 excluded by a rule fixed before | as the author recorded in PROTOCOL6 | not recorded |
| 589 candidates | openai/gpt-6.2-sol, google/gemini-3-flash-preview, deepseek/deepseek-v3.2 | API, through OpenRouter | in each `record-*.json` |

Prompts and answers of the sample are in `data/model-check/`.
