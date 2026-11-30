# Discussion and Conclusion

## Interpretation of the Main Finding

The clearest result is not the detector score. It is the difference between history-aware and frequency-matched package selection. Both policies use exactly the same number of A, B, and C actions within each System. They therefore have the same mean sensor cost and the same marginal action distribution. The history policy nevertheless covers 65.94% of designated failures, compared with 48.38% after its actions are shuffled. The 17.71-point paired difference remains positive across the 95% complete-System bootstrap interval.

This comparison rules out a simple explanation based on package preference. The history policy selects B on roughly two thirds of inspections, but it does not improve merely because B is common. It places actions at more useful points in each System sequence. Within the reconstructed benchmark, the recent state contains information about which rule-defined failure package is likely to be needed next.

The 12.91-point coverage advantage over current-only adds a second piece of evidence. Current-only has access to the current package, measurements, product type, and missingness pattern. History adds only earlier sensor values, unseen indicators, and ages. Because the model family and training target are otherwise matched, the difference is attributable to that history representation and the sequential states it creates. This result is consistent with the earlier finding that machine history can supply evidence omitted by a current inspection [@Lebbie2026], but it extends that idea from detection under a schedule to selection of the schedule itself.

The result should not be described as a universally optimal inspection policy. The action target is derived from synthetic failure rules, the sequence structure is partly artificial, and the model is trained on label-derived next requirements. It is a controlled proof of concept. Its value lies in showing that the proposed decision can be implemented, evaluated without System leakage, and separated from action-frequency effects.

## Selection and Detection Are Different Problems

The oracle results make the distinction between scheduling and detection concrete. Perfect package coverage raises deterministic recall to 72.45%, not 100%. Even when every HDF, PWF, OSF, and TWF row receives its required package, the detector misses more than one quarter. Thresholds, overlapping normal patterns, class imbalance, and model limitations remain.

The reverse is also possible. Fixed C formally has zero HDF and PWF coverage, but it detects some of those failures. Torque or tool wear can correlate with the label even if C does not contain the complete rule-defined sensor set. Coverage is therefore a direct measure of the scheduling objective, while recall is an end-to-end measure influenced by indirect evidence. Neither should replace the other.

This distinction explains why the evidence is stronger for RQ1 than RQ2. The history policy has clear paired coverage advantages over all listed comparators. Its recall advantage over current-only and frequency matching is also positive, but Fixed C has strong OSF performance and produces a wide System-level recall interval. A thesis that reported only the aggregate point estimate would overlook this uncertainty.

## Failure-Mode Imbalance

History performs best on HDF, where temperatures have persistence and A contains both temperature variables. It also performs well on PWF, although rotational speed and torque can change quickly. OSF remains more difficult for the scheduler because the history policy selects C relatively rarely. Fixed C unsurprisingly dominates OSF coverage.

TWF exposes a more fundamental weakness. Tool wear is persistent, so history might be expected to help. The scheduler selects C for 38.10% of TWF rows, but the primary detector raises no alarms. Even the oracle detects only three. The problem is not only acquisition. The detector's score distribution or the 1% threshold does not separate TWF from normal operation.

Several explanations are possible. Tool Wear Failures are the smallest deterministic group, with 42 scored rows. The synthetic TWF label also depends on a specific wear condition that may overlap with high but normal wear values. Class weighting operates on the binary label and does not guarantee attention to each mode. A multiclass or hierarchical detector could model TWF explicitly, while a cost-sensitive objective could assign greater loss to missed TWF cases. Recent work on multiclass imbalance in predictive maintenance supports that direction [@Alnahhal2026]. Any such extension must remain nested within grouped validation rather than being chosen after observing outer-test TWF outcomes.

The appropriate conclusion is not that history fails generally. It is that an adaptive scheduler and a binary detector solve different parts of the system. Improving one cannot compensate indefinitely for weakness in the other.

## False Alarms and Operating Choice

History detects more failures than current-only but generates more false alarms. At the primary setting, the difference is 32 additional false alarms over 9,538 normal inspections. Whether that is acceptable depends on the consequence of an unnecessary inspection compared with a missed failure. AI4I-PMDI provides neither cost.

