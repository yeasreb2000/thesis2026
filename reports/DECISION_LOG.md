# Experiment decision log

## Decisions made before outer-test interpretation

1. Treat next-Control selection as the primary contribution and end-to-end detection as secondary.
2. Use Date order as primary and UDI order as sensitivity.
3. Split complete Systems, not individual rows, into five outer folds.
4. Reserve grouped validation Systems inside each outer training partition.
5. Exclude the first inspection of each System from controlled outcomes and use Control A as the common warm-up.
6. Map HDF to A, PWF to B, and OSF/TWF to C. Give Random Failures no required package.
7. Use a fixed random-forest scheduler and detector as primary models. Do not tune them against outer-test results.
8. Select alarm thresholds from validation normals at 0.5%, 1%, 2% and 5% budgets, with 1% primary.
9. Compare with current-only, fixed, round-robin, random, staleness and equal-frequency schedules. Retain an oracle only as a non-deployable diagnostic reference.
10. Use pooled out-of-fold results and complete-System bootstrap uncertainty.

## Corrections to the supplied draft

- Numerical values in the 20 supplied steps were treated as provisional, not copied as results.
- The independent run obtained 213/323 relevant-package selections (65.94%), not the provisional 225/323 (69.66%).
- All-failure outcomes use 342 failures in Date order. Package coverage uses the 323 HDF/PWF/OSF/TWF rows with a designated Control.
- Accuracy and ROC-AUC are not primary because 96.5% of scored rows are normal. Average Precision, failure recall, precision, F1 and FPR are reported instead.
- Three tied within-System timestamps are resolved by UDI, flagged and removed in a sensitivity check.
- Detector probabilities are stored to 12 decimal places. This removed 10^-16 parallel floating-point variation at threshold boundaries without changing model choices or reported precision.

## Post-run reporting decisions

- Keep the primary package-selection claim because its paired uncertainty intervals exclude zero against all listed non-adaptive and current-only comparators.
- Do not claim statistically conclusive recall superiority over Fixed C because the 95% interval crosses zero.
- Highlight zero TWF recall rather than hiding it inside the aggregate result.
- Report the higher test FPR of the history policy alongside its recall gain.
- Report bootstrap AP intervals for deterministic policies. For stochastic policies, report the distribution across 30 prespecified seeds.

## Reproduction status

The first and second complete runs agreed exactly on the primary 1% results, all package choices, failure detections and Average Precision. Some secondary random-forest thresholds differed at 1–2×10^-16 because parallel probability accumulation changed the final floating bit. Seven false alarms at secondary budgets landed on those boundaries. Rounding stored probabilities to 12 decimals eliminated that irrelevant platform ambiguity for the final run.
