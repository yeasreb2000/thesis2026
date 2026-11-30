# Results

## Data Audit and Analysis Denominators

The integrity audit passed before model fitting. Both files contained 10,000 unique UDI values and paired without missing identifiers. The 23,437 observed PMDI sensor cells matched the corresponding AI4I values exactly, and every missingness pattern matched its published Control. The paired table contained 120 Systems and 348 failures.

The audit also confirmed schedule-dependent alignment. All HDF rows were under A, all PWF rows under B, and all OSF/TWF rows under C. This means that the published file cannot provide a fair direct test of whether a policy can find failures when the wrong package might be selected. The experiment therefore reconstructed all A/B/C views and generated actions independently.

After excluding each System's first Date-ordered warm-up, the primary out-of-fold set contained 9,880 inspections. Of these, 9,538 were normal, 323 were deterministic failures, and 19 were Random Failures. These denominators were identical for every Date-order policy. The five outer test folds contained 1,927, 1,987, 1,985, 1,924, and 2,057 scored inspections.

## Primary Policy Comparison

Table \ref{tab:primary-results} reports pooled Date-order results at the 1% validation false-alarm budget. History-aware scheduling achieved the highest deployable package coverage, designated-failure recall, all-failure recall, F1, and Average Precision. The oracle is shown only as a non-deployable reference.

```{=latex}
\begin{table}[H]
\centering
\caption{Primary out-of-fold results at the 1\% validation FPR budget}
\label{tab:primary-results}
\small
\resizebox{\textwidth}{!}{%
\begin{tabular}{lrrrrrrr}
\toprule
Policy & Coverage & Det. recall & All recall & Precision & F1 & Test FPR & Mean sensors \\
\midrule
History-aware & \textbf{65.94\%} & \textbf{60.06\%} & \textbf{56.73\%} & 62.18\% & \textbf{59.33\%} & 1.24\% & 2.219 \\
Current-only & 52.94\% & 48.92\% & 46.49\% & 64.90\% & 54.17\% & 0.90\% & 2.426 \\
Frequency-matched & 48.38\% & 50.81\% & 48.00\% & 60.72\% & 53.60\% & 1.12\% & 2.219 \\
Fixed C & 43.34\% & 50.15\% & 47.66\% & 60.82\% & 53.44\% & 1.10\% & 2.000 \\
Uniform random & 33.05\% & 39.46\% & 37.43\% & 55.80\% & 44.78\% & 1.07\% & 2.333 \\
Round-robin & 39.01\% & 40.25\% & 38.01\% & 56.28\% & 45.38\% & 1.06\% & 2.329 \\
Staleness & 36.22\% & 40.87\% & 38.89\% & 58.08\% & 46.58\% & 1.01\% & 2.497 \\
Fixed A & 32.51\% & 37.77\% & 35.67\% & 54.46\% & 43.11\% & 1.07\% & 3.000 \\
Fixed B & 24.15\% & 31.27\% & 29.53\% & 47.42\% & 36.40\% & 1.17\% & 2.000 \\
Oracle package & 100.00\% & 72.45\% & 68.42\% & 66.48\% & 67.44\% & 1.24\% & 2.216 \\
\bottomrule
\end{tabular}}
\begin{minipage}{0.96\textwidth}\footnotesize
Note. Stochastic-policy values are means over 30 prespecified seeds. The oracle uses labels to force the rule-designated package and is not deployable.
\end{minipage}
\end{table}
```

The history policy selected the relevant Control for 213 of 323 deterministic failures. It detected 194 of those failures. It detected none of the 19 Random Failures, so its all-failure true positives were also 194. The remaining confusion counts were 148 false negatives, 118 false positives, and 9,420 true negatives. Precision was 62.18%, and F1 was 59.33%.

The current-only policy covered 171 deterministic failures and detected 158. It also detected one Random Failure, producing 159 all-failure true positives and 86 false positives. History therefore gained 35 all-failure detections at the cost of 32 additional false alarms. The result is not a free improvement: it trades a higher alarm rate for greater recall while using fewer sensors per inspection.

