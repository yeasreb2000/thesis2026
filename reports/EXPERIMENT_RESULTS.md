# Verified experiment report

## Working thesis title

**History-Aware Next-Control Selection Under Partial Sensor Acquisition: A Grouped Evaluation on AI4I-PMDI**

## Research problem and contribution

AI4I-PMDI records only the sensors assigned to Control A, B or C. The published schedule also places every deterministic failure under the Control containing its rule-defining sensors. This alignment can make failure detection easier and leaves open a practical decision problem: given the readings available now and the earlier readings for the same machine, which Control should be selected at the next inspection?

Lebbie et al. (2026) identify this exact question as future work. They propose choosing the next Control from recent machine history and comparing it with fixed and random schedules under the same inspection budget, but they do not implement or evaluate that policy. This experiment implements the proposal with a history-aware random-forest scheduler and evaluates it on unseen Systems.

The specific contribution is therefore not a new classifier. It is an independently reconstructed and leakage-controlled evaluation of **history-aware next-Control selection**, including an equal-frequency control, fixed and random baselines, grouped uncertainty, alternative acquisition order and failure-mode analysis.

## Research questions

1. Does recent machine history improve relevant-package selection on unseen Systems compared with a current-only scheduler and non-adaptive schedules?
2. At thresholds selected from validation normals, does the resulting schedule improve failure detection without using an unfair inspection or false-alarm budget?
3. Is the result stable across acquisition order, detector family, stochastic seeds and synthetic failure modes?

The first question is primary. Detection is secondary because package coverage follows the known synthetic failure rules, whereas detection also depends on the detector and threshold.

## Integrity and experimental design

The two uploaded CSVs contain 10,000 rows each. They pair one-to-one by UDI, with no Product ID, Type, observed-value or Control-mask mismatch. The PMDI file contains 120 Systems. It contains 348 failure rows, comprising 329 deterministic failures and 19 Random Failures.

The published Control distribution confirms the schedule alignment:

| Diagnostic | A | B | C |
|---|---:|---:|---:|
| Heat Dissipation Failure | 106 | 0 | 0 |
| Power Failure | 0 | 83 | 0 |
| Overstrain Failure | 0 | 0 | 98 |
| Tool Wear Failure | 0 | 0 | 42 |

The primary acquisition order is System, Date and UDI tie-break. The first row of every System is a common Control-A warm-up and is excluded from controlled outcomes. This leaves 9,880 scored inspections, 342 failures and 323 deterministic failures. Three outcomes follow an inspection with the same timestamp and are explicitly flagged.

Five outer grouped folds keep complete Systems out of training. Each outer training partition contains a separate grouped validation partition. Medians, schedulers, detectors and alarm thresholds use training or validation Systems only. No outer-test result is used to select a model, threshold or hyperparameter.

The primary scheduler receives the current partial view plus the last earlier observed value, unseen indicator and inspection age for each sensor. Its target is the next row's required Control. Training schedules are label-independent. The current-only ablation receives the same current view without history.

All policies receive one inspection per scored row. Control A measures three sensors, while B and C measure two. Measurement cost is therefore reported separately. The frequency-matched policy shuffles the history policy's A/B/C choices within each System. It has exactly the same package frequencies and mean sensor cost as the history policy, isolating whether *when* a package is selected matters.

The primary detector is a fixed random forest. Fold-, policy- and detector-specific thresholds are selected from validation normals. The primary budget allows no more than 1% validation false alarms. The threshold is then applied unchanged to the outer-test Systems. Results pool out-of-fold predictions. Confidence intervals use 20,000 complete-System bootstrap draws.

## Primary findings

| Policy | Package coverage | Deterministic recall | All-failure recall | Test FPR | Mean sensors | AP |
|---|---:|---:|---:|---:|---:|---:|
| **History-aware** | **65.94%** | **60.06%** | **56.73%** | 1.24% | 2.219 | **0.600** |
| Current-only | 52.94% | 48.92% | 46.49% | 0.90% | 2.426 | 0.548 |
| Frequency-matched, 30 seeds | 48.38% | 50.81% | 48.00% | 1.12% | 2.219 | 0.521 |
| Fixed C | 43.34% | 50.15% | 47.66% | 1.10% | 2.000 | 0.539 |
| Uniform random, 30 seeds | 33.05% | 39.46% | 37.43% | 1.07% | 2.333 | 0.437 |
| Round-robin | 39.01% | 40.25% | 38.01% | 1.06% | 2.329 | 0.438 |
| Staleness | 36.22% | 40.87% | 38.89% | 1.01% | 2.497 | 0.468 |
| Oracle package reference | 100.00% | 72.45% | 68.42% | 1.24% | 2.216 | 0.727 |

The history policy covered 213 of 323 designated failures and detected 194. It produced 118 false alarms among 9,538 normal inspections. Its all-failure confusion counts were TP = 194, FN = 148, FP = 118 and TN = 9,420. Precision was 62.18% and F1 was 59.33%.

