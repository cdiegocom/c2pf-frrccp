# Sixth protocol (C2PF, CIbSE 2027) - check of the public baseline by three models, fixed on 2026-12-24 before any answer

Status: exploratory, not registered externally. It replaces nothing: PROTOCOL4 (human coders) stays valid if it is run.
Material: the 100 commits of PROTOCOL4 (50 detected, 50 not detected by the script), in four batches of 25, one order for all models (seed 3001), same instructions as the human kit, in English.
Coders: three models from three vendors other than the one whose model wrote the script. New session per batch, no web, no memory. Name, version and date are recorded. Answers enter as given; a missing or malformed line counts as missing and is reported.
Measures: Fleiss' kappa of the three on question 1; Cohen's kappa of each model with the script; majority answer (two of three) against the script; precision, recall and corrected proportion of sizing commits by the weights of the strata, with the bootstrap of PROTOCOL4. "Unclear" is a category in the kappas and is left out of the corrected proportion.
Reading fixed in advance: if Fleiss' kappa is below 0.6, the models are not used as evidence and the paper says so. Otherwise the corrected proportion is reported beside the current one, whatever it is.
Limit: models can share errors, so agreement among them is not a substitute for human coding, and the paper calls it a check by models.

## Amendment 1 (2026-12-24, before any answer)
The composition of the material was described wrongly above. The 100 commits of PROTOCOL4 are 35 detected by the script (D), 55 not detected that touch a line with a size word (W) and 10 others (N), and the corrected proportion uses these three strata. The 50 and 50 belong to an earlier sample, read by the AI model. The analysis is in analyze_models.py, written and tested on invented answers before any real answer.

## Amendment 2 (2026-12-24, before any answer)
To make the check feasible for one person, each model receives the 100 commits in one zip of ten files and answers in a single conversation, instead of four new ones. Each model has its own order (seeds 3001, 3002 and 3003). For every "yes" the model also copies the old and the new value, and the script checks that both are in the commit. If more than 10% of a model's quoted values are not in the commit, that model is reported as unreliable and left out, and with fewer than three models no majority is computed.

## Amendment 3 (2026-12-24, after the answers of three models and before any answer of a fourth)
Model 1 (Grok 4.5) is left out by the rule of amendment 2. In 4 of its 21 "yes" answers a quoted value is not in the commit (19%), and in 9 of the 21 the quoted exchange does not appear in the changed lines. All 9 are in the part from the sixth file on, where the codes also stop following the files, one commit is repeated and one is missing. Up to the fifth file the answers pass every check. The last 70 commits had been requested in a single reply, at the suggestion of the AI model that assists the author, and this may have contributed. Models 2 and 3 were complete and passed the checks.
A model of a fourth vendor replaces it and classifies the 100 commits from the start (seed 3004), one file per reply. It also copies the path of the last file of each commit, as evidence of reading. If more than 10% of its paths or of its quoted values are wrong, it is left out as well, no other model is tried, and the paper reports models 2 and 3 without a majority. The answers of models 2 and 3 were known when this was written. The exclusion and the replacement are reported in the paper.

## Amendment 4 (2026-12-24, before any answer of the fourth model)
At the author's request, the fourth model does the ten files in one reply instead of one file per reply. It may mark a commit as NOT READ, which counts as missing. The checks and the exclusion rule of amendment 3 do not change. In addition, a model with more than 10 commits missing is left out.

## Amendment 5 (2026-12-24, after the fourth model reported which commits it could not receive, and before its answers were seen by the author's assistant)
The chat of the fourth model cut the attachments. It received the first two files and the first commit of the third, saw the second commit (P081) cut, and declared that it had not received the rest. The answers to the 21 commits received in full are kept. The other 79, from P081 on, are sent again in the same order, in eight parts of up to about 60,000 characters, one new conversation for each part, with the same instructions at the top and a mark at the end that shows whether the part arrived whole. The checks and the exclusion rule do not change.

## Amendment 6 (2026-12-24, before the answers of the fourth model were seen by the author's assistant)
The parts of amendment 5 were attached together and the chat cut them again, inside P060. The answers to the commits before P060 are kept. The 58 commits from P060 on are sent in four files (A to D, up to about 82,000 characters), one file for each new conversation. Nothing else changes.

## Amendment 7 (2026-12-24, before the answers of the fourth model were seen by the author's assistant)
At the author's request, the 100 commits are given again in seven files, in the same order, one file for each new conversation, with the rules for the answer inside each file. Files 1 to 3 hold the 42 commits already read and files 4 to 7 the other 58. If files 1 to 3 are run again, the new answers are used and the earlier ones are not. Nothing else changes.

## Note (2026-12-24)
In the answer to file 3 the fourth model called itself "Claude Opus 4.5". In files 1 and 2 it had called itself DeepSeek V3.2. The author, who runs the conversations, confirmed that file 3 was run in DeepSeek, with the same model as the first two. The answer is kept, and the wrong name is reported here because it cannot be verified from the text alone.

## Clarification (2026-12-24, after five of the seven files of the fourth model)
The exclusion rule of amendment 2 is applied as written: a "yes" fails when a quoted value is not anywhere in the commit. After five files the fourth model has 1 failure in 31 (P007), and model 1 had 4 in 21. A stricter reading also requires the old value in a removed line and the new one in an added line, as an exchange. By it the fourth model has 3 in 31 (P071, P007 and P050) and model 1 had 9 in 21. The stricter count does not decide the exclusion. Both counts are reported in the package whatever they are.

## Note on the version (2026-12-24, after all answers)
The author, who ran the conversations, confirmed that the fourth model is DeepSeek-V3.2. In its answers it called itself DeepSeek V3.2, v4-pro and, once, Claude Opus 4.5. A model's statement about its own name is not evidence of its version, so the name reported in the paper is the one given by the author. No answer, rule or count changed.