Using validation FPR as the operating constraint avoids selecting a threshold from test outcomes. It also makes the trade-off understandable: “one false alarm per 100 validation normals” is closer to an operational statement than a default probability threshold. The observed test rate of 1.24% demonstrates that calibration can shift between Systems. A deployed system would need monitoring and recalibration, especially under concept drift [@Gama2014].

Precision--recall results provide a threshold-independent view, but they do not choose an operating point. Average Precision favours history in point estimates, although paired intervals against current-only and Fixed C include zero. This reinforces the importance of reporting both ranking and decision metrics, as recommended for imbalanced problems [@Saito2015; @Chicco2020].

## Measurement Budget

The comparison maintains one inspection per scored row for every policy. This is an equal visit budget, not automatically an equal sensor budget, because A measures three sensors while B and C measure two. Reporting mean sensors makes the difference explicit.

History uses fewer sensors than current-only because it selects A less often. Its package coverage is nevertheless higher. The frequency-matched comparison is stronger still: both schedules have exactly the same within-System action counts. This satisfies the intent of comparing policies under the same measurement budget more closely than a comparison with uniform random alone.

The benchmark does not assign different monetary or time costs to air temperature, torque, or tool wear. Counting sensors treats them equally. In practice, a package could require a specialist, machine shutdown, or expensive laboratory analysis. A future policy should optimise expected utility with package-specific costs and missed-failure losses rather than using sensor count as a complete economic model.

## Relationship to Prior Work

The result builds directly on three layers of prior research. AI4I provides complete synthetic measurements and rule-based failures [@Matzka2020]. AI4I-PMDI adds partial acquisition, System, and Date [@Autran2024]. The hidden-fault audit identifies the schedule alignment, demonstrates the benefit of historical readings, and proposes history-aware next-Control selection [@Lebbie2026]. This thesis implements the proposed policy and adds grouped action evaluation, frequency matching, measurement-cost reporting, and exact reproducibility checks.

The work also intersects with missing-data research. It does not claim that last values are universally superior to imputation. Multiple imputation and missForest address different assumptions [@VanBuuren2011; @Stekhoven2012]. Here the central issue is schedule-dependent missing evidence. History is useful because it adds a measurement from another time, not because it estimates every absent current value correctly.

The decision to use compact history rather than a recurrent network reflects the data scale. GRU-D and related models can learn decay in irregular sequences [@Che2018], and deep methods are important in machinery monitoring [@Zhao2019Deep]. With only 120 synthetic Systems, a more complex model would require careful nested tuning and might obscure the scheduling contribution. The fixed random-forest policy is sufficiently expressive for the proof of concept and can be reproduced on limited hardware.

## Answers to the Research Questions

### RQ1: Does history improve relevant-package coverage?

Yes, within AI4I-PMDI. History-aware coverage was 65.94%, compared with 52.94% for current-only, 48.38% for frequency matching, 43.34% for the strongest fixed package by aggregate coverage, 39.01% for round-robin, 36.22% for staleness, and 33.05% for uniform random. Paired complete-System intervals for the history coverage differences excluded zero.

### RQ2: Does adaptive selection improve failure detection at controlled alarm budgets?

Partly. At the primary threshold, history improved deterministic recall over current-only by 11.02 points and over frequency matching by 9.30 points, with paired intervals excluding zero. It also used fewer sensors than current-only and the same number as frequency matching. However, it produced a higher test FPR than current-only, its recall advantage over Fixed C was uncertain, and it detected no TWF or Random Failures. The answer is therefore a qualified improvement, not universal superiority.

### RQ3: Is the result stable?

The package-selection direction is reasonably stable. History remains ahead of current-only and frequency matching under UDI order. Tied-timestamp removal changes no failure outcome. Coverage is independent of detector choice. Detection performance, however, varies by detector and failure mode. Random forest is the strongest primary detector, logistic regression is much weaker, and the TWF limitation persists even under the oracle package reference.

## Contribution

The thesis makes one main contribution:

> It provides a leakage-controlled implementation and grouped evaluation of a history-aware next-Control selection policy for AI4I-PMDI, and demonstrates that its package-selection advantage remains when within-System package frequency and mean measurement cost are held constant.

Supporting contributions are the paired integrity audit, explicit separation of package selection from detection, complete-System bootstrap uncertainty, order and detector sensitivity, saved row-level predictions, and an automated verifier with exact full-run reproduction.

