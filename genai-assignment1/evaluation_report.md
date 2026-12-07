# Evaluation of LLM Conflict Identification

The six outputs in `llm_results.json` were compared with the gold labels in
`gold labels/`. Conflict-type accuracy and claim accuracy are assessed
separately. Explanation quality is a manual score from 1 (wrong) to 5 (as good
as the reference explanation).

| Pair | Prompt strategy | Conflict type | Conflicting claim | Explanation quality | Notes |
|---|---|---|---|---:|---|
| Minimum wage | Direct | Correct | Accurate | 4/5 | Captures the positive survey result versus the negative payroll estimate and identifies the data-source issue. |
| Minimum wage | Structured | Correct | Partly accurate | 3/5 | Gets the opposing directions, but attributes the 17.6% estimate to Paper A rather than Paper B’s reanalysis of comparable survey data. “Measurement error” is asserted without support, and the explanation omits that reanalysis. |
| Mammography | Direct | Correct | Accurate | 4/5 | Identifies the mortality-benefit disagreement and relevant population and study differences. The proposed reasons for the divergence are plausible but not demonstrated by the abstracts. |
| Mammography | Structured | Correct | Accurate | 4/5 | Captures the opposite mortality conclusions and differing trial populations. “Higher overdiagnosis” compares estimates from different studies and methods, and the explanation could better note the Canadian control group’s physical-exam/usual-care comparator. |
| Hormone therapy | Direct | Correct | Partly accurate | 4/5 | The explanation contrasts the observational association with the WHI trial result, but the claim field states only the observational finding and does not explicitly give the opposing claim. |
| Hormone therapy | Structured | Correct | Mostly accurate | 3/5 | Identifies the design contrast, but broadens the specific coronary heart disease finding to cardiovascular disease generally and says “same therapy” without qualifying the specific WHI regimen. It also presents healthy-user bias as a likely explanation without evidence in the abstracts. |

## Summary

All six responses assigned the gold-label conflict type correctly. The direct
strategy had a mean explanation score of **4.0/5**, compared with **3.3/5** for
the structured strategy. Direct prompting performed slightly better on these
three pairs, mainly because the structured answers sometimes introduced
unsupported explanations or broadened the scope of the papers' claims. Both
strategies identified the central disagreement in most cases; the main claim
issues were the minimum-wage estimate attribution and the incomplete claim
field for the direct hormone-therapy response. These small-sample scores are
descriptive, not evidence that one prompting strategy is generally superior.
