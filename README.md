# History-aware next-control thesis

This repository contains the reproducible experiment workspace for an undergraduate computer-science thesis on next-inspection sensor-package selection under partial acquisition. The study uses the synthetic AI4I 2020 and AI4I-PMDI benchmarks.

## Start here

- [Frozen experimental protocol](methodology/PROTOCOL.md)
- [Authoritative datasets](data/raw/README.md)
- [Core-paper catalog](references/core_papers/README.md)
- [Data audit](outputs/audit/data_audit.json)
- [Verified experiment findings](reports/EXPERIMENT_RESULTS.md)
- [Independent verification](outputs/verification/VERIFICATION.md)
- [Reproduction instructions](reports/REPRODUCIBILITY.md)
- [Complete 73-page thesis PDF](thesis_v1/build/History_Aware_Next_Control_Thesis_V1.pdf)
- [Editable thesis Word file](thesis_v1/build/History_Aware_Next_Control_Thesis_V1.docx)
- [Thesis Version 1 quality report](thesis_v1/build/THESIS_V1_QA.md)

## Workspace

| Path | Purpose |
|---|---|
| `data/raw/` | Immutable uploaded CSV files |
| `references/core_papers/` | Seven user-selected reference PDFs |
| `methodology/` | Prespecified research questions and protocol |
| `src/` | Auditable experiment and verification programs |
| `outputs/audit/` | Dataset integrity evidence |
| `outputs/runs/` | Fold assignments, thresholds and predictions |
| `outputs/tables/` | Thesis-ready result tables |
| `outputs/figures/` | Thesis-ready figures |
| `reports/` | Findings, verification and experiment status |
| `logs/` | Execution logs and environment records |

The published PMDI `Control` field is retained only for dataset auditing. Models receive independently reconstructed A/B/C views from the complete AI4I readings.

## Current status

The experiment stage is complete. The final run contains five grouped outer folds under Date and UDI acquisition orders, 30 seeds for each stochastic comparison, 1,422,720 saved row-level predictions, 20,000 System-bootstrap draws for primary uncertainty and seven thesis-ready figures in PNG and vector PDF formats. The independent verifier passed 18/18 checks, including an exact full reproduction.

The main supported result is a relevant-package coverage of 65.94% for history-aware scheduling, compared with 52.94% for current-only scheduling and 48.38% for a frequency-matched control. See the experiment report for uncertainty, detection metrics and limitations.

## Thesis Version 1

The complete initial thesis is stored in `thesis_v1/`. It contains front matter, five chapters, APA-style author--date citations, references, appendices, all verified tables and figures, editable Markdown sources, a PDF and a Word export. The PDF contains 73 A4 pages and is the authoritative rendered draft. Five placeholders remain for the student's and institution's personal information.

The thesis quality program passed 13/13 checks, including page length, chapter structure, 49 unique cited works, figure inclusion, headline-result reconciliation, retention of the zero-TWF-recall limitation and removal of provisional result values.
