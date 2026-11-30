# Introduction

## Background

Maintenance decisions shape both the reliability and the cost of industrial systems. A machine that is repaired only after it fails can stop production without warning, damage related components, or create a safety risk. A machine that is serviced at fixed intervals may be opened when no intervention is needed, consuming labour and spare parts while introducing its own maintenance risk. Predictive maintenance attempts to occupy the space between these two practices. It uses condition measurements and operational records to estimate whether equipment is moving toward an unacceptable state, so that an inspection or intervention can be scheduled with better information [@Jardine2006; @Ran2019; @Zonta2020].

Machine learning has expanded the range of signals that can be used for this purpose. Classification models can combine temperatures, loads, rotational speed, vibration, tool condition, and operating context without requiring a single analytical equation for every failure mechanism. Reviews of the field show a broad movement from hand-written thresholds toward data-driven diagnosis and prognosis, although they also stress that a high score on a benchmark is not the same as a deployable maintenance decision [@Carvalho2019; @Lei2018; @Tsallis2025]. The distinction matters because the model sees only the data created by the measurement process. If a sensor is not read, the missing evidence may be more important than the choice of classifier.

AI4I 2020 is a widely used synthetic benchmark for machine-failure prediction. It contains 10,000 records with product type, air temperature, process temperature, rotational speed, torque, tool wear, a machine-failure label, and five rule-derived failure indicators [@Matzka2020]. Its manageable size has made it attractive for undergraduate experiments, explainable artificial intelligence, distributed learning, and comparisons of standard classifiers [@Zhao2025; @Ahmmed2026]. The complete table is useful for controlled research, but it does not reflect an inspection plan in which different visits measure different sensors.

AI4I-PMDI extends the benchmark with machine identifiers, dates, and three Controls that expose only part of the five-sensor vector [@Autran2024]. Control A observes air temperature, process temperature, and rotational speed. Control B observes rotational speed and torque. Control C observes torque and tool wear. This arrangement introduces a realistic question: a monitoring system may be allowed to inspect a machine but not to collect every possible measurement on every visit. The choice of package then becomes part of the decision process.

Partial acquisition differs from ordinary random missingness. In a conventional imputation problem, a value is absent but other variables in the same row may still contain correlated information. Under schedule-dependent acquisition, an entire package is omitted by design. If the omitted sensors are precisely those that respond to the active failure mechanism, the current record may contain no equivalent evidence. General missing-data methods remain useful in appropriate settings [@LittleRubin2019; @VanBuuren2011; @Stekhoven2012], but they cannot manufacture a physical measurement that was never taken. Recent work on missing values in predictive maintenance reaches a similar conclusion: acquisition design and temporal context must be considered alongside imputation [@Pierros2024; @Josse2024; @Toye2025].

The closest study to this thesis audited AI4I-PMDI and found a stronger problem. Every deterministic failure in the published file is assigned to the Control that includes its rule-defining sensors. Heat Dissipation Failures appear under A, Power Failures under B, and Overstrain and Tool Wear Failures under C. Consequently, the schedule itself reveals favourable information and contains no deterministic failure hidden by the wrong package [@Lebbie2026]. That study rebuilt a harder schedule, demonstrated the value of earlier machine readings, and proposed a further step: choose the next Control according to the failure modes suggested by recent history, then compare the resulting policy with fixed and random schedules under the same inspection budget. It did not implement that next-Control policy.

This thesis takes up that unfinished step. The task is not simply to predict whether the current row is a failure. At inspection (t), the policy observes the package selected for that visit and the measurements retained from strictly earlier visits to the same System. It then chooses A, B, or C for inspection (t+1). The decision is evaluated only when the next inspection occurs. This makes the work a sequential sensor-acquisition study built on a classification benchmark.

## Problem Statement

Most AI4I studies assume that the five sensor variables are available together. Models trained under that assumption can compare algorithms, class-balancing methods, or explanations, but they do not answer which sensors should be collected at the next inspection. AI4I-PMDI introduces partial packages, yet its published failure schedule always selects the relevant package. A detector evaluated directly on that file can therefore benefit from an alignment that would not be guaranteed in practice.

The unresolved problem is to select the next sensor package without using the next row's label, Diagnostic field, or published Control. A useful policy should satisfy four conditions. First, it must use only information available before the decision. Second, it must generalise to Systems not used in model fitting. Third, it must be compared with policies that have the same number of inspections and, where possible, the same package-frequency cost. Fourth, its alarms must be evaluated at thresholds fixed without looking at outer-test results.

This is difficult because failures are rare. In the paired data, only 348 of 10,000 rows are labelled as failures. A policy can therefore achieve high accuracy by treating nearly every inspection as normal. The evaluation must instead focus on whether relevant packages are selected, how many failures are detected, and how many normal inspections generate false alarms. Precision--recall analysis is more informative than a headline ROC curve in this setting [@Davis2006; @Saito2015].

There is also a conceptual risk. If individual records from one machine are distributed between training and testing, the model can learn machine-specific patterns and appear to generalise. Predictive-maintenance research has documented this form of test--training leakage [@Matania2024; @Qahtani2026]. The present study treats System as the indivisible unit of evaluation and keeps complete Systems in one partition at a time.

## Research Aim and Objectives

The aim of this thesis is to determine whether recent machine history can improve next-Control selection under partial sensor acquisition on the AI4I-PMDI benchmark.

Two objectives support that aim:

1. To implement a leakage-controlled history-aware policy that selects Control A, B, or C for a machine's next inspection.
2. To compare the policy with current-only, fixed, cyclic, random, staleness, and frequency-matched alternatives using grouped validation, fixed false-alarm budgets, measurement cost, and System-level uncertainty.

The objectives deliberately separate selection from detection. Relevant-package coverage asks whether the scheduler chose the package associated with the known synthetic failure rule. Failure recall asks whether the detector raised an alarm after receiving that package. A good scheduler cannot guarantee a good alarm if the detector cannot recognise the failure, and a detector may sometimes identify a failure even when the formally required package was not selected.

## Research Questions

The thesis addresses three questions:

**RQ1.** Does a history-aware scheduler improve rule-based relevant-package coverage on unseen Systems compared with a current-only scheduler and fixed, cyclic, random, staleness, and frequency-matched policies?

**RQ2.** At thresholds selected for fixed validation false-alarm budgets, does adaptive package selection improve failure detection without receiving an unfair inspection or measurement budget?

**RQ3.** How stable are the results across acquisition order, detector family, failure mode, stochastic seed, and complete-System resampling?

RQ1 is primary because it directly evaluates the proposed next-Control decision. RQ2 and RQ3 determine whether a coverage improvement has practical meaning and whether it depends on one modelling choice.

## Scope

The study uses the two uploaded CSV files, AI4I 2020 and AI4I-PMDI. It reconstructs the complete sensor vector from AI4I 2020 and the System, Date, Diagnostic, and partial-acquisition structure from AI4I-PMDI. The published PMDI Control is used only for the initial audit. It is excluded from model input and policy training.

The primary order is parsed Date within System, with UDI as a deterministic tie-breaker. UDI order is a sensitivity analysis. The first inspection of every System uses a common Control-A warm-up and is not counted as a policy-controlled outcome. The analysis concerns binary failure detection and rule-based package coverage. Random Failures remain in binary detection metrics but have no designated package because the dataset does not define a causal sensor set for them.

The work does not claim that the System identities or elapsed times reproduce a real factory. AI4I is synthetic, and the closest audit explicitly warns that its time structure has limited physical meaning [@Lebbie2026]. The experiment also does not optimise maintenance intervals, spare-parts inventory, repair actions, or monetary loss. Those are important downstream decisions, but they require cost and intervention data that the benchmark does not contain.

## Significance of the Study

The study contributes at three levels. At the methodological level, it demonstrates how to evaluate a sensor-selection policy without allowing information from the same machine to cross training and test boundaries. Grouped evaluation is not an optional refinement when observations are nested within machines; it is part of the definition of generalisation [@Roberts2017].

At the empirical level, the study provides a direct test of a published future-work proposal. It introduces a frequency-matched control that preserves the history policy's exact A/B/C counts within each System. This comparison is important because a policy might appear better simply by favouring the most common required package. Shuffling the same actions breaks their timing while leaving package frequency and average sensor cost unchanged. Any remaining difference is evidence about conditional timing rather than package preference alone.

At the practical reasoning level, the study treats the acquisition schedule as a model decision. Many predictive-maintenance papers search for a better classifier after the dataset has already been fixed. In a resource-constrained inspection system, deciding what to measure may be as consequential as choosing the classifier. Work on adaptive missingness and incomplete sensor variables points in this direction, but the question is rarely isolated in an undergraduate-sized reproducible benchmark [@Pierros2024; @Josse2024].

The negative results are also useful. A history-aware policy may improve overall coverage while failing on a particular failure mode. Reporting that pattern prevents the thesis from turning an average improvement into an unsupported reliability claim. It also clarifies where a future model must improve: scheduling, detection, or both.

## Claimed Contribution and Novelty Boundary

The contribution is the implementation and grouped evaluation of a history-aware **next-Control selection policy** on AI4I-PMDI, with equal-frequency and equal-measurement-cost comparison. The supplied closest paper uses history to detect failures under an imposed schedule, but it does not let history choose the next schedule. Its Future Directions section proposes that step [@Lebbie2026]. The present work therefore has continuity with the reference study while producing a distinct decision system and outcome.

Novelty is claimed narrowly. The thesis does not claim to invent random forests, last-observation history, or adaptive sensing as general concepts. Random forests are established ensemble models [@Breiman2001], and recurrent models have long incorporated missingness and elapsed time [@Che2018]. The contribution lies in connecting these ideas to the specific unresolved scheduling problem, enforcing a defensible evaluation protocol, and showing what changes when action frequency is controlled.

No literature review can prove that no similar experiment has ever been attempted. The defensible statement is that the supplied AI4I-PMDI studies and the focused literature located for this thesis did not report the same history-aware next-Control experiment with System-grouped, frequency-matched evaluation. The final submission should retain this wording unless a later search identifies a closer work.

## Organisation of the Thesis

Chapter 2 reviews predictive maintenance, AI4I-based research, partial sensor acquisition, missing data, sequential history, leakage, class imbalance, and evaluation metrics. It concludes by locating the research gap. Chapter 3 presents the data audit, formal task, features, models, policies, splitting procedure, thresholds, outcomes, uncertainty analysis, and reproducibility controls. Chapter 4 reports the verified results, including primary comparisons, precision--recall behaviour, failure-mode differences, measurement cost, detector sensitivity, and order sensitivity. Chapter 5 answers the research questions, states the contribution and limitations, and outlines future work. The appendices provide the data dictionary, configurations, detailed results, verification evidence, and reproduction instructions.