Against current-only scheduling, history improved package coverage by **12.91 percentage points** (95% System-bootstrap CI 4.75 to 20.88) and deterministic recall by **11.02 points** (4.76 to 16.93). It used 0.207 fewer sensors per inspection, but its test FPR was 0.335 points higher (0.125 to 0.550), corresponding to 32 additional false alarms.

Against the frequency-matched control, history improved coverage by **17.71 points** (12.20 to 24.12) and deterministic recall by **9.30 points** (5.19 to 13.83), with identical package counts and mean sensor cost. This is the strongest evidence that the result comes from history-conditioned timing rather than merely choosing one package more often.

Against Fixed C, history improved coverage by **22.10 points** (7.84 to 34.88). The deterministic-recall difference was 9.44 points, but its interval included zero (-4.41 to 22.07). The defensible claim is therefore stronger package selection, not a statistically settled recall advantage over every individual fixed policy.

Average Precision was 0.600 for history, 0.548 for current-only and 0.539 for Fixed C. Paired System-bootstrap intervals for the AP differences included zero for both comparisons. AP supports the direction of the primary result but is not independent conclusive evidence against those two baselines.

## Failure-mode findings

| Failure mode | Count | History coverage | History recall | Current recall | Fixed-C recall |
|---|---:|---:|---:|---:|---:|
| HDF | 105 | 91.43% | 76.19% | 45.71% | 6.67% |
| PWF | 78 | 69.23% | 71.79% | 53.85% | 76.92% |
| OSF | 98 | 47.96% | 59.18% | 67.35% | 91.84% |
| TWF | 42 | 38.10% | **0.00%** | 4.76% | 11.90% |

The aggregate gain is not uniform. History performs strongly for HDF and PWF, but it does not detect any of the 42 scored Tool Wear Failures at the primary threshold. Even the oracle package reference detects only 7.14% of TWF rows. This shows that next-Control selection cannot solve a detector weakness by itself. A later thesis chapter must present TWF as a limitation and a concrete direction for improving the detector or decision rule.

Random Failures have no rule-defined required Control. The history policy detected none of the 19 scored Random Failures. They remain in all-failure metrics but not in package coverage.

## Robustness and sensitivity

Changing from Date order to UDI order reduced history coverage from 65.94% to 61.35% and deterministic recall from 60.06% to 58.28%. The history policy still exceeded current-only coverage of 52.76% and frequency-matched coverage of 47.78%. The magnitude is order-sensitive, but the primary selection result does not disappear.

With the same history schedule, deterministic recall was 60.06% for random forest, 56.04% for XGBoost, 53.25% for decision tree and 19.50% for logistic regression. Package coverage remains 65.94% because the scheduler is unchanged. Detection conclusions clearly depend on detector capacity, which is why package coverage is the primary outcome.

Removing the three timestamp-tied outcomes leaves all package-coverage and failure-recall values unchanged. It changes only the normal denominator enough to move the third decimal place of FPR.

Across false-alarm budgets, the history policy's deterministic recall was 48.61%, 60.06%, 65.63% and 73.99% at the 0.5%, 1%, 2% and 5% validation targets. Observed test FPRs were 0.46%, 1.24%, 2.12% and 5.62%. A validation budget is not a guarantee of identical test FPR under distribution shift.

## What the experiment establishes

The supported contribution is:

> On the reconstructed AI4I-PMDI next-inspection task, a history-aware scheduler selects the rule-relevant sensor package more often than current-only, fixed, cyclic, staleness and random alternatives. Its advantage remains when package frequencies and measurement cost are held equal by within-System shuffling.

The experiment also shows an end-to-end detection improvement over current-only and matched/random controls at the primary threshold. It does **not** establish universal superiority for every failure mode, a statistically settled recall gain over Fixed C, or real-factory effectiveness.

## Boundaries and limitations

- AI4I and AI4I-PMDI are synthetic benchmarks. System identity and timing do not establish genuine industrial longitudinal dynamics.
- Required Control is derived from known synthetic failure rules. It is useful for an internal package-selection test but is not independent proof of sensor causality in a plant.
- The closest paper's advertised reproduction repository was unavailable when checked on 30 November 2026. This is an independent reconstruction, not a bit-for-bit reproduction of unpublished scripts or splits.
- The seven uploaded PDFs include three differently named copies of the same AI4I-PMDI paper. They are preserved but must not be counted as separate references.
- Thresholds control false alarms on validation Systems. Test FPR can differ, as it did here.
- TWF and Random Failure results prevent a broad “reliable failure detection” claim.
- The study models one inspection at every row. It does not model monetary cost, delayed inspections, repair actions or alarms changing future machine state.

## Artifact map

- Full protocol: `methodology/PROTOCOL.md`
- Dataset audit: `outputs/audit/data_audit.json`
- Final fold outputs and predictions: `outputs/runs/final/`
- Verification report: `outputs/verification/VERIFICATION.md`
- Thesis-ready tables: `outputs/tables/`
- PNG and vector-PDF figures: `outputs/figures/`
- Executable programs: `src/`

The verification program passed 18 of 18 checks, independently reconciled 2,880 saved fold evaluations from 1,422,720 row-level predictions and confirmed that a fresh complete run reproduced every saved artifact exactly.
