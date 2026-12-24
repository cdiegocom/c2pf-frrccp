# Twelfth protocol (C2PF, CIbSE 2027) - three models classify the 589 candidates, fixed on 2026-12-24 before any answer

Status: exploratory, not registered externally, NOT RUN when this was written. It needs accounts of the author.
Material: the 589 commits of PROTOCOL9, each with all the changes that were read (enclosing block, attribute, old and new value), without the reading or the reasons of the AI model that assists the author, without the answer of the first detector and without the name of the repository.
Coders: the three models of PROTOCOL6 (GPT-6.2, Gemini 3 Flash Preview, DeepSeek-V3.2), or later versions if these are no longer offered, with the name and the date recorded. One new conversation for each of six files. Web and memory off. Each model has its own order (seeds 5001, 5002, 5003). No model sees the answers of another.
Definition given to the models: that of PROTOCOL9, word for word in the files.
Answer for each commit: positive, negative or unclear, the new value that decided, and a reason of a few words.
Checks: a missing or malformed line counts as missing. A "positive" whose value is not among the new values of that commit is a failed quote. A model with more than 5% missing or more than 10% of failed quotes is reported and left out of the comparisons below, and no other model replaces it.
Measures: raw agreement and Fleiss' kappa with a bootstrap over commits (10,000 resamples, seed 20261229), positives by all three, by at least two and by at least one, the public proportion in each case with the 821 of the first detector, and Cohen's kappa of the majority with the reading of PROTOCOL9. Disagreements are kept in the package.
Reading fixed in advance: agreement measures consistency and not correctness. The paper reports the three proportions whatever they are. If the majority leads to a proportion outside the interval of the current one (2.4-3.1%), the majority becomes the main value.

## Amendment 1 (2026-12-24, before any answer)
Access changes from chat applications to an API, through OpenRouter, run by the author on his computer with run_589.py. Reason: fewer manual steps, and a record of model, provider, date, parameters and raw answer, which the applications do not show.
Models as named there: openai/gpt-6.2-sol, google/gemini-3-flash-preview, deepseek/deepseek-v3.2. The name GPT-6.2 of PROTOCOL6 did not say which variant answered, so the first may not be the same model. DeepSeek is served by third parties, and only copies with 8-bit weights are accepted.
Parameters: reasoning with medium effort (DeepSeek: on), at most 32,000 tokens for each answer, seed 20261224, temperature not set, no web and no other tool.
One request for each of the 18 files, with no earlier messages. When lines are missing, the word "continue" is sent in the same conversation, at most twice. A request is repeated only when the connection or the service fails. When an answer is received, it is never replaced because of its content. All requests and answers are kept in respostas/.
The rest of the protocol does not change.

## Result (2026-12-24)
Run by the author on the same day, 18 files, all answered in the first turn. No line is missing and no quoted value is absent from its commit, so no model is left out. Five requests to the third model were refused by the service for excess of requests (429) and sent again, before any answer. Models recorded by the service: openai/gpt-6.2-sol (OpenAI), google/gemini-3-flash-preview (Google), deepseek/deepseek-v3.2 (served by Featherless).
Raw agreement 88.8%, Fleiss' kappa 0.853 (0.819 to 0.884). Positive by all three 292, by at least two 315, by at least one 349, against 305 in the reading of PROTOCOL9. Public proportion: 2.72%, 2.77% and 2.86%. The proportion of the majority is inside the interval of the current one, so by the rule fixed in advance the current value stays as the main one.
The majority marks 25 commits that the reading does not (15 read as something else and 10 unclear) and leaves out 15 that the reading marks. They are cases at the limit of the definition: capacity that goes to or from zero, values replaced by null, limits of a scaling policy, the same quantity written in another way. The reading was not changed after the answers were seen.
In some files the third model called itself by the name of a model of another vendor. The name reported is the one recorded by the service.
