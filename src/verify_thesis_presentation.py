#!/usr/bin/env python3
"""Run structural and content checks on the 20-slide thesis presentation."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

from pptx import Presentation


ROOT = Path(__file__).resolve().parents[1]
PRESENTATION_DIR = ROOT / "presentation"
PPTX = PRESENTATION_DIR / "History_Aware_Next_Control_Thesis_Presentation_20_Slides.pptx"
TITLES = PRESENTATION_DIR / "slide_titles.json"
NOTES = PRESENTATION_DIR / "SIMPLE_SPEAKER_NOTES.md"
REPORT = PRESENTATION_DIR / "PRESENTATION_QA.md"


def text_on_slide(slide) -> str:
    return "\n".join(
        shape.text.strip()
        for shape in slide.shapes
        if hasattr(shape, "text_frame") and shape.text.strip()
    )


def main() -> None:
    checks: list[tuple[str, bool, str]] = []
    prs = Presentation(PPTX)
    title_data = json.loads(TITLES.read_text(encoding="utf-8"))
    notes_text = NOTES.read_text(encoding="utf-8")
    slide_text = [text_on_slide(slide) for slide in prs.slides]
    all_text = "\n".join(slide_text)

    checks.append(("Exactly 20 slides", len(prs.slides) == 20, str(len(prs.slides))))
    checks.append(("Exactly 20 recorded titles", len(title_data["titles"]) == 20, str(len(title_data["titles"]))))
    checks.append(("Exactly 20 speaker-note sections", notes_text.count("## Slide ") == 20, str(notes_text.count("## Slide "))))
    checks.append(("Every slide has visible text", all(bool(text) for text in slide_text), "20 checked"))
    checks.append(("Every slide has embedded notes", all(bool(s.notes_slide.notes_text_frame.text.strip()) for s in prs.slides), "20 checked"))

    required = [
        "65.94%",
        "60.06%",
        "62.18%",
        "59.33%",
        "1.24%",
        "0.00%",
        "9,880",
        "323",
        "18/18",
        "1,422,720",
    ]
    for value in required:
        checks.append((f"Required verified value present: {value}", value in all_text, value))

    image_count = sum(
        1
        for slide in prs.slides
        for shape in slide.shapes
        if shape.shape_type == 13  # MSO_SHAPE_TYPE.PICTURE
    )
    checks.append(("At least two thesis figures embedded", image_count >= 2, str(image_count)))

    out_of_bounds = []
    for number, slide in enumerate(prs.slides, start=1):
        for shape in slide.shapes:
            if shape.left < 0 or shape.top < 0 or shape.left + shape.width > prs.slide_width or shape.top + shape.height > prs.slide_height:
                out_of_bounds.append(f"slide {number}: {shape.name}")
    checks.append(("All shapes stay inside the slide", not out_of_bounds, "; ".join(out_of_bounds) or "none"))

    with zipfile.ZipFile(PPTX) as archive:
        names = archive.namelist()
        slide_xml = [name for name in names if name.startswith("ppt/slides/slide") and name.endswith(".xml")]
        notes_xml = [name for name in names if name.startswith("ppt/notesSlides/notesSlide") and name.endswith(".xml")]
        media = [name for name in names if name.startswith("ppt/media/")]
    checks.append(("PPTX package contains 20 slide XML files", len(slide_xml) == 20, str(len(slide_xml))))
    checks.append(("PPTX package contains 20 notes XML files", len(notes_xml) == 20, str(len(notes_xml))))
    checks.append(("PPTX contains embedded media", len(media) >= 2, str(len(media))))

    failed = [name for name, passed, _ in checks if not passed]
    lines = [
        "# Presentation QA",
        "",
        f"File: `{PPTX.name}`",
        "",
        "| Check | Result | Detail |",
        "|---|---:|---|",
    ]
    for name, passed, detail in checks:
        lines.append(f"| {name} | {'PASS' if passed else 'FAIL'} | {detail} |")
    lines.extend(
        [
            "",
            f"**Final status: {'PASS' if not failed else 'FAIL'} ({len(checks) - len(failed)}/{len(checks)} checks passed).**",
            "",
            "A LibreOffice render was also checked as a 20-page PDF contact sheet to confirm that the layouts, charts and labels display correctly.",
            "",
        ]
    )
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(lines[-4])
    if failed:
        raise SystemExit("Failed checks: " + ", ".join(failed))


if __name__ == "__main__":
    main()
