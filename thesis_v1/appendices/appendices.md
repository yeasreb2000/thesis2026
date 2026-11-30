```{=latex}
\clearpage
\appendix
```

# Data Dictionary and Audit Detail

## Source Variables

```{=latex}
\begin{longtable}{p{1.45in}p{1.15in}p{3.95in}}
\caption{Variables used from the paired datasets}\label{tab:data-dictionary}\\
\toprule
Variable & Source & Meaning and use \\
\midrule
\endfirsthead
\toprule
Variable & Source & Meaning and use \\
\midrule
\endhead
UDI & Both & Unique row identifier used for one-to-one pairing and deterministic tie-breaking. \\
Product ID & Both & Product identifier; checked for equality but excluded from model input. \\
Type & Both & Product quality category L, M, or H; encoded by three indicators. \\
Air temperature & AI4I & Complete temperature in kelvin; observed only under reconstructed Control A. \\
Process temperature & AI4I & Complete process temperature in kelvin; observed under A. \\
Rotational speed & AI4I & Rotational speed in rpm; observed under A and B. \\
Torque & AI4I & Torque in Nm; observed under B and C. \\
Tool wear & AI4I & Accumulated tool wear in minutes; observed under C. \\
Machine failure & AI4I & Original binary target; retained for audit only. \\
System & PMDI & Group and sequence identifier; the indivisible split unit. \\
Date & PMDI & Timestamp used for primary within-System order. \\
Control & PMDI & Published A/B/C package; used only for audit, never as a generated policy input. \\
Diagnostic & PMDI & No failure, HDF, PWF, OSF, TWF, or Random Failures; defines study labels. \\
failure\_all & Derived & One for any Diagnostic other than No failure. \\
failure\_deterministic & Derived & One for HDF, PWF, OSF, or TWF. \\
required\_control & Derived & A for HDF, B for PWF, C for OSF/TWF, N otherwise. \\
position & Derived & Zero-based inspection index within the selected System order. \\
tie\_with\_previous & Derived & Indicates equal Date to the immediately preceding row of the same System. \\
\bottomrule
\end{longtable}
```

## Audit Summary

```{=latex}
\begin{table}[H]
\centering
\caption{Dataset-integrity audit}
\label{tab:audit-summary}
\begin{tabular}{lr}
\toprule
Check & Result \\
\midrule
Paired rows & 10,000 \\
Unique UDI values & 10,000 \\
Systems & 120 \\
Product ID mismatches & 0 \\
Type mismatches & 0 \\
Observed sensor cells & 23,437 \\
Missing sensor cells & 26,563 \\
Observed-value mismatches & 0 \\
Control-mask mismatches & 0 \\
All failures & 348 \\
Deterministic failures & 329 \\
Random Failures & 19 \\
Rows at shared System timestamps & 6 \\
\bottomrule
\end{tabular}
\end{table}
```

The AI4I Machine failure flag contains 339 positives and differs from the PMDI-derived binary Diagnostic on 27 rows. The study uses Diagnostic because it is the target attached to the partial-acquisition extension. The discrepancy is retained in the audit rather than silently reconciled.

## Published Control by Diagnostic

```{=latex}
\begin{table}[H]
\centering
\caption{Published AI4I-PMDI Control counts by Diagnostic}
\label{tab:published-control}
\begin{tabular}{lrrr}
\toprule
Diagnostic & A & B & C \\
\midrule
Heat Dissipation Failure & 106 & 0 & 0 \\
Power Failure & 0 & 83 & 0 \\
Overstrain Failure & 0 & 0 & 98 \\
Tool Wear Failure & 0 & 0 & 42 \\
Random Failures & 4 & 8 & 7 \\
No failure & 3,327 & 3,151 & 3,174 \\
\bottomrule
\end{tabular}
\end{table}
```

# Model, Policy, and Threshold Specifications

## Prespecified Models

```{=latex}
\begin{longtable}{p{1.25in}p{5.3in}}
\caption{Fixed model configurations}\label{tab:model-config}\\
\toprule
Model & Configuration \\
\midrule
\endfirsthead
\toprule
Model & Configuration \\
\midrule
\endhead
History RF scheduler & 200 trees; minimum leaf 3; square-root features; balanced-subsample class weights; seed 7070; 31 inputs. \\
Current RF scheduler & Same family and hyperparameters; seed 7071; 16 inputs. \\
History XGBoost scheduler & 300 trees; depth 4; learning rate 0.05; subsample 0.8; column subsample 0.8; balanced sample weights; seed 7070. \\
RF detector & 300 trees; minimum leaf 2; square-root features; balanced-subsample weights; seed 2026. \\
Logistic detector & StandardScaler; balanced weights; $C=1$; maximum 2,000 iterations; seed 2026. \\
Decision-tree detector & Maximum depth 8; minimum leaf 3; balanced weights; seed 2026. \\
XGBoost detector & 500 trees; depth 4; learning rate 0.05; row and column subsample 0.8; negative/positive scale weight; seed 2026. \\
\bottomrule
\end{longtable}
```

## Sequential Policy Algorithm

The deployable history policy can be expressed as the following procedure.

