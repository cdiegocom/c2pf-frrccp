# External sources

| Source | Version | Use | How to obtain it again |
|---|---|---|---|
| TerraDS | https://zenodo.org/records/14217386, `TerraDS.sqlite` | frame of public repositories | download the file, then `python src/mine.py TerraDS.sqlite workdir` |
| Public GitHub repositories | as cloned on 2026-12-24 | commits of the public baseline | cloned by `mine.py`, `sample_human.py`, `census.py` and `census_context.py` |
| Google cluster trace 2011-2 | https://storage.googleapis.com/clusterdata-2011-2/task_usage | ratio of peak use between days 0 and 28 | `sh src/trace_extract.sh out.csv`, about 3 GB |
| Doctoral thesis | https://doi.org/10.2139/ssrn.5754002 | sizing classes (table 4) and industrial cases (chapters 5 and 6) | document |

## Filters of the public baseline
Repositories that declare one of nine AWS resource types with a size and have up to 50 MB: 17,463. Drawn with seed 20261224: 8,000. Available: 7,407. With 20 or more modifying commits in the year that starts with the first sized resource: 991. After commits repeated in copies are counted once: 710 repositories and 40,965 commits.

## Seeds
20261224: draw of repositories, all simulations and the bootstrap over repositories. 20261225: sample of 100 commits, and the intervals of the proportion of PROTOCOL6. 20261226: bootstrap of Fleiss' kappa. 20261228: controlled changes. 5001 to 5003: order of the candidates for each model in PROTOCOL12. 20261229: bootstrap of PROTOCOL12. 987: independent check of PROTOCOL7. 3001 to 3004: order of the commits for each model.

Repositories may disappear or change, so a new extraction may differ from the files in `data/public/`.
