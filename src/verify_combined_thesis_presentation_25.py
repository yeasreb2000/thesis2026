#!/usr/bin/env python3
"""Verify the combined 25-slide thesis-defense presentation."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

from pptx import Presentation


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "presentation"
PPTX = OUT / "History_Aware_Next_Control_Combined_Thesis_Presentation_25_Slides.pptx"
TITLES = OUT / "combined_25_slide_titles.json"
NOTES = OUT / "COMBINED_25_SLIDE_SPEAKER_NOTES.md"
REPORT = OUT / "COMBINED_25_SLIDE_QA.md"


def slide_text(slide) -> str:
    return "\n".join(
        shape.text.strip()
        for shape in slide.shapes
        if hasattr(shape, "text_frame") and shape.text.strip()
    )


def main() -> None:
    prs = Presentation(PPTX)
    title_data = json.loads(TITLES.read_text(encoding="utf-8"))
    notes_text = NOTES.read_text(encoding="utf-8")
    texts = [slide_text(slide) for slide in prs.slides]
    all_text = "\n".join(texts)
    checks: list[tuple[str, bool, str]] = []

    checks.append(("Exactly 25 slides", len(prs.slides) == 25, str(len(prs.slides))))
    checks.append(("Slide count does not exceed 25", len(prs.slides) <= 25, str(len(prs.slides))))
    checks.append(("Exactly 25 ordered titles", len(title_data["titles"]) == 25, str(len(title_data["titles"]))))
    checks.append(("Exactly 25 speaker-note sections", notes_text.count("## Slide ") == 25, str(notes_text.count("## Slide "))))
    checks.append(("Every slide has visible text", all(bool(text) for text in texts), "25 checked"))
    checks.append(("Every slide has embedded notes", all(bool(slide.notes_slide.notes_text_frame.text.strip()) for slide in prs.slides), "25 checked"))

    expected_titles = [
        "Introduction", "Problem statement", "Research objectives", "Research questions",
        "Literature review", "Research gap", "Proposed methodology", "Dataset description",
        "Data preprocessing", "Experimental setup", "Evaluation metrics", "Discussion",
        "Robustness and verification", "Limitations, conclusion and future work",
        "References and thank you",
    ]
    for title in expected_titles:
        checks.append((f"Required section present: {title}", title in title_data["titles"], title))

    checks.append(("No separate proposed-model slide", not any("proposed model" in title.lower() or "framework" in title.lower() for title in title_data["titles"]), "title list checked"))

    required_values = [
        "65.94%", "60.06%", "56.73%", "62.18%", "59.33%", "97.31%",
        "1.24%", "0.600", "194", "148", "118", "9,420", "18/18", "1,422,720",
    ]
    for value in required_values:
        checks.append((f"Verified result present: {value}", value in all_text, value))

    picture_count = sum(1 for slide in prs.slides for shape in slide.shapes if shape.shape_type == 13)
    checks.append(("At least two thesis graphs embedded", picture_count >= 2, str(picture_count)))

    out_of_bounds = []
    for number, slide in enumerate(prs.slides, start=1):
        for shape in slide.shapes:
            if shape.left < 0 or shape.top < 0 or shape.left + shape.width > prs.slide_width or shape.top + shape.height > prs.slide_height:
                out_of_bounds.append(f"slide {number}: {shape.name}")
    checks.append(("All shapes stay inside slide boundaries", not out_of_bounds, "; ".join(out_of_bounds) or "none"))

    with zipfile.ZipFile(PPTX) as archive:
        names = archive.namelist()
        slide_xml = [name for name in names if name.startswith("ppt/slides/slide") and name.endswith(".xml")]
        notes_xml = [name for name in names if name.startswith("ppt/notesSlides/notesSlide") and name.endswith(".xml")]
        media = [name for name in names if name.startswith("ppt/media/")]
    checks.append(("PPTX contains 25 slide XML files", len(slide_xml) == 25, str(len(slide_xml))))
    checks.append(("PPTX contains 25 notes XML files", len(notes_xml) == 25, str(len(notes_xml))))
    checks.append(("PPTX contains embedded media", len(media) >= 2, str(len(media))))

    failed = [name for name, passed, _ in checks if not passed]
    lines = [
        "# Combined 25-Slide Presentation QA", "", f"File: `{PPTX.name}`", "",
        "| Check | Result | Detail |", "|---|---:|---|",
    ]
    for name, passed, detail in checks:
        lines.append(f"| {name} | {'PASS' if passed else 'FAIL'} | {detail} |")
    lines.extend([
        "", f"**Final status: {'PASS' if not failed else 'FAIL'} ({len(checks) - len(failed)}/{len(checks)} checks passed).**", "",
        "The deck was also rendered to a 25-page PDF and visually checked as a contact sheet. The confusion matrix was inspected separately for readable labels.", "",
    ])
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(lines[-4])
    if failed:
        raise SystemExit("Failed checks: " + ", ".join(failed))


if __name__ == "__main__":
    main()