```{=latex}
\begin{enumerate}[leftmargin=0.35in]
\item Initialise the selected Control of the first inspection of every System to A.
\item Initialise the last value of each sensor to the fitting median, its unseen flag to one, and its last-observed position to absent.
\item At inspection $t$, build the 16-feature current view from the selected Control.
\item Append, for each sensor, the last earlier observed value, unseen flag, and $\log(1+\text{age})$.
\item Obtain four scheduler probabilities for next-required A, B, C, and N.
\item Select the largest probability among A, B, and C for inspection $t+1$.
\item Update only the history values exposed by the Control used at $t$.
\item Continue until the last inspection of that System; never carry state between Systems.
\end{enumerate}
```

The N class is a training target, not a “skip inspection” action. Every scored row receives one of A, B, or C so that policies have the same number of inspections.

## Stochastic Seeds

Training-history schedules use seeds 7000--7004. Uniform test policies use 9000--9029. Within-System frequency-matched shuffles use 10000--10029, combined with System identifiers to create independent deterministic streams. Global-matched shuffles use 11000--11029. The fixed seed list prevents selective reporting of favourable random schedules.

## Tie-Aware Threshold Rule

Suppose validation normal scores sorted from largest to smallest are $s_{(1)},\ldots,s_{(n)}$, and $k=\lfloor\alpha n\rfloor$. The threshold must satisfy

$$
\sum_{i=1}^{n}I(s_i\ge\tau)\le k.
$$

If a tied score group would exceed $k$, the threshold is moved above that group. This can produce fewer false alarms than the nominal allowance. Test alarms use $I(s_i\ge\tau)$; the threshold is never adjusted after test labels are known.

# Detailed Experimental Results

## History Policy by Outer Fold

```{=latex}
\begin{table}[H]
\centering
\caption{Date-order history results by outer fold}
\label{tab:fold-results}
\small
\begin{tabular}{rrrrrrrr}
\toprule
Fold & Scored & Det. failures & Covered & Detected & False alarms & Coverage & Recall \\
\midrule
1 & 1,927 & 61 & 40 & 40 & 20 & 65.57\% & 65.57\% \\
2 & 1,987 & 67 & 37 & 31 & 29 & 55.22\% & 46.27\% \\
3 & 1,985 & 62 & 35 & 34 & 21 & 56.45\% & 54.84\% \\
4 & 1,924 & 64 & 53 & 43 & 21 & 82.81\% & 67.19\% \\
5 & 2,057 & 69 & 48 & 46 & 27 & 69.57\% & 66.67\% \\
\midrule
Pooled & 9,880 & 323 & 213 & 194 & 118 & 65.94\% & 60.06\% \\
\bottomrule
\end{tabular}
\end{table}
```

The variation across folds motivates System-level uncertainty. Fold 4 has much higher coverage than Folds 2 and 3, even though each fold contains a similar number of designated failures.

## False-Alarm Budgets

```{=latex}
\begin{table}[H]
\centering
\caption{History policy across validation FPR budgets}
\label{tab:budget-detail}
\begin{tabular}{rrrrrr}
\toprule
Validation target & Test FPR & Det. recall & All recall & Precision & F1 \\
\midrule
0.5\% & 0.46\% & 48.61\% & 45.91\% & 78.11\% & 57.83\% \\
1.0\% & 1.24\% & 60.06\% & 56.73\% & 62.18\% & 59.33\% \\
2.0\% & 2.12\% & 65.63\% & 61.99\% & 51.21\% & 56.08\% \\
5.0\% & 5.62\% & 73.99\% & 70.47\% & 31.02\% & 43.07\% \\
\bottomrule
\end{tabular}
\end{table}
```

## Primary Bootstrap Intervals

```{=latex}
\begin{table}[H]
\centering
\caption{Primary point estimates and 95\% System-bootstrap intervals}
\label{tab:bootstrap-rates}
\small
\begin{tabular}{lrrrr}
\toprule
Policy & Coverage & 95\% CI & Det. recall & 95\% CI \\
\midrule
History-aware & 65.94\% & 58.82--72.08\% & 60.06\% & 52.47--66.98\% \\
Current-only & 52.94\% & 46.99--58.82\% & 48.92\% & 43.33--54.44\% \\
Frequency-matched & 48.38\% & 40.39--55.06\% & 50.81\% & 42.50--58.62\% \\
Fixed C & 43.34\% & 35.08--53.70\% & 50.15\% & 41.30--60.38\% \\
Uniform random & 33.05\% & 32.09--34.01\% & 39.46\% & 35.92--42.88\% \\
Round-robin & 39.01\% & 34.74--43.32\% & 40.25\% & 35.84--44.91\% \\
Staleness & 36.22\% & 30.79--41.38\% & 40.87\% & 35.02--46.22\% \\
\bottomrule
\end{tabular}
\end{table}
```

# Verification and Reproduction Evidence

## Automated Verification Matrix