Figure \ref{fig:primary-comparison} displays System-bootstrap intervals for coverage and designated recall. The intervals describe uncertainty across Systems, not individual rows.

```{=latex}
\begin{figure}[H]
\centering
\includegraphics[width=\textwidth]{outputs/figures/figure_01_primary_comparison.pdf}
\caption{Primary policy comparison at the 1\% validation false-alarm budget. Error bars show 95\% complete-System bootstrap intervals.}
\label{fig:primary-comparison}
\end{figure}
```

## Paired Differences and Uncertainty

The history policy's package-coverage advantage over current-only was 12.91 percentage points, with a 95% System-bootstrap interval from 4.75 to 20.88 points. Its designated-recall advantage was 11.02 points (4.76 to 16.93). Both intervals excluded zero. History used 0.207 fewer sensors per inspection, but its FPR was 0.335 points higher (0.125 to 0.550).

The frequency-matched comparison provides the cleanest test of timing. It uses the same A/B/C counts within every System as the history policy, so coverage cannot improve merely because one schedule favours A or B overall. History exceeded it by 17.71 coverage points (12.20 to 24.12) and 9.30 recall points (5.19 to 13.83). Mean sensor cost was identical at 2.219.

Against Fixed C, history gained 22.10 coverage points (7.84 to 34.88). The designated-recall difference was 9.44 points, but its interval ranged from -4.41 to 22.07 and included zero. Fixed C is particularly effective for OSF because C is the rule-designated package for every OSF. The evidence therefore supports a coverage advantage over Fixed C but not a statistically settled recall advantage at System level.

History also exceeded uniform random coverage by 32.78 points, round-robin by 26.84 points, and staleness by 29.66 points. Their paired coverage intervals all excluded zero. These comparisons show that rotation and measurement age alone do not reproduce the benefit.

## False-Alarm Budget Trade-Off

Validation targets do not force the outer-test FPR to be identical. Under the history policy, target budgets of 0.5%, 1%, 2%, and 5% produced test FPRs of 0.46%, 1.24%, 2.12%, and 5.62%. Designated recall increased from 48.61% to 60.06%, 65.63%, and 73.99%, respectively. Figure \ref{fig:fpr-tradeoff} shows the corresponding trade-offs for the main policies.

```{=latex}
\begin{figure}[H]
\centering
\includegraphics[width=0.88\textwidth]{outputs/figures/figure_02_false_alarm_tradeoff.pdf}
\caption{Observed test false-positive rate and designated-failure recall across validation false-alarm budgets.}
\label{fig:fpr-tradeoff}
\end{figure}
```

At the most conservative 0.5% budget, history detected fewer than half of the deterministic failures but had precision of 78.11%. At the 5% budget, it detected nearly three quarters, while precision fell to 31.02%. This pattern illustrates why no single threshold should be reported without its alarm burden.

The primary 1% target was selected before results were examined. Its observed 1.24% test FPR is not a protocol violation: each fold threshold respects the budget on its validation normals, and the threshold is then transferred to different Systems. The difference measures distribution variation between validation and test groups.

## Threshold-Independent Ranking

History-aware Average Precision was 0.600, compared with 0.548 for current-only, 0.539 for Fixed C, 0.521 for frequency matching, and 0.437 for uniform random. The oracle reached 0.727. Precision--recall curves for selected deterministic policies appear in Figure \ref{fig:pr-curves}.

```{=latex}
\begin{figure}[H]
\centering
\includegraphics[width=0.88\textwidth]{outputs/figures/figure_03_precision_recall_curves.pdf}
\caption{Pooled out-of-fold precision--recall curves. The dashed line represents failure prevalence.}
\label{fig:pr-curves}
\end{figure}
```

