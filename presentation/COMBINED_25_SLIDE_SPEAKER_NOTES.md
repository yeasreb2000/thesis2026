# Simple Speaker Notes — Combined 25-Slide Presentation

Use these notes as a guide and speak naturally.

## Slide 1 — Thesis title and agenda

Good morning. My thesis studies how to choose the next sensor package when every sensor cannot be measured at every inspection. I will explain the problem, method, verified results and limits.

## Slide 2 — Abstract

In one minute, the problem is missing sensor information. My method uses recent machine history to choose Control A, B or C. The main result is 65.94 percent useful-package coverage. This is a synthetic benchmark result, not a factory claim.

## Slide 3 — Introduction

Predictive maintenance normally asks whether a machine may fail. This thesis adds another question: what should be measured next when only a partial package can be collected?

## Slide 4 — Background and motivation

Reactive maintenance waits for failure, preventive maintenance follows a schedule, and predictive maintenance uses condition data. My motivation is that useful prediction also needs useful measurements.

## Slide 5 — Problem statement

The problem has four parts: only one Control is observed, each Control hides sensors, fixed schedules ignore recent condition, and careless row splitting can leak machine information. The research question joins these parts in one testable problem.

## Slide 6 — Study scope and significance

The study is limited to two synthetic datasets, three Controls and grouped evaluation. It matters because it connects machine learning with the decision about what data to collect next.

## Slide 7 — Research objectives

There are two objectives. First, build a leakage-free history policy. Second, test it using coverage, detection, false alarms, cost and robustness.

## Slide 8 — Research questions

RQ1 asks whether scheduling improves. RQ2 asks whether end-to-end failure detection improves. RQ3 checks whether the result remains stable under important changes.

## Slide 9 — Literature review

The literature gives five lessons: the base AI4I data, the PMDI extension, the closest history study, limits of imputation and the need for grouped precision-recall evaluation.

## Slide 10 — Research gap

The closest work used history for failure detection and suggested history-aware next-Control selection as future work. It did not implement and test that decision. This thesis fills that narrow gap.

## Slide 11 — Contribution and novelty

The main contribution is not a new general classifier. It is a tested next-Control decision. Fair frequency matching and grouped validation make the claim more defensible.

## Slide 12 — Proposed methodology

The methodology has six stages: audit, group split, prepare partial views, choose a Control, detect failure and compare verified results. Test Systems are never used for fitting or threshold selection.

## Slide 13 — Dataset description

AI4I 2020 provides complete measurements and labels. AI4I-PMDI provides Systems, dates and partial Controls. The UDI pairing audit found no mismatch in the observed cells.

## Slide 14 — Partial sensor packages

Control A measures temperature and speed, B measures speed and torque, and C measures torque and tool wear. No Control contains every sensor, so package timing matters.

## Slide 15 — Data preprocessing

Preprocessing pairs the rows, orders each System, builds useful-Control labels, hides unavailable sensors and fills missing values using training-only medians. The scheduler never sees the next label.

## Slide 16 — Experimental setup

Five grouped folds keep complete Systems separate. Training fits the models, validation chooses alarm thresholds, and test Systems provide final results. The main false-alarm budget is one percent.

## Slide 17 — Comparison policies and detectors

The history policy is compared with current-only, fixed, rotating, stale and random choices. Frequency matching is the fairest timing comparison because it uses the same package counts. Four detectors check sensitivity.

## Slide 18 — Evaluation metrics

Coverage measures scheduling. Recall, precision and F1 measure alarm decisions. FPR measures false alarms. Average Precision measures ranking across thresholds. Accuracy is shown but not trusted alone because normal rows dominate.

## Slide 19 — Results: useful-package coverage

History achieved 65.94 percent coverage, clearly above current-only and equal-cost frequency matching. This is the strongest result of the thesis.

## Slide 20 — Results: detection trade-off

This graph shows the recall and false-alarm trade-off. At the primary point, deterministic recall is 60.06 percent and test FPR is 1.24 percent. Higher recall requires accepting more false alarms.

## Slide 21 — Performance evaluation

This slide separates the metrics carefully. The confusion matrix uses all 342 failures, so all-failure recall is 56.73 percent. Deterministic recall uses 323 rule-based failures and is 60.06 percent. Precision is 62.18 percent and F1 is 59.33 percent.

## Slide 22 — Discussion

The scheduler result is stronger than the detector result. HDF and PWF detection was good, but no TWF failures were found. The recall advantage over Fixed C was also uncertain at System level.

## Slide 23 — Robustness and verification

The history policy used fewer sensors than current-only. The direction remained under UDI order. All 18 verification checks passed, and the exact rerun matched more than 1.4 million predictions.

## Slide 24 — Limitations, conclusion and future work

The study is limited by synthetic data, zero TWF recall and simplified sensor cost. The conclusion is a benchmark-specific package-selection improvement. Future work should improve detection and test real histories.

## Slide 25 — References and thank you

These are the key sources; the thesis contains 49 unique references. The final answer is that history improved the timing of sensor-package selection on this benchmark. Thank you, and I am ready for questions.
