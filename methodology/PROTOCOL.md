# Frozen experimental protocol

## Scope

This study evaluates a simulated next-inspection decision policy on the synthetic paired AI4I 2020 and AI4I-PMDI benchmark. It does not claim validation on a real longitudinal factory process.

## Research questions

1. Does a history-aware scheduler improve rule-based relevant-package coverage on unseen Systems compared with a current-only scheduler and fixed, cyclic, random and staleness policies?
2. At thresholds selected for fixed validation false-alarm budgets, does adaptive package selection improve failure detection?
3. How stable are the results across detector families, acquisition order, failure mode, stochastic seeds and System-level resampling?

The primary contribution is next-Control selection. End-to-end failure detection is a secondary outcome.

## Data and labels

- Pair the two CSVs one-to-one by UDI and verify Product ID, Type and every observed PMDI value.
- Obtain complete readings from AI4I 2020. Obtain System, Date and Diagnostic from AI4I-PMDI.
- Retain published PMDI Control only for auditing. It is forbidden from all model inputs.
- Label every non-`No failure` Diagnostic as an all-failure positive.
- Map HDF to A, PWF to B, and OSF/TWF to C for rule-based package coverage. Random Failures have no designated package.

## Acquisition orders

- Primary order is System, parsed Date and UDI tie-breaker.
- UDI order is a prespecified sensitivity analysis.
- Three within-System transitions have tied timestamps. The primary analysis resolves these ties by UDI, flags the affected outcomes and reports a sensitivity check with those three outcomes removed. This avoids silently treating an arbitrary tie-break as known chronology.
- The first inspection of each System uses common warm-up Control A. It initializes history and is excluded from policy-controlled outcome denominators.

## Splitting and preprocessing

- Use five outer `StratifiedGroupKFold` splits with System as group, all-failure status as the stratification label, shuffle enabled and seed 2026.
- Inside each outer training partition, reserve the first of four grouped stratified splits for validation using seed `3000 + outer_fold`.
- Fit medians, scalers, detectors and schedulers using training Systems only.
- Use training medians as placeholders and include explicit missingness indicators.
- Save every System assignment and assert partition disjointness.

## Views and histories

- A observes Air, Process and Speed.
- B observes Speed and Torque.
- C observes Torque and Wear.
- A current view contains five value slots, five missing indicators, three Type indicators and three selected-Control indicators.
- History adds the last strictly earlier observed value, unseen indicator and log-transformed inspection age for every sensor.
- Five label-independent uniform training schedules use seeds 7000 through 7004. The action assigned to a UDI is held constant across the Date and UDI order analyses.

## Prespecified models

- Primary scheduler is a 200-tree random forest with minimum leaf size 3, square-root feature sampling, balanced-subsample weights and seed 7070.
- Current-only ablation uses the same model family and hyperparameters with the 15 history features removed.
- XGBoost scheduler is a sensitivity model and cannot replace the primary model based on outer-test performance.
- Primary detector is a 300-tree random forest with minimum leaf size 2, square-root feature sampling, balanced-subsample weights and seed 2026.
- Logistic regression, depth-limited decision tree and XGBoost are sensitivity detectors with fixed settings. Outer-test outcomes cannot be used for model or hyperparameter selection.

## Policies

- History-aware dynamic
- Current-only dynamic
- Fixed A, B and C
- Round-robin B, C, A after warm-up
- Uniform random with 30 seeds
- Staleness-based
- Frequency-matched random with 30 seeds, shuffled within each System while preserving that System's exact A/B/C counts
- Global frequency-matched shuffle as supplemental analysis
- Oracle package reference, identified as non-deployable

## Thresholds and outcomes

- Select fold-, policy-, seed- and detector-specific thresholds using validation normals only.
- Prespecified FPR budgets are 0.5%, 1%, 2% and 5%. The 1% setting is primary.
- Respect score ties and select a threshold producing no more than `floor(budget × validation_normals)` validation false alarms.
- Apply each threshold unchanged to its outer test partition.

Primary outcome

- Rule-based relevant-package coverage among scored HDF, PWF, OSF and TWF rows.

Key secondary outcomes

- Deterministic-failure recall
- All-failure TP, FP, TN, FN, recall, precision and F1
- False-positive rate and false alarms per 100 normal inspections
- Average Precision and precision-recall curve using all failure labels
- Mean sensors per scored inspection and A/B/C action counts
- Failure-mode-specific coverage and recall

Accuracy and ROC-AUC are supplementary because positives are rare. Average Precision is kept distinct from trapezoidal PR-AUC.

## Aggregation and uncertainty

- Primary point estimates are pooled out-of-fold counts.
- Fold means and fold standard deviations are supporting diagnostics.
- Resample complete Systems with replacement, using identical bootstrap draws for paired policies.
- Use 20,000 System bootstrap draws for coverage, recall and FPR differences and 3,000 for Average Precision.
- Average stochastic-policy results across 30 seeds inside each System bootstrap draw.
- Treat record-level exact tests as supplementary because records within a System are dependent.

## Claim boundary

The defensible claim concerns package selection and failure detection within this synthetic benchmark. The required-package mapping comes from synthetic failure rules and is not independent evidence of real-world sensor causality. All supplied numerical results remain provisional until reproduced by this repository and passed by the verification program.