System-bootstrap Average Precision intervals were 0.513--0.675 for history, 0.484--0.608 for current-only, and 0.474--0.614 for Fixed C. Paired AP differences between history and those two policies included zero. The point estimates favour history, but they do not provide an independent conclusive ranking after System-level uncertainty is considered. This is why coverage and operating-point recall remain central.

## Failure-Mode Results

Aggregate results concealed substantial differences among failure types. Table \ref{tab:failure-modes} and Figure \ref{fig:failure-modes} show the primary history, current-only, and Fixed-C outcomes.

```{=latex}
\begin{table}[H]
\centering
\caption{Failure-mode coverage and recall at the primary threshold}
\label{tab:failure-modes}
\small
\begin{tabular}{lrrrrr}
\toprule
Mode & Scored & History coverage & History recall & Current recall & Fixed-C recall \\
\midrule
HDF & 105 & 91.43\% & 76.19\% & 45.71\% & 6.67\% \\
PWF & 78 & 69.23\% & 71.79\% & 53.85\% & 76.92\% \\
OSF & 98 & 47.96\% & 59.18\% & 67.35\% & 91.84\% \\
TWF & 42 & 38.10\% & 0.00\% & 4.76\% & 11.90\% \\
Random & 19 & --- & 0.00\% & 5.26\% & 5.26\% \\
\bottomrule
\end{tabular}
\end{table}
```

```{=latex}
\begin{figure}[H]
\centering
\includegraphics[width=\textwidth]{outputs/figures/figure_04_failure_mode_analysis.pdf}
\caption{Rule-relevant package coverage and failure recall by deterministic failure mode.}
\label{fig:failure-modes}
\end{figure}
```

History performed strongly on HDF. It selected A for 96 of 105 HDF rows and detected 80. The current-only scheduler selected A for only 60% of HDF rows and detected 48. History also improved PWF recall, although Fixed C unexpectedly detected many PWF rows through the detector's use of torque despite not satisfying the formal B mapping.

OSF favoured Fixed C. It achieved 100% package coverage and 91.84% recall, while history covered 47.96% and detected 59.18%. This result explains why the aggregate recall comparison with Fixed C remains uncertain despite the large aggregate coverage difference.

TWF is the most important negative result. History selected C for 16 of 42 TWF rows but detected none at the primary threshold. Even the oracle, which forced C for every deterministic failure, detected only 3 TWF rows (7.14%). The detector is therefore a major bottleneck. Better scheduling cannot recover a failure mode that the scoring model ranks poorly after receiving the relevant package.

Random Failures have no required package and were not detected by history. Their construction is not tied to sensor evidence, so this is unsurprising. They remain in all-failure metrics to avoid silently discarding difficult positives.

## Measurement Cost and Action Distribution

Figure \ref{fig:cost-performance} compares mean sensors with package coverage. Fixed A is the most expensive at three sensors per visit. Fixed B and C each use two. History uses 2.219, which is lower than current-only (2.426), uniform random (2.333), round-robin (2.329), and staleness (2.497).

```{=latex}
\begin{figure}[H]
\centering
\includegraphics[width=0.9\textwidth]{outputs/figures/figure_05_cost_performance.pdf}
\caption{Mean measurement cost and rule-relevant package coverage.}
\label{fig:cost-performance}
\end{figure}
```

The history policy selected A on 21.92% of scored inspections, B on 66.49%, and C on 11.59%. Current-only selected A much more often (42.55%), accounting for its higher mean cost. Figure \ref{fig:action-distribution} shows the distribution. The frequency-matched bars are identical to history by construction, yet its coverage is much lower. This visual comparison reinforces the conclusion that timing, not only marginal frequency, matters.

```{=latex}
\begin{figure}[H]
\centering
\includegraphics[width=0.9\textwidth]{outputs/figures/figure_07_action_distribution.pdf}
\caption{Control selection distribution for the principal policies.}
\label{fig:action-distribution}
\end{figure}
```

