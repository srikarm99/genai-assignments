# Evaluation of LLM Conflict Identification

The six saved outputs were compared with the gold labels in `gold labels/`.
Conflict-type accuracy and conflicting-claim accuracy are assessed separately.
Explanation quality is scored manually from 1 (wrong) to 5 (as good as the
reference explanation).

| Pair | Prompt strategy | Conflict type | Conflicting claim | Explanation quality | Notes |
|---|---|---|---|---:|---|
| Minimum wage | Direct | Incorrect | Accurate | 4/5 | Identifies the opposing employment estimates and distinguishes the survey from payroll data. The gold label classifies the disagreement as methodological because the data sources and samples differ. |
| Minimum wage | Structured | Correct | Accurate | 4/5 | Captures the opposing estimates and the survey-versus-payroll distinction. It could better preserve the nuance that the papers disagree on the estimated effect, but are not a clean replication using identical observations. |
| Mammography | Direct | Incorrect | Accurate | 3/5 | Identifies the mortality-benefit disagreement, but labels it a direct contradiction and omits the different trial settings, populations, and comparators that motivate the gold scope-mismatch label. |
| Mammography | Structured | Incorrect | Accurate | 3/5 | States the opposing mortality findings accurately, but treats them as a direct contradiction rather than explaining the differences in age range and trial context. |
| Hormone therapy | Direct | Incorrect | Partly accurate | 3/5 | Correctly contrasts the protective observational estimate with the adverse trial estimate, but the claim field gives only the observational claim. The explanation also does not clearly distinguish observational association from randomized evidence. |
| Hormone therapy | Structured | Incorrect | Accurate | 3/5 | Includes both directions of the finding, but categorizes the conflict as contradictory results rather than the gold label's methodological disagreement between observational and randomized studies. |

## Summary

The model matched the gold conflict type in **1 of 6** outputs and identified
the central point of disagreement accurately in **5 of 6** outputs (with one
partly accurate claim). Mean explanation quality was **3.3/5** for both direct
and structured prompting. Structured prompting made the direct-versus-
methodological distinction correctly for the minimum-wage pair, but did not
reliably apply that distinction to the mammography or hormone-therapy pairs.
Overall, the main weakness was selecting the best conflict category, not
recognizing the papers' opposing findings.
