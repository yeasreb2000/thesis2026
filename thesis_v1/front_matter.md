```{=latex}
\pagenumbering{roman}
\begin{titlepage}
\begin{center}
\vspace*{0.55in}
{\Large\bfseries HISTORY-AWARE NEXT-CONTROL SELECTION\\[0.15in]
UNDER PARTIAL SENSOR ACQUISITION:\\[0.15in]
A GROUPED EVALUATION ON AI4I-PMDI\par}
\vspace{0.8in}
{\large A Thesis Submitted in Partial Fulfilment of the Requirements\\
for the Degree of Bachelor of Science in Computer Science\par}
\vspace{0.75in}
{\large by\par}
\vspace{0.2in}
{\large\placeholder{STUDENT NAME}\par}
{\large Student ID: \placeholder{STUDENT ID}\par}
\vfill
{\large Department of \placeholder{DEPARTMENT NAME}\par}
{\large\placeholder{UNIVERSITY NAME}\par}
\vspace{0.35in}
{\large Supervisor: \placeholder{SUPERVISOR NAME}\par}
\vspace{0.35in}
{\large November 2026\par}
\end{center}
\end{titlepage}

\chapter*{Declaration}
\addcontentsline{toc}{chapter}{Declaration}
I declare that this thesis is an original account of the work described herein, except where the ideas, data, software, or words of other authors are acknowledged through citation. The experimental records, analysis programs, and generated outputs are retained in the accompanying repository. This Version 1 draft must be reviewed by the student and supervisor before formal submission. Any institutional declaration concerning the use of computational or generative tools should be inserted here in the wording required by the university.

\vspace{0.7in}
\noindent Student: \placeholder{STUDENT NAME}\hfill Signature: \rule{1.8in}{0.4pt}

\vspace{0.4in}
\noindent Date: \rule{1.8in}{0.4pt}

\clearpage
\chapter*{Supervisor's Certification}
\addcontentsline{toc}{chapter}{Supervisor's Certification}
This is to certify that the thesis entitled \emph{History-Aware Next-Control Selection Under Partial Sensor Acquisition: A Grouped Evaluation on AI4I-PMDI} was prepared by \placeholder{STUDENT NAME} under my supervision and is suitable for examination, subject to the regulations of \placeholder{UNIVERSITY NAME}.

\vspace{0.8in}
\noindent Supervisor: \placeholder{SUPERVISOR NAME}

\vspace{0.4in}
\noindent Signature: \rule{1.8in}{0.4pt}\hfill Date: \rule{1.5in}{0.4pt}

\clearpage
\chapter*{Acknowledgements}
\addcontentsline{toc}{chapter}{Acknowledgements}
I am grateful to my supervisor, \placeholder{SUPERVISOR NAME}, for guidance on the scope, argument, and presentation of this work. I also acknowledge the researchers who made the AI4I 2020 and AI4I-PMDI datasets available, and the authors whose audit of hidden faults motivated the research question. The open-source Python, scikit-learn, XGBoost, pandas, NumPy, and Matplotlib communities provided the software foundation for the experiments. Personal acknowledgements may be added here before submission.

\clearpage
\chapter*{Abstract}
\addcontentsline{toc}{chapter}{Abstract}
\begin{singlespace}\small
Predictive-maintenance systems often assume that all useful sensors are available at every inspection. The AI4I-PMDI benchmark challenges that assumption by exposing one of three sensor packages, called Controls A, B, and C. Its published schedule, however, places deterministic failures under the package that contains the sensors used by the corresponding failure rule. A recent audit identified the selection of the next Control from machine history as an open direction. This thesis implements and evaluates that proposal.

The experiment pairs AI4I-PMDI with the complete AI4I 2020 measurements, reconstructs leakage-free partial views, and trains a history-aware policy to choose the next Control for each machine. Complete Systems, rather than individual records, are separated through five-fold grouped evaluation. Alarm thresholds are selected from validation normals at fixed false-positive-rate budgets. The policy is compared with a current-only scheduler, Fixed A/B/C, round-robin, uniform-random, staleness, and within-System frequency-matched schedules. The primary outcome is coverage of the rule-relevant package among heat-dissipation, power, overstrain, and tool-wear failures. Detection metrics, measurement cost, alternative acquisition order, detector families, failure modes, and complete-System bootstrap uncertainty are also reported.

Across 9,880 out-of-fold inspections, the history-aware scheduler selected the relevant package for 213 of 323 designated failures (65.94\%). Current-only scheduling reached 52.94\%, while a frequency-matched schedule with identical package counts and mean sensor cost reached 48.38\%. The paired coverage improvements were 12.91 percentage points over current-only and 17.71 points over frequency matching. At the primary threshold, deterministic-failure recall was 60.06\%, precision was 62.18\%, F1 was 59.33\%, and the test false-positive rate was 1.24\%. The result persisted under UDI ordering, although its magnitude decreased. Performance was uneven by failure mode: no tool-wear failures were detected at the primary threshold, and the recall advantage over Fixed C was uncertain at System level.

The contribution is therefore bounded but clear. Within this synthetic benchmark, recent machine history improves the timing of sensor-package selection beyond package frequency alone. It does not establish universal fault-detection superiority or deployment readiness. The study provides a reproducible baseline, identifies detector limitations, and shows how adaptive inspection policies can be evaluated without record-level leakage.

\noindent\textbf{Keywords:} predictive maintenance; partial sensor acquisition; adaptive inspection; machine history; missing data; imbalanced classification; grouped cross-validation.
\end{singlespace}

\clearpage
\tableofcontents
\clearpage
\listoffigures
\addcontentsline{toc}{chapter}{List of Figures}
\clearpage
\listoftables
\addcontentsline{toc}{chapter}{List of Tables}
\clearpage

\chapter*{List of Abbreviations}
\addcontentsline{toc}{chapter}{List of Abbreviations}
\begin{longtable}{>{\bfseries}p{1.25in}p{4.8in}}
AI & Artificial intelligence \\
AI4I & Artificial Intelligence for Industries \\
AI4I-PMDI & AI4I Predictive Maintenance Dataset with Irregularities \\
AP & Average Precision \\
CI & Confidence interval \\
CV & Cross-validation \\
FN & False negative \\
FP & False positive \\
FPR & False-positive rate \\
HDF & Heat Dissipation Failure \\
IIoT & Industrial Internet of Things \\
LOCF & Last observation carried forward \\
ML & Machine learning \\
OSF & Overstrain Failure \\
PdM & Predictive maintenance \\
PMDI & Predictive maintenance dataset with industrial irregularities \\
PR & Precision--recall \\
PWF & Power Failure \\
RF & Random forest \\
ROC & Receiver operating characteristic \\
SHAP & SHapley Additive exPlanations \\
TN & True negative \\
TP & True positive \\
TWF & Tool Wear Failure \\
UDI & Unique data identifier \\
XAI & Explainable artificial intelligence \\
\end{longtable}

\clearpage
\pagenumbering{arabic}
\setcounter{page}{1}
```