```{=latex}
\begin{longtable}{p{2.1in}p{0.6in}p{3.65in}}
\caption{Independent verification checks}\label{tab:verification}\\
\toprule
Check & Status & Evidence \\
\midrule
\endfirsthead
\toprule
Check & Status & Evidence \\
\midrule
\endhead
Data audit & Pass & Pairing, labels, masks, and observed values reconcile. \\
AI4I input hash & Pass & Matches the frozen SHA-256 digest. \\
AI4I-PMDI input hash & Pass & Matches the frozen SHA-256 digest. \\
Completed run & Pass & Five folds under Date and UDI orders. \\
Runner source hash & Pass & Matches the final manifest. \\
Common-code source hash & Pass & Matches the final manifest. \\
Grouped partitions & Pass & Every System has one role per fold and one outer-test appearance. \\
Validation FPR budgets & Pass & All 4,080 thresholds respect tied-score allowances. \\
Prediction controls & Pass & All 1,422,720 saved actions are A, B, or C. \\
OOF completeness & Pass & Every saved policy/model combination has 9,880 predictions. \\
Unique identity & Pass & No UDI duplication within a combination. \\
Policy invariants & Pass & Fixed actions are constant; oracle covers all designated failures. \\
Prediction reconciliation & Pass & 2,880 saved evaluations independently recomputed. \\
System reconciliation & Pass & 990 policy/fold/seed groups match fold totals. \\
Primary denominator & Pass & 9,880 rows, 342 failures, 323 designated failures. \\
Timestamp flags & Pass & Three tied-transition outcomes identified. \\
Stochastic replication & Pass & All three stochastic policy families use seeds 0--29. \\
Exact full reproduction & Pass & Every final artifact and 1,422,720 prediction rows match. \\
\bottomrule
\end{longtable}
```

## Repository Artifact Map

```{=latex}
\begin{longtable}{p{2.25in}p{4.2in}}
\caption{Reproducibility artifacts}\label{tab:artifacts}\\
\toprule
Path & Purpose \\
\midrule
\endfirsthead
\toprule
Path & Purpose \\
\midrule
\endhead
`data/raw/` & Authoritative uploaded CSVs and documented hashes. \\
`references/core\_papers/` & Seven supplied PDFs, including preserved duplicates. \\
`references/validated/` & APA style, bibliography, link catalogue, and five unique core PDFs. \\
`methodology/PROTOCOL.md` & Frozen experiment protocol and claim boundary. \\
`src/audit\_data.py` & Pairing, mask, label, and ordering audit. \\
`src/common.py` & Feature, sequence, model, and policy utilities. \\
`src/run\_experiments.py` & Outer folds, thresholds, metrics, and saved predictions. \\
`src/verify\_results.py` & Independent artifact reconciliation. \\
`src/analyze\_results.py` & Bootstrap, sensitivity, and thesis tables. \\
`src/make\_figures.py` & Thesis-ready PNG and vector-PDF figures. \\
`outputs/runs/final/` & Final splits, thresholds, metrics, predictions, and manifest. \\
`outputs/verification/` & Verification report and exact-reproduction evidence. \\
`outputs/tables/` & CSV tables used in Chapters 3--5 and appendices. \\
`outputs/figures/` & Seven analytical figures in PNG and PDF. \\
`thesis\_v1/` & Editable source, build script, PDF, and DOCX outputs. \\
\bottomrule
\end{longtable}
```

## Reproduction Commands

Run the following commands from the repository root. The experiment runner refuses to overwrite an existing output directory, so a new path should be used for an additional reproduction.

```text
python -m venv --system-site-packages .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python src/audit_data.py
.venv/bin/python src/run_experiments.py \
  --output outputs/runs/new_reproduction --orders date udi
.venv/bin/python src/verify_results.py \
  --source outputs/runs/new_reproduction \
  --destination outputs/verification_new
.venv/bin/python src/analyze_results.py
MPLCONFIGDIR=/tmp/thesis-matplotlib \
  .venv/bin/python src/make_figures.py
```

## Thesis Build Command

The Version 1 PDF and editable Word file are built from the same Markdown sources and bibliography. APA citations are rendered by Pandoc's cite processor using the official APA CSL file retained in `references/validated/apa.csl`.

```text
bash thesis_v1/build.sh
```

# Version 1 Submission Checklist

The following items require human completion before institutional submission:

1. Replace every bracketed personal or institutional placeholder.
2. Insert the university's required declaration, certification, and ethics wording.
3. Confirm the exact title with the supervisor.
4. Open every DOI or repository URL from an unrestricted browser and resolve any metadata discrepancy.
5. Confirm that the university accepts APA 7 and the page layout used here.
6. Read the complete thesis aloud or line by line for voice, terminology, and accidental repetition.
7. Check every table and figure against its CSV source.
8. Run the university-approved similarity checker; review matches rather than relying on a percentage alone.
9. Disclose software and generative assistance according to university policy.
10. Incorporate supervisor comments without changing the locked results unless a documented new experiment is run.
11. Update the page number in the contents, figure, and table lists by rebuilding the PDF.
12. Archive the final source, datasets, environment details, and commit identifier submitted for examination.

This checklist is part of the draft because technical reproducibility does not replace academic responsibility. The student remains responsible for the final claims, citations, and compliance decisions.
