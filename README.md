# From Reliability Requirements to Cloud Capacity Plans: replication package

Data, protocols, code and results of "From Reliability Requirements to Cloud Capacity Plans: An Empirical and Analytical Study of Architecture-Aware Sizing", by Carlos Diego Cavalcanti Pereira. The version is the one prepared for submission to CIbSE 2027.

Repository: https://github.com/cdiegocom/c2pf-frrccp. The tag `cibse2027-1` marks the version that goes with the submission.

## Install
Python 3.13, gcc and git. Linux or macOS.
```
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

## Check
```
python -W ignore -m unittest discover -s tests        # seconds: rules, equations, key values of the paper, protocol hashes
python scripts/run.py --quick               # reruns all but three slow scripts and compares with the reference
python scripts/run.py --full                # reruns everything that needs no network
python scripts/manifest.py                  # checks the files against MANIFEST.sha256
```
`run.py` writes to `results/regenerated/`, never to the reference, and leaves a log there with versions, times and differences. Numbers are compared with a relative tolerance of 1e-9, and the tables of the paper as text. Observed times are in `docs/reproduction_log.txt`.

## Where things are
| Folder | Content |
|---|---|
| `src/` | extraction, sampling, detection of changes, simulations, statistics, tables and figure |
| `scripts/` | `run.py`, `manifest.py` |
| `data/` | inputs that can be shared; see `docs/data_dictionary.md` |
| `protocols/` | twelve protocols with their amendments and the history of hashes |
| `models/` | the 150 values of the sizing classes, and the rules and equations as implemented |
| `paper/` | numbers, tables and figure used in the paper; its text is not here |
| `results/reference/` | results used in the paper |
| `results/audit/` | the decision and the reason for each of the 589 candidate commits |
| `docs/` | sources, traceability of each table, figure and number, restrictions |

To see how any of the 589 candidates was decided, open its line in `results/audit/audit_589.csv`, which has the link to the commit, the change that decided and the reason. The definition of a sizing change, the inclusion criteria and the errors of the procedure are in `docs/classification.md`.

Start with `docs/traceability.md` to go from a table or a research question to its script and data.

## What was not done
The human coding of PROTOCOL4 was not executed, and is retained for transparency and future validation. `analyze_human.py` was tested only on made-up answers, which are not here. The answers in `data/model-check/` and `data/candidates-for-models/answers/` and the decisions in `results/audit/` come from AI models.

## AI use
This statement follows the one in the paper. Under the direction of the author, Claude Opus 5.6 (Anthropic) gave support in:
- the mathematical refinement of the model;
- the design of the analytical study and of the public baseline, and the preparation of their protocols;
- the writing of the scripts, the compilation of the results, the checking of the numbers and the production of the figures;
- the extraction and sorting of the targets of Cases D to G;
- the classification of the 589 candidate commits and the writing of the controlled changes.

Models of other vendors, run by the author, were used as a check. GPT-6.2, Gemini 3 Flash Preview and DeepSeek-V3.2 coded the sample of 100 commits, and Grok 4.5 was excluded by a rule fixed before any answer. GPT-6.2 Sol, Gemini 3 Flash Preview and DeepSeek-V3.2 classified the 589 candidates (PROTOCOL12). No answer of a model is a human reference.

The author coded the commits of Case C and is responsible for the content. The support of AI in the text of the paper is declared in the paper.

## License
MIT, see `LICENSE`. The data that come from TerraDS, public GitHub repositories and the Google trace keep the terms of their sources.

## Cite
See `CITATION.cff`.
