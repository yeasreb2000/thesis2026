# Thesis Version 1

This directory contains the complete initial thesis draft titled:

> **History-Aware Next-Control Selection Under Partial Sensor Acquisition: A Grouped Evaluation on AI4I-PMDI**

## Finished files

- `build/History_Aware_Next_Control_Thesis_V1.pdf` — authoritative 73-page A4 draft.
- `build/History_Aware_Next_Control_Thesis_V1.docx` — editable Word export with seven embedded PNG figures.
- `build/THESIS_V1_QA.md` — human-readable 13-check quality report.
- `build/THESIS_V1_QA.json` — machine-readable quality results.

## Editable sources

- `front_matter.md` — title page, declarations, acknowledgements, abstract, lists, and abbreviations.
- `chapters/` — five thesis chapters.
- `appendices/appendices.md` — data dictionary, configurations, detailed results, verification, and checklist.
- `metadata.yaml` and `header.tex` — layout and PDF styling.
- `build.sh` — one-command PDF, DOCX, and QA build.

The bibliography and APA style are stored in `references/validated/`. The draft cites 49 unique works. The reference catalogue contains 50 records and persistent links, with five unique supplied PDFs retained locally.

## Personal information still required

Replace these placeholders before submission:

- `[STUDENT NAME]`
- `[STUDENT ID]`
- `[DEPARTMENT NAME]`
- `[UNIVERSITY NAME]`
- `[SUPERVISOR NAME]`

The university's exact declaration, certification, similarity-check, and software-assistance policies must also be confirmed by the student and supervisor.

## Rebuild

From the repository root:

```bash
bash thesis_v1/build.sh
```

The build fails if the PDF is not between 71 and 79 pages or if any automated thesis-quality check fails.