The strong preference for B should not be interpreted as an optimal industrial package mix. It is the output of the fitted scheduler under the benchmark's class patterns. In another plant, measurement costs and failure prevalence could produce a different policy.

## Acquisition-Order Sensitivity

Date and UDI provide two plausible but non-equivalent within-System orders. Under UDI order, history coverage decreased from 65.94% to 61.35%, and designated recall decreased from 60.06% to 58.28%. Current-only coverage remained similar at 52.76%, while frequency-matched coverage was 47.78%. Figure \ref{fig:order-sensitivity} presents the comparison.

```{=latex}
\begin{figure}[H]
\centering
\includegraphics[width=\textwidth]{outputs/figures/figure_06_order_sensitivity.pdf}
\caption{Sensitivity of coverage and designated recall to Date and UDI acquisition order.}
\label{fig:order-sensitivity}
\end{figure}
```

The history policy remains ahead of current-only and frequency matching under UDI order, so the primary conclusion is not created solely by Date sorting. The smaller advantage shows that the benchmark's synthetic sequence structure influences the magnitude. This is a reason to avoid a real-time deployment claim.

Three Date-ordered outcomes follow an inspection with the same timestamp. None of these outcomes is a deterministic failure. Removing them leaves every policy's package coverage and designated recall unchanged. The only effect is a negligible change in the normal denominator of FPR.

## Detector Sensitivity

The scheduler, and therefore package coverage, is unchanged when the detector changes. Under the history schedule, all detectors have 65.94% coverage. Their detection results differ:

```{=latex}
\begin{table}[H]
\centering
\caption{Detector sensitivity under the history-aware schedule}
\label{tab:detectors}
\small
\begin{tabular}{lrrrrr}
\toprule
Detector & Det. recall & Precision & F1 & Test FPR & AP \\
\midrule
Random forest & 60.06\% & 62.18\% & 59.33\% & 1.24\% & 0.600 \\
XGBoost & 56.04\% & 65.94\% & 58.90\% & 0.99\% & 0.560 \\
Decision tree & 53.25\% & 68.24\% & 58.29\% & 0.85\% & 0.553 \\
Logistic regression & 19.50\% & 39.13\% & 25.05\% & 1.03\% & 0.244 \\
\bottomrule
\end{tabular}
\end{table}
```

The linear model performs poorly, suggesting that the partial-view relationships are not captured well by one linear boundary. Random forest has the highest recall and AP but also the highest test FPR. XGBoost and the decision tree offer more conservative alternatives. The scheduler conclusion is more stable than the detector conclusion because coverage does not depend on the alarm model.

## Verification Results

The final verifier passed 18 of 18 checks. It confirmed raw-file hashes, the 10,000-row pairing audit, grouped split assignments, validation false-alarm budgets, valid actions, one out-of-fold prediction per UDI and policy/model combination, fixed-policy invariants, oracle coverage, and all 30 stochastic seeds. It independently recomputed alarms, confusion counts, package coverage, and Average Precision from saved row-level outputs, reconciling 2,880 evaluations without discrepancy.

A second complete execution used the same source and environment. Its 600 split rows, 4,080 threshold rows, 4,080 fold-metric rows, 23,760 System-summary rows, 816 per-seed rows, 120 policy-summary rows, 1,422,720 prediction rows, and manifest matched the final run exactly. This verifies determinism and internal consistency. It does not provide external validation of the synthetic setting.

## Summary of Answers from the Results

For RQ1, the answer is yes within the benchmark: history improved relevant-package coverage over every deployable comparator, including a frequency-matched schedule with the same package counts. For RQ2, history improved end-to-end detection relative to current-only, matched, random, cyclic, and staleness policies at the primary threshold, but it also produced a higher FPR than current-only and did not have a conclusive System-level recall advantage over Fixed C. For RQ3, the direction of the package-selection result persisted across acquisition order, while detector and failure-mode results varied substantially. The next chapter interprets these answers and states the claim that can safely be defended.