This is an appropriate undergraduate contribution because it is specific, testable, and reproducible. It follows from a published future direction but is not merely a replication of the earlier detector experiment. It also produces a negative result—TWF failure—that defines a concrete next step.

## Limitations

The limitations constrain both internal interpretation and external validity.

1. **Synthetic data.** AI4I measurements and labels are generated. AI4I-PMDI's Systems and timing do not establish genuine longitudinal factory behaviour.
2. **Rule-derived coverage.** Required Control follows known synthetic failure rules. It is not independent empirical evidence that one package is causally sufficient in real equipment.
3. **Limited Systems and failures.** There are 120 Systems and 323 scored deterministic failures in Date order. Failure-mode intervals, especially for TWF, are necessarily wide.
4. **Binary detector.** A shared failure score may neglect minority modes. Multiclass or hierarchical detection was outside the locked protocol.
5. **Simplified cost.** Measurement cost is sensor count. Labour, downtime, sensor reliability, and failure consequence are unavailable.
6. **No intervention feedback.** An alarm does not change later machine state. A real maintenance action would break the passive sequence.
7. **Synthetic chronology.** Date and UDI order disagree frequently. The result persists under both, but magnitude changes.
8. **Independent reconstruction.** The closest paper's advertised code repository was unavailable during the experiment. The present code is independently verified but cannot be compared line by line with those scripts.
9. **Focused literature search.** Fifty references were catalogued, but direct publisher and Crossref API access was restricted in the cloud environment. DOI metadata should receive a final unrestricted-browser check before submission.

These limits do not invalidate the package-selection result. They define what it means: a benchmark result that supports further testing, not a deployment certificate.

## Recommendations for Future Work

The next technical experiment should address TWF without changing the primary result after the fact. A nested multiclass detector could predict failure mode, with outer Systems untouched until evaluation. The scheduler could then choose a package from predicted mode probabilities and a cost matrix. This would align the detector more directly with the package decision.

Longer history windows are another option. The present state retains one earlier value per sensor. Sequence summaries—trend, variability, minimum, maximum, or exponentially decayed value—may distinguish gradual wear from normal high wear. A recurrent architecture could be evaluated if more Systems are available, following the missingness-aware principles of Che et al. [-@Che2018].

Real validation is the most important step. An appropriate dataset would contain machine identity, timestamped sensor packages, inspection decisions, fault confirmation, and maintenance actions. The policy should be evaluated prospectively or through a realistic logged-policy method. MetroPT-3 and C-MAPSS provide useful external contexts [@Veloso2022; @Saxena2008], but neither exactly reproduces the A/B/C inspection-choice problem.

A cost-sensitive extension should assign package costs, false-alarm cost, and failure-mode loss. The optimal action would minimise expected future loss rather than maximise required-package probability. Safe deployment would also require drift detection, fallback schedules, minimum coverage constraints, and human override.

Finally, the literature and metadata catalogue should be updated during supervisor revision. Closely related adaptive-sensing work may use different terminology, such as active feature acquisition, budgeted learning, or sensor selection. Finding such work would refine the novelty claim without changing the verified experiment.

## Conclusion

This thesis began with a simple question that is often hidden by complete datasets: if every sensor cannot be read at every inspection, which package should be selected next? The AI4I-PMDI benchmark makes the question visible but answers it implicitly in its published schedule by aligning deterministic failures with revealing Controls. A recent audit exposed that alignment and proposed history-aware next-Control selection as future work.

The implemented policy uses the current partial view and strictly earlier measurements from the same System. Under five-fold grouped evaluation, it covers 65.94% of rule-designated failures, exceeding current-only and equal-frequency schedules. The improvement survives UDI-order sensitivity and cannot be explained by package counts or mean sensor cost alone. End-to-end detection also improves against several baselines, but the higher false-alarm rate, uncertainty against Fixed C, and complete failure to detect TWF prevent a broad reliability claim.

The final conclusion is therefore deliberately narrow: **machine history improves the timing of sensor-package selection in this reconstructed synthetic benchmark**. The experiment provides a defensible answer, a reproducible implementation, and a clear limitation. That is sufficient to establish the undergraduate contribution and to motivate the next stage—failure-mode-aware, cost-sensitive evaluation on data with genuine inspection histories.
