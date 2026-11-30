# Simple Speaker Notes

Use these notes as a guide. Speak naturally; do not read every word exactly.

## Slide 1 — Title

Good morning. My thesis studies how to choose the next sensor package for a machine when every sensor cannot be measured at every inspection. I will explain the problem, method, results, limits and final contribution in simple steps.

## Slide 2 — The study in one minute

Here is the whole study in one minute. The problem is that a partial inspection can miss the sensor that is needed for a fault. My solution uses recent machine history to choose Control A, B or C. The main result is 65.94 percent useful-package coverage. This is evidence from a synthetic benchmark, not a claim about a real factory.

## Slide 3 — Presentation map

I will begin with the background and earlier studies. Then I will explain the method and evaluation. Finally, I will show the results, limitations and future work. The presentation follows the same order as the thesis.

## Slide 4 — Why predictive maintenance matters

There are three common maintenance approaches. Reactive maintenance waits for failure. Preventive maintenance uses a fixed schedule. Predictive maintenance uses condition data. My thesis asks a smaller and practical question: what should the system measure at the next inspection?

## Slide 5 — The two datasets

The experiment uses two related datasets. AI4I 2020 gives complete sensor readings and failure labels. AI4I-PMDI adds machine Systems, dates and partial sensor packages. I joined them only by UDI and checked every available value. The audit found no value or missingness mismatch.

## Slide 6 — Three partial sensor packages

AI4I-PMDI has three possible inspection packages. Control A measures three sensors. Controls B and C measure two sensors each. Because no package contains every sensor, the timing of the package matters. A wrong choice may hide information that is useful for a fault.

## Slide 7 — What earlier studies told us

Earlier work gave five lessons. AI4I created the base data. PMDI introduced systems, dates and partial acquisition. The closest paper showed leakage risks and used history for detection. Other studies explain missing-data methods, grouped evaluation and precision-recall analysis. The missing part was to use history for the next Control decision itself.

## Slide 8 — Research gap and our contribution

This is the research gap. Previous work used history to predict failure, but did not implement and evaluate a policy that lets history choose the next sensor package. My contribution is one tested policy, evaluated on unseen Systems against both simple and equal-cost comparisons.

## Slide 9 — Research aim and questions

The main aim is to test whether recent history improves next-Control selection. The first question is about package coverage. The second is about failure detection under controlled false alarms. The third checks whether the result stays similar across order, detector and failure type.

## Slide 10 — How the history-aware policy works

At each inspection, the policy reads the present package and adds only information from earlier inspections. It estimates which kind of sensor information will be useful next and chooses A, B or C. After that inspection, the new information becomes part of history. It never sees the next label before making the choice.

## Slide 11 — Experimental design

I split the data by complete machine System, not by random rows. Training Systems fit the models. Validation Systems choose alarm thresholds. Test Systems are used once for final evaluation. Five outer folds cover all Systems, and no System appears in training and test at the same time.

## Slide 12 — What we compared

I compared the main history policy with current-only, fixed, rotating, staleness and random schedules. The frequency-matched comparison is especially important because it copies the history policy's average action frequency. I also checked four failure detectors. Random Forest was the main detector.

## Slide 13 — How we measured success

Coverage answers whether the useful package was selected. Recall answers how many failures were found. Precision asks how many alarms were correct. F1 balances recall and precision. False-positive rate measures wrong alarms on normal rows. Average Precision summarizes ranking across thresholds. Accuracy is not central because almost all rows are normal.

## Slide 14 — Main result: useful-package coverage

This is the clearest result. The history policy achieved 65.94 percent coverage. Current-only achieved 52.94 percent, and the equal-cost frequency comparison achieved 48.38 percent. Therefore, the improvement is not explained only by choosing one package more often. Recent history improved the timing of the choice.

## Slide 15 — Detection result at the main threshold

At the main threshold, the history policy found 60.06 percent of rule-based failures. It found more failures than fixed C and current-only. The confusion counts show both benefits and costs: 194 failures were found, 148 were missed, and 118 normal rows produced false alarms. So I report the gain without hiding the extra alarms.

## Slide 16 — Recall and false-alarm trade-off

This graph shows recall and false alarms at several validation targets. Moving the threshold can increase recall, but it usually also increases wrong alarms. At the main one-percent validation target, history recall was 60.06 percent and test false-positive rate was 1.24 percent. The threshold was chosen without looking at test labels.

## Slide 17 — Results by failure type

The average result does not tell the whole story. The detector worked well for heat-dissipation and power failures, but it detected no tool-wear failures. This means the scheduling idea was useful, while the present detector remains a serious bottleneck for one failure type.

## Slide 18 — Cost, robustness and verification

The history policy used 2.219 sensors per inspection, fewer than current-only. Changing the inspection order reduced coverage, but history still remained useful. The automated verifier passed all 18 checks, and an exact rerun matched more than 1.4 million predictions. This gives confidence in the reported calculations.

## Slide 19 — Limitations and future work

The study has clear limits. Both datasets are synthetic, tool-wear recall is zero, and cost is simplified as the number of sensors. Therefore, this is not a factory-safety claim. The next work should improve failure-type detection, use richer history and real costs, and finally test the policy on real inspection records.

## Slide 20 — Final answer and questions

The final answer is that recent machine history improved the timing of partial sensor acquisition on this benchmark. The strongest contribution is the 65.94 percent package-coverage result under grouped, leakage-aware evaluation. Failure recall improved too, but it is less complete because tool-wear detection failed. Thank you. I am ready for questions.
