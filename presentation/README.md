# Thesis Presentation

This folder contains the final 20-slide presentation for the thesis **History-Aware Next-Control Selection Under Partial Sensor Acquisition**.

## Files

- `History_Aware_Next_Control_Thesis_Presentation_20_Slides.pptx` — the editable PowerPoint file.
- `History_Aware_Next_Control_Thesis_Presentation_20_Slides.pdf` — a 20-page viewing and printing copy.
- `SIMPLE_SPEAKER_NOTES.md` — an easy speaking guide for all 20 slides. The same notes are embedded inside the PowerPoint.
- `PRESENTATION_QA.md` — automated structure and content checks.
- `slide_titles.json` — the ordered list of slide titles used by the generator.

## Personal details to replace

On slide 1, replace:

- `[STUDENT NAME]`
- `[STUDENT ID]`
- `[SUPERVISOR NAME]`
- `[UNIVERSITY NAME]`

## Rebuild and verify

From the repository root:

```bash
.venv/bin/python src/make_thesis_presentation.py
.venv/bin/python src/verify_thesis_presentation.py
```

The deck uses simple English, a 16:9 layout, verified experiment results, two thesis graphs, and a clear beginning-to-end thesis-defense flow.

## Combined 25-slide version

The later combined version follows the requested academic order while retaining the clearest explanatory material from the original presentation. It has exactly 25 slides and no separate proposed-model or framework slide.

- `History_Aware_Next_Control_Combined_Thesis_Presentation_25_Slides.pptx` — editable combined presentation.
- `History_Aware_Next_Control_Combined_Thesis_Presentation_25_Slides.pdf` — viewing and printing copy.
- `COMBINED_25_SLIDE_SPEAKER_NOTES.md` — simple notes for every slide.
- `COMBINED_25_SLIDE_QA.md` — verification results.
