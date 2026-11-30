"""Build the exactly 20-slide undergraduate thesis presentation."""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "presentation"
PPTX = OUT / "History_Aware_Next_Control_Thesis_Presentation_20_Slides.pptx"

W = 13.333
H = 7.5

NAVY = "17365D"
BLUE = "2F75B5"
LIGHT_BLUE = "DCEAF7"
TEAL = "2A9D8F"
LIGHT_TEAL = "DDF2EE"
ORANGE = "F28E2B"
LIGHT_ORANGE = "FCE9D4"
PURPLE = "8064A2"
RED = "C94C4C"
GREEN = "4F9D69"
GRAY = "667085"
MID_GRAY = "D0D5DD"
LIGHT = "F6F8FB"
WHITE = "FFFFFF"
BLACK = "17202A"


def rgb(value: str) -> RGBColor:
    return RGBColor.from_string(value)


def set_bg(slide, color: str = LIGHT) -> None:
    background = slide.background
    background.fill.solid()
    background.fill.fore_color.rgb = rgb(color)


def add_text(
    slide,
    text: str,
    x: float,
    y: float,
    w: float,
    h: float,
    size: int = 20,
    color: str = BLACK,
    bold: bool = False,
    align=PP_ALIGN.LEFT,
    font: str = "Aptos",
    valign=MSO_ANCHOR.TOP,
    margin: float = 0.04,
):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = Inches(margin)
    frame.margin_right = Inches(margin)
    frame.margin_top = Inches(margin)
    frame.margin_bottom = Inches(margin)
    frame.vertical_anchor = valign
    paragraph = frame.paragraphs[0]
    paragraph.text = text
    paragraph.alignment = align
    paragraph.space_after = Pt(0)
    run = paragraph.runs[0]
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = rgb(color)
    return box


def add_rich_lines(slide, lines, x, y, w, h, size=20, color=BLACK, gap=7):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = Inches(0.06)
    frame.margin_right = Inches(0.06)
    frame.margin_top = Inches(0.04)
    for index, line in enumerate(lines):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        if isinstance(line, tuple):
            text, line_color, bold = line
        else:
            text, line_color, bold = line, color, False
        paragraph.text = text
        paragraph.space_after = Pt(gap)
        paragraph.level = 0
        for run in paragraph.runs:
            run.font.name = "Aptos"
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.color.rgb = rgb(line_color)
    return box


def add_box(slide, x, y, w, h, fill=WHITE, line=MID_GRAY, radius=True, shadow=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(fill)
    shape.line.color.rgb = rgb(line)
    shape.line.width = Pt(1)
    if shadow:
        shape.shadow.inherit = True
    return shape


def add_card(slide, title, body, x, y, w, h, accent=BLUE, title_size=19, body_size=16):
    add_box(slide, x, y, w, h, WHITE, "E4E7EC")
    accent_shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(0.09), Inches(h)
    )
    accent_shape.fill.solid()
    accent_shape.fill.fore_color.rgb = rgb(accent)
    accent_shape.line.fill.background()
    add_text(slide, title, x + 0.25, y + 0.18, w - 0.42, 0.38, title_size, accent, True)
    add_text(slide, body, x + 0.25, y + 0.67, w - 0.42, h - 0.82, body_size, BLACK)


def add_footer(slide, number: int, source: str | None = None) -> None:
    slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.35), Inches(7.1), Inches(12.65), Inches(0.012)
    ).fill.solid()
    line = slide.shapes[-1]
    line.fill.fore_color.rgb = rgb("D9DEE7")
    line.line.fill.background()
    add_text(
        slide,
        "History-Aware Next-Control Selection",
        0.45,
        7.15,
        5.0,
        0.22,
        9,
        GRAY,
    )
    if source:
        add_text(slide, source, 5.0, 7.15, 6.9, 0.22, 8, GRAY, align=PP_ALIGN.RIGHT)
    add_text(slide, str(number), 12.25, 7.13, 0.55, 0.24, 10, NAVY, True, PP_ALIGN.RIGHT)


def add_title(slide, title: str, number: int, subtitle: str | None = None, source=None):
    set_bg(slide)
    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(W), Inches(0.12)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = rgb(TEAL)
    bar.line.fill.background()
    add_text(slide, title, 0.55, 0.35, 12.1, 0.55, 27, NAVY, True)
    if subtitle:
        add_text(slide, subtitle, 0.58, 0.92, 11.9, 0.36, 13, GRAY)
    add_footer(slide, number, source)


def add_pill(slide, text, x, y, w, fill=LIGHT_BLUE, color=NAVY, size=14):
    shape = add_box(slide, x, y, w, 0.42, fill, fill)
    shape.adjustments[0] = 0.5
    add_text(slide, text, x, y + 0.03, w, 0.28, size, color, True, PP_ALIGN.CENTER)


def add_picture_contain(slide, path: Path, x, y, w, h):
    with Image.open(path) as image:
        iw, ih = image.size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    left = x + (w - pw) / 2
    top = y + (h - ph) / 2
    return slide.shapes.add_picture(
        str(path), Inches(left), Inches(top), Inches(pw), Inches(ph)
    )


def add_arrow(slide, x1, y1, x2, y2, color=GRAY, width=2):
    connector = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2)
    )
    connector.line.color.rgb = rgb(color)
    connector.line.width = Pt(width)
    connector.line.end_arrowhead = True
    return connector


def add_horizontal_bars(slide, labels, values, colors, x, y, w, h, max_value=0.75):
    row_h = h / len(labels)
    label_w = 2.35
    plot_w = w - label_w - 0.8
    for index, (label, value, color) in enumerate(zip(labels, values, colors, strict=True)):
        yy = y + index * row_h
        add_text(slide, label, x, yy + 0.05, label_w - 0.08, row_h - 0.08, 16, BLACK, index == 0, PP_ALIGN.RIGHT)
        track = add_box(slide, x + label_w, yy + 0.1, plot_w, 0.38, "E8ECF2", "E8ECF2", radius=False)
        track.line.fill.background()
        bar_w = plot_w * value / max_value
        bar = add_box(slide, x + label_w, yy + 0.1, bar_w, 0.38, color, color, radius=False)
        bar.line.fill.background()
        add_text(
            slide,
            f"{value * 100:.2f}%",
            x + label_w + bar_w + 0.12,
            yy + 0.06,
            0.72,
            0.35,
            14,
            color,
            True,
        )


def add_metric_card(slide, title, value, meaning, x, y, w, accent):
    add_box(slide, x, y, w, 1.62, WHITE, "E4E7EC")
    add_text(slide, title, x + 0.18, y + 0.13, w - 0.36, 0.28, 15, accent, True)
    add_text(slide, value, x + 0.18, y + 0.49, w - 0.36, 0.48, 28, NAVY, True)
    add_text(slide, meaning, x + 0.18, y + 1.03, w - 0.36, 0.42, 12, GRAY)


def make_presentation() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    prs = Presentation()
    prs.slide_width = Inches(W)
    prs.slide_height = Inches(H)
    blank = prs.slide_layouts[6]

    titles: list[str] = []

    # 1 — Title
    slide = prs.slides.add_slide(blank)
    set_bg(slide, NAVY)
    slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.22), Inches(H)
    ).fill.solid()
    slide.shapes[-1].fill.fore_color.rgb = rgb(TEAL)
    slide.shapes[-1].line.fill.background()
    add_pill(slide, "UNDERGRADUATE THESIS PRESENTATION", 0.85, 0.65, 3.45, LIGHT_TEAL, TEAL, 13)
    add_text(
        slide,
        "History-Aware Next-Control Selection",
        0.85,
        1.45,
        11.6,
        0.8,
        34,
        WHITE,
        True,
    )
    add_text(
        slide,
        "Under Partial Sensor Acquisition",
        0.85,
        2.35,
        11.2,
        0.55,
        27,
        "D6E4F2",
        False,
    )
    add_text(
        slide,
        "A grouped evaluation on AI4I-PMDI",
        0.88,
        3.05,
        10.4,
        0.45,
        19,
        "A8C6DF",
    )
    add_box(slide, 0.85, 4.05, 5.2, 1.35, "21466F", "31577E")
    add_text(slide, "Presenter", 1.12, 4.28, 1.1, 0.28, 13, "A8C6DF", True)
    add_text(slide, "[STUDENT NAME]", 1.12, 4.64, 4.55, 0.38, 22, WHITE, True)
    add_text(slide, "ID: [STUDENT ID]", 1.12, 5.05, 4.55, 0.26, 14, "D6E4F2")
    add_box(slide, 6.35, 4.05, 5.65, 1.35, "21466F", "31577E")
    add_text(slide, "Supervisor", 6.62, 4.28, 1.3, 0.28, 13, "A8C6DF", True)
    add_text(slide, "[SUPERVISOR NAME]", 6.62, 4.64, 4.95, 0.38, 21, WHITE, True)
    add_text(slide, "[UNIVERSITY NAME]", 6.62, 5.05, 4.95, 0.26, 14, "D6E4F2")
    add_text(slide, "November 2026", 0.88, 6.75, 3.2, 0.28, 13, "A8C6DF")
    add_text(slide, "1 / 20", 11.55, 6.75, 0.9, 0.28, 13, "A8C6DF", True, PP_ALIGN.RIGHT)
    titles.append("Title")

    # 2 — Abstract
    slide = prs.slides.add_slide(blank)
    add_title(slide, "The study in one minute", 2, "A simple version of the thesis abstract")
    add_card(
        slide,
        "Problem",
        "Only some sensors are measured at each inspection. The wrong sensor package may hide a fault.",
        0.65,
        1.45,
        3.72,
        2.0,
        RED,
    )
    add_card(
        slide,
        "Solution",
        "Use the machine's recent history to choose Control A, B, or C for the next inspection.",
        4.8,
        1.45,
        3.72,
        2.0,
        TEAL,
    )
    add_card(
        slide,
        "Main result",
        "History selected the useful package in 65.94% of 323 rule-based failures.",
        8.95,
        1.45,
        3.72,
        2.0,
        BLUE,
    )
    add_box(slide, 0.9, 4.1, 11.5, 1.55, LIGHT_BLUE, LIGHT_BLUE)
    add_text(slide, "What this means", 1.25, 4.34, 2.25, 0.34, 19, NAVY, True)
    add_text(
        slide,
        "Machine history helped us choose sensors at better times. But this is a synthetic benchmark, not a real factory test.",
        3.25,
        4.27,
        8.55,
        0.72,
        21,
        NAVY,
        True,
        valign=MSO_ANCHOR.MIDDLE,
    )
    add_text(slide, "9,880 test inspections  •  5 grouped folds  •  7 comparison schedules", 2.0, 6.15, 9.3, 0.35, 16, GRAY, False, PP_ALIGN.CENTER)
    titles.append("The study in one minute")

    # 3 — Roadmap
    slide = prs.slides.add_slide(blank)
    add_title(slide, "Presentation map", 3, "From the problem to the final answer")
    steps = [
        ("1", "Background", "Why sensor choice matters"),
        ("2", "Literature", "What earlier studies found"),
        ("3", "Method", "How we tested the idea"),
        ("4", "Results", "What the numbers show"),
        ("5", "Conclusion", "Limits and next steps"),
    ]
    x_positions = [0.6, 3.1, 5.6, 8.1, 10.6]
    for (number, heading, body), x in zip(steps, x_positions, strict=True):
        add_box(slide, x, 2.0, 2.1, 2.65, WHITE, "DDE2EA")
        circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + 0.7), Inches(1.45), Inches(0.7), Inches(0.7))
        circle.fill.solid()
        circle.fill.fore_color.rgb = rgb(TEAL if number in {"1", "5"} else BLUE)
        circle.line.fill.background()
        add_text(slide, number, x + 0.7, 1.57, 0.7, 0.35, 20, WHITE, True, PP_ALIGN.CENTER)
        add_text(slide, heading, x + 0.17, 2.25, 1.76, 0.42, 19, NAVY, True, PP_ALIGN.CENTER)
        add_text(slide, body, x + 0.2, 3.05, 1.7, 0.92, 15, GRAY, False, PP_ALIGN.CENTER)
    add_text(slide, "Goal: explain one clear contribution without hiding the weaknesses.", 1.25, 5.65, 10.8, 0.5, 22, NAVY, True, PP_ALIGN.CENTER)
    titles.append("Presentation map")

    # 4 — Why it matters
    slide = prs.slides.add_slide(blank)
    add_title(slide, "Why predictive maintenance matters", 4)
    add_card(slide, "Reactive", "Repair after failure\n\nHigh downtime\nUnexpected cost", 0.7, 1.4, 3.65, 3.5, RED, 21, 18)
    add_card(slide, "Preventive", "Repair on a fixed schedule\n\nMay replace healthy parts\nMay waste time", 4.85, 1.4, 3.65, 3.5, ORANGE, 21, 18)
    add_card(slide, "Predictive", "Use condition data\n\nFind risk earlier\nPlan maintenance better", 9.0, 1.4, 3.65, 3.5, TEAL, 21, 18)
    add_box(slide, 1.1, 5.55, 11.1, 0.82, LIGHT_TEAL, LIGHT_TEAL)
    add_text(slide, "Our focus: What should we measure at the next inspection?", 1.3, 5.74, 10.7, 0.38, 22, NAVY, True, PP_ALIGN.CENTER)
    titles.append("Why predictive maintenance matters")

    # 5 — Datasets
    slide = prs.slides.add_slide(blank)
    add_title(slide, "The two datasets", 5, "We paired them by the same UDI")
    add_card(slide, "AI4I 2020", "10,000 rows\n5 complete sensor values\nSynthetic failure rules", 0.75, 1.45, 5.25, 2.55, BLUE, 23, 19)
    add_card(slide, "AI4I-PMDI", "10,000 rows\n120 Systems and dates\nOnly 2 or 3 sensors per Control", 7.3, 1.45, 5.25, 2.55, TEAL, 23, 19)
    add_arrow(slide, 6.05, 2.7, 7.2, 2.7, NAVY, 3)
    add_pill(slide, "Pair by UDI", 5.55, 2.15, 2.0, LIGHT_ORANGE, ORANGE, 15)
    add_box(slide, 1.15, 4.65, 11.0, 1.25, WHITE, "DDE2EA")
    add_text(slide, "Data audit", 1.5, 4.92, 1.5, 0.32, 19, NAVY, True)
    add_text(slide, "10,000 pairs  •  23,437 observed cells checked  •  0 value or mask mismatches", 3.0, 4.84, 8.55, 0.48, 20, GREEN, True, PP_ALIGN.CENTER)
    add_text(slide, "Source: Matzka (2020); Autran et al. (2024)", 7.4, 6.38, 4.8, 0.25, 10, GRAY, False, PP_ALIGN.RIGHT)
    titles.append("The two datasets")

    # 6 — Controls
    slide = prs.slides.add_slide(blank)
    add_title(slide, "Three partial sensor packages", 6, "Each inspection selects only one Control")
    controls = [
        ("Control A", ["Air temp", "Process temp", "Speed"], "3 sensors", BLUE, 0.7),
        ("Control B", ["Speed", "Torque"], "2 sensors", ORANGE, 4.85),
        ("Control C", ["Torque", "Tool wear"], "2 sensors", TEAL, 9.0),
    ]
    for title, sensors, cost, color, x in controls:
        add_box(slide, x, 1.5, 3.65, 3.75, WHITE, color)
        add_text(slide, title, x + 0.2, 1.75, 3.25, 0.45, 24, color, True, PP_ALIGN.CENTER)
        for index, sensor in enumerate(sensors):
            add_pill(slide, sensor, x + 0.55, 2.55 + index * 0.62, 2.55, "F2F4F7", BLACK, 15)
        add_text(slide, cost, x + 0.5, 4.68, 2.65, 0.3, 15, GRAY, True, PP_ALIGN.CENTER)
    add_box(slide, 1.05, 5.85, 11.25, 0.68, LIGHT_ORANGE, LIGHT_ORANGE)
    add_text(slide, "If the wrong package is selected, the important sensor may be missing.", 1.25, 5.99, 10.85, 0.34, 20, NAVY, True, PP_ALIGN.CENTER)
    titles.append("Three partial sensor packages")

    # 7 — Literature
    slide = prs.slides.add_slide(blank)
    add_title(slide, "What earlier studies told us", 7, "Key findings from 49 thesis references")
    literature = [
        ("Matzka, 2020", "Created AI4I 2020 with complete sensor data.", BLUE),
        ("Autran et al., 2024", "Added Systems, dates and partial Controls.", TEAL),
        ("Lebbie et al., 2026", "Found schedule leakage and showed that history helps detection.", PURPLE),
        ("Missing-data studies", "Imputation helps only when useful information still exists.", ORANGE),
        ("Evaluation studies", "Group by machine and use precision–recall for rare failures.", GREEN),
    ]
    y = 1.35
    for citation, finding, color in literature:
        add_box(slide, 0.8, y, 11.7, 0.82, WHITE, "E4E7EC")
        add_text(slide, citation, 1.05, y + 0.2, 2.65, 0.28, 16, color, True)
        add_text(slide, finding, 3.55, y + 0.15, 8.5, 0.42, 17, BLACK)
        y += 0.98
    add_text(slide, "Key idea: better prediction is not enough; we must also choose what to measure.", 1.2, 6.35, 10.9, 0.34, 19, NAVY, True, PP_ALIGN.CENTER)
    titles.append("What earlier studies told us")

    # 8 — Gap
    slide = prs.slides.add_slide(blank)
    add_title(slide, "Research gap and our contribution", 8)
    add_box(slide, 0.75, 1.45, 5.45, 3.65, LIGHT_ORANGE, LIGHT_ORANGE)
    add_text(slide, "The gap", 1.15, 1.82, 4.65, 0.44, 25, RED, True, PP_ALIGN.CENTER)
    add_rich_lines(slide, ["Earlier work used history to detect faults.", "It did not let history choose the next Control.", "The idea was left as future work."], 1.15, 2.55, 4.65, 1.85, 18, BLACK, 11)
    add_arrow(slide, 6.3, 3.2, 7.05, 3.2, NAVY, 3)
    add_box(slide, 7.15, 1.45, 5.45, 3.65, LIGHT_TEAL, LIGHT_TEAL)
    add_text(slide, "Our contribution", 7.55, 1.82, 4.65, 0.44, 25, TEAL, True, PP_ALIGN.CENTER)
    add_rich_lines(slide, ["Use recent history to choose A, B or C next.", "Test on unseen Systems.", "Compare with equal-cost and simple schedules."], 7.55, 2.55, 4.65, 1.85, 18, BLACK, 11)
    add_box(slide, 1.4, 5.65, 10.5, 0.72, NAVY, NAVY)
    add_text(slide, "One clear claim: history improves the timing of sensor-package selection.", 1.65, 5.82, 10.0, 0.34, 20, WHITE, True, PP_ALIGN.CENTER)
    titles.append("Research gap and our contribution")

    # 9 — Questions
    slide = prs.slides.add_slide(blank)
    add_title(slide, "Research aim and questions", 9)
    add_box(slide, 0.8, 1.25, 11.75, 0.85, LIGHT_BLUE, LIGHT_BLUE)
    add_text(slide, "Aim: Can recent machine history improve the choice of the next Control?", 1.05, 1.47, 11.25, 0.4, 23, NAVY, True, PP_ALIGN.CENTER)
    questions = [
        ("RQ1", "Does history improve useful-package coverage?", BLUE),
        ("RQ2", "Does it detect more failures at a controlled false-alarm level?", TEAL),
        ("RQ3", "Are the results stable across order, detector and failure type?", ORANGE),
    ]
    for index, (rq, question, color) in enumerate(questions):
        y = 2.65 + index * 1.15
        circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(1.25), Inches(y), Inches(0.78), Inches(0.78))
        circle.fill.solid(); circle.fill.fore_color.rgb = rgb(color); circle.line.fill.background()
        add_text(slide, rq, 1.25, y + 0.19, 0.78, 0.28, 15, WHITE, True, PP_ALIGN.CENTER)
        add_text(slide, question, 2.35, y + 0.13, 9.4, 0.48, 20, BLACK, True)
    titles.append("Research aim and questions")

    # 10 — Solution workflow
    slide = prs.slides.add_slide(blank)
    add_title(slide, "How the history-aware policy works", 10, "The policy chooses the next inspection package")
    workflow = [
        ("1", "Read current\npackage", BLUE),
        ("2", "Add earlier\nsensor values", TEAL),
        ("3", "Estimate next\nfailure need", PURPLE),
        ("4", "Choose\nA, B or C", ORANGE),
        ("5", "Inspect and\nupdate history", GREEN),
    ]
    xs = [0.55, 3.1, 5.65, 8.2, 10.75]
    for index, ((number, label, color), x) in enumerate(zip(workflow, xs, strict=True)):
        add_box(slide, x, 2.05, 2.05, 2.15, WHITE, color)
        add_pill(slide, number, x + 0.68, 1.72, 0.7, color, WHITE, 16)
        add_text(slide, label, x + 0.18, 2.62, 1.69, 0.9, 19, NAVY, True, PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        if index < len(workflow) - 1:
            add_arrow(slide, x + 2.12, 3.12, x + 2.48, 3.12, GRAY, 2)
    add_box(slide, 1.1, 5.1, 11.1, 0.95, LIGHT_TEAL, LIGHT_TEAL)
    add_text(slide, "Important rule: the policy never sees the next row or its label before choosing.", 1.4, 5.36, 10.5, 0.42, 20, NAVY, True, PP_ALIGN.CENTER)
    titles.append("How the history-aware policy works")

    # 11 — Design
    slide = prs.slides.add_slide(blank)
    add_title(slide, "Experimental design", 11, "Keep complete Systems separate to avoid leakage")
    add_card(slide, "Training Systems", "Fit medians, schedulers and failure detectors.", 0.65, 1.45, 3.55, 2.05, BLUE, 20, 17)
    add_card(slide, "Validation Systems", "Choose alarm thresholds from normal rows only.", 4.9, 1.45, 3.55, 2.05, ORANGE, 20, 17)
    add_card(slide, "Test Systems", "Measure final performance once on unseen Systems.", 9.15, 1.45, 3.55, 2.05, TEAL, 20, 17)
    add_arrow(slide, 4.23, 2.47, 4.83, 2.47, GRAY, 2)
    add_arrow(slide, 8.48, 2.47, 9.08, 2.47, GRAY, 2)
    add_box(slide, 0.95, 4.35, 11.4, 1.55, WHITE, "DDE2EA")
    add_text(slide, "5 grouped outer folds", 1.25, 4.7, 2.7, 0.35, 21, NAVY, True)
    add_text(slide, "120 Systems", 4.2, 4.7, 1.75, 0.35, 21, NAVY, True)
    add_text(slide, "9,880 test inspections", 6.15, 4.7, 2.75, 0.35, 21, NAVY, True)
    add_text(slide, "323 rule-based failures", 9.15, 4.7, 2.8, 0.35, 21, NAVY, True)
    add_text(slide, "No System appears in training and test at the same time.", 2.0, 5.35, 9.25, 0.3, 17, GREEN, True, PP_ALIGN.CENTER)
    titles.append("Experimental design")

    # 12 — Comparisons
    slide = prs.slides.add_slide(blank)
    add_title(slide, "What we compared", 12)
    add_text(slide, "Scheduling policies", 0.75, 1.25, 5.65, 0.4, 22, NAVY, True)
    policy_lines = [
        "• History-aware (main policy)",
        "• Current-only",
        "• Fixed A, B and C",
        "• Round-robin and staleness",
        "• Random: 30 seeds",
        "• Frequency-matched: same cost",
    ]
    add_rich_lines(slide, policy_lines, 0.9, 1.8, 5.55, 3.9, 18, BLACK, 10)
    add_text(slide, "Failure detectors", 7.0, 1.25, 5.2, 0.4, 22, NAVY, True)
    add_card(slide, "Random Forest", "Main detector", 7.0, 1.85, 2.45, 1.35, BLUE, 18, 15)
    add_card(slide, "XGBoost", "Sensitivity model", 9.8, 1.85, 2.45, 1.35, TEAL, 18, 15)
    add_card(slide, "Decision Tree", "Simple nonlinear model", 7.0, 3.55, 2.45, 1.35, ORANGE, 18, 14)
    add_card(slide, "Logistic", "Linear baseline", 9.8, 3.55, 2.45, 1.35, PURPLE, 18, 15)
    add_box(slide, 7.0, 5.35, 5.25, 0.78, LIGHT_BLUE, LIGHT_BLUE)
    add_text(slide, "Settings were fixed before test results.", 7.25, 5.55, 4.75, 0.3, 17, NAVY, True, PP_ALIGN.CENTER)
    titles.append("What we compared")

    # 13 — Metrics
    slide = prs.slides.add_slide(blank)
    add_title(slide, "How we measured success", 13, "Simple meanings of the main metrics")
    add_metric_card(slide, "Coverage", "65.94%", "Did we choose the useful Control?", 0.55, 1.45, 2.25, BLUE)
    add_metric_card(slide, "Recall", "60.06%", "How many failures did we find?", 3.05, 1.45, 2.25, TEAL)
    add_metric_card(slide, "Precision", "62.18%", "How many alarms were correct?", 5.55, 1.45, 2.25, ORANGE)
    add_metric_card(slide, "F1 score", "59.33%", "Balance of precision and recall.", 8.05, 1.45, 2.25, PURPLE)
    add_metric_card(slide, "False alarms", "1.24%", "Normal rows that raised alarms.", 10.55, 1.45, 2.25, RED)
    add_box(slide, 0.9, 3.75, 11.5, 1.15, WHITE, "DDE2EA")
    add_text(slide, "Average Precision = 0.600", 1.2, 4.04, 3.7, 0.38, 22, NAVY, True)
    add_text(slide, "Shows ranking quality across many thresholds.", 4.7, 4.05, 6.8, 0.35, 19, BLACK)
    add_box(slide, 1.35, 5.5, 10.65, 0.72, LIGHT_ORANGE, LIGHT_ORANGE)
    add_text(slide, "Accuracy was not the main metric because 96.5% of rows were normal.", 1.6, 5.68, 10.15, 0.32, 19, NAVY, True, PP_ALIGN.CENTER)
    titles.append("How we measured success")

    # 14 — Coverage result
    slide = prs.slides.add_slide(blank)
    add_title(slide, "Main result: useful-package coverage", 14, "Higher is better", "Verified out-of-fold results")
    labels = ["History-aware", "Current-only", "Frequency-matched", "Fixed C", "Uniform random"]
    values = [0.6594, 0.5294, 0.4838, 0.4334, 0.3305]
    colors = [BLUE, ORANGE, GREEN, PURPLE, GRAY]
    add_horizontal_bars(slide, labels, values, colors, 0.55, 1.4, 11.9, 4.35, 0.75)
    add_box(slide, 1.1, 6.0, 11.1, 0.65, LIGHT_TEAL, LIGHT_TEAL)
    add_text(slide, "History beat current-only by 12.91 points and equal-cost matching by 17.71 points.", 1.35, 6.16, 10.6, 0.3, 18, NAVY, True, PP_ALIGN.CENTER)
    titles.append("Main result: useful-package coverage")

    # 15 — Detection
    slide = prs.slides.add_slide(blank)
    add_title(slide, "Detection result at the main threshold", 15, "1% validation false-alarm budget")
    add_text(slide, "Deterministic-failure recall", 0.75, 1.28, 5.65, 0.35, 21, NAVY, True)
    add_horizontal_bars(
        slide,
        ["History-aware", "Fixed C", "Current-only"],
        [0.6006, 0.5015, 0.4892],
        [BLUE, PURPLE, ORANGE],
        0.55,
        1.75,
        6.0,
        2.2,
        0.7,
    )
    add_text(slide, "History confusion counts", 7.05, 1.28, 5.35, 0.35, 21, NAVY, True)
    counts = [
        ("True positives", "194", GREEN, 7.05, 1.85),
        ("False negatives", "148", RED, 9.75, 1.85),
        ("False positives", "118", ORANGE, 7.05, 3.18),
        ("True negatives", "9,420", BLUE, 9.75, 3.18),
    ]
    for label, value, color, x, y in counts:
        add_box(slide, x, y, 2.35, 1.02, WHITE, color)
        add_text(slide, value, x + 0.12, y + 0.13, 2.1, 0.37, 24, color, True, PP_ALIGN.CENTER)
        add_text(slide, label, x + 0.12, y + 0.57, 2.1, 0.24, 13, GRAY, True, PP_ALIGN.CENTER)
    add_box(slide, 0.95, 5.25, 11.45, 0.92, LIGHT_BLUE, LIGHT_BLUE)
    add_text(slide, "History found 36 more rule-based failures than current-only, but it also produced 32 more false alarms.", 1.2, 5.48, 10.95, 0.44, 19, NAVY, True, PP_ALIGN.CENTER)
    titles.append("Detection result at the main threshold")

    # 16 — Trade-off
    slide = prs.slides.add_slide(blank)
    add_title(slide, "Recall and false-alarm trade-off", 16, "More recall usually means more false alarms")
    add_picture_contain(slide, ROOT / "outputs/figures/figure_02_false_alarm_tradeoff.png", 0.4, 1.25, 8.75, 5.45)
    add_card(slide, "At 1% target", "History recall\n60.06%\n\nTest FPR\n1.24%", 9.35, 1.55, 3.2, 2.1, BLUE, 20, 18)
    add_card(slide, "Key message", "A threshold is a choice.\n\nHigher recall is not free.", 9.35, 4.05, 3.2, 1.65, ORANGE, 20, 17)
    titles.append("Recall and false-alarm trade-off")

    # 17 — Failure modes
    slide = prs.slides.add_slide(blank)
    add_title(slide, "Results were different for each failure type", 17)
    add_picture_contain(slide, ROOT / "outputs/figures/figure_04_failure_mode_analysis.png", 0.25, 1.35, 9.0, 5.25)
    add_card(slide, "Strong", "HDF recall\n76.19%\n\nPWF recall\n71.79%", 9.45, 1.55, 3.0, 1.85, GREEN, 20, 17)
    add_card(slide, "Main weakness", "TWF recall\n0.00%\n\nThe detector was the bottleneck.", 9.45, 3.85, 3.0, 2.0, RED, 20, 16)
    titles.append("Results by failure type")

    # 18 — Cost and robustness
    slide = prs.slides.add_slide(blank)
    add_title(slide, "Cost, robustness and verification", 18)
    add_card(slide, "Measurement cost", "History: 2.219 sensors\nCurrent-only: 2.426\n\nHistory used fewer sensors.", 0.65, 1.45, 3.7, 3.35, TEAL, 21, 17)
    add_card(slide, "Order sensitivity", "Date coverage: 65.94%\nUDI coverage: 61.35%\n\nThe direction stayed the same.", 4.82, 1.45, 3.7, 3.35, ORANGE, 21, 17)
    add_card(slide, "Verification", "18/18 experiment checks\nExact rerun matched\n1,422,720 predictions\n\nNo metric mismatch.", 8.98, 1.45, 3.7, 3.35, BLUE, 21, 16)
    add_box(slide, 1.2, 5.55, 10.9, 0.72, LIGHT_TEAL, LIGHT_TEAL)
    add_text(slide, "The package-selection result was more stable than the failure-detector result.", 1.45, 5.73, 10.4, 0.32, 19, NAVY, True, PP_ALIGN.CENTER)
    titles.append("Cost, robustness and verification")

    # 19 — Limitations & future
    slide = prs.slides.add_slide(blank)
    add_title(slide, "Limitations and future work", 19)
    add_text(slide, "Limitations", 0.75, 1.2, 5.65, 0.4, 23, RED, True)
    add_rich_lines(
        slide,
        [
            "• The data are synthetic.",
            "• TWF recall was 0%.",
            "• Costs were counted only as sensor numbers.",
            "• The result is not proof of factory safety.",
        ],
        0.85,
        1.8,
        5.55,
        3.7,
        18,
        BLACK,
        13,
    )
    add_text(slide, "Future work", 7.0, 1.2, 5.2, 0.4, 23, TEAL, True)
    add_rich_lines(
        slide,
        [
            "• Build a failure-type-aware detector.",
            "• Use longer history and trend features.",
            "• Add real package and failure costs.",
            "• Test on real inspection histories.",
        ],
        7.1,
        1.8,
        5.15,
        3.7,
        18,
        BLACK,
        13,
    )
    add_box(slide, 1.05, 5.75, 11.25, 0.68, LIGHT_ORANGE, LIGHT_ORANGE)
    add_text(slide, "The next priority is fixing TWF detection without using test results for tuning.", 1.3, 5.92, 10.75, 0.3, 18, NAVY, True, PP_ALIGN.CENTER)
    titles.append("Limitations and future work")

    # 20 — Final
    slide = prs.slides.add_slide(blank)
    set_bg(slide, NAVY)
    add_pill(slide, "FINAL ANSWER", 0.8, 0.55, 1.8, LIGHT_TEAL, TEAL, 13)
    add_text(slide, "What did this thesis contribute?", 0.8, 1.25, 11.7, 0.62, 30, WHITE, True)
    add_box(slide, 0.85, 2.15, 11.55, 1.55, "21466F", "31577E")
    add_text(
        slide,
        "On this benchmark, recent machine history helped us choose the right sensor package at better times.",
        1.2,
        2.48,
        10.85,
        0.78,
        24,
        WHITE,
        True,
        PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )
    add_text(slide, "65.94% coverage", 1.0, 4.25, 3.25, 0.5, 25, "9ED8D0", True, PP_ALIGN.CENTER)
    add_text(slide, "60.06% recall", 5.05, 4.25, 3.25, 0.5, 25, "A8C6DF", True, PP_ALIGN.CENTER)
    add_text(slide, "1.24% test FPR", 9.05, 4.25, 3.25, 0.5, 25, "F6C794", True, PP_ALIGN.CENTER)
    add_text(slide, "Thank you — Questions?", 2.0, 5.45, 9.3, 0.6, 31, WHITE, True, PP_ALIGN.CENTER)
    add_text(
        slide,
        "Key sources: Matzka (2020); Autran et al. (2024); Lebbie et al. (2026); Breiman (2001); Saito & Rehmsmeier (2015).",
        0.85,
        6.7,
        11.65,
        0.3,
        10,
        "A8C6DF",
        False,
        PP_ALIGN.CENTER,
    )
    add_text(slide, "20 / 20", 11.6, 7.12, 0.8, 0.22, 10, "A8C6DF", True, PP_ALIGN.RIGHT)
    titles.append("Final answer and questions")

    speaker_notes = [
        "Good morning. My thesis studies how to choose the next sensor package for a machine when every sensor cannot be measured at every inspection. I will explain the problem, method, results, limits and final contribution in simple steps.",
        "Here is the whole study in one minute. The problem is that a partial inspection can miss the sensor that is needed for a fault. My solution uses recent machine history to choose Control A, B or C. The main result is 65.94 percent useful-package coverage. This is evidence from a synthetic benchmark, not a claim about a real factory.",
        "I will begin with the background and earlier studies. Then I will explain the method and evaluation. Finally, I will show the results, limitations and future work. The presentation follows the same order as the thesis.",
        "There are three common maintenance approaches. Reactive maintenance waits for failure. Preventive maintenance uses a fixed schedule. Predictive maintenance uses condition data. My thesis asks a smaller and practical question: what should the system measure at the next inspection?",
        "The experiment uses two related datasets. AI4I 2020 gives complete sensor readings and failure labels. AI4I-PMDI adds machine Systems, dates and partial sensor packages. I joined them only by UDI and checked every available value. The audit found no value or missingness mismatch.",
        "AI4I-PMDI has three possible inspection packages. Control A measures three sensors. Controls B and C measure two sensors each. Because no package contains every sensor, the timing of the package matters. A wrong choice may hide information that is useful for a fault.",
        "Earlier work gave five lessons. AI4I created the base data. PMDI introduced systems, dates and partial acquisition. The closest paper showed leakage risks and used history for detection. Other studies explain missing-data methods, grouped evaluation and precision-recall analysis. The missing part was to use history for the next Control decision itself.",
        "This is the research gap. Previous work used history to predict failure, but did not implement and evaluate a policy that lets history choose the next sensor package. My contribution is one tested policy, evaluated on unseen Systems against both simple and equal-cost comparisons.",
        "The main aim is to test whether recent history improves next-Control selection. The first question is about package coverage. The second is about failure detection under controlled false alarms. The third checks whether the result stays similar across order, detector and failure type.",
        "At each inspection, the policy reads the present package and adds only information from earlier inspections. It estimates which kind of sensor information will be useful next and chooses A, B or C. After that inspection, the new information becomes part of history. It never sees the next label before making the choice.",
        "I split the data by complete machine System, not by random rows. Training Systems fit the models. Validation Systems choose alarm thresholds. Test Systems are used once for final evaluation. Five outer folds cover all Systems, and no System appears in training and test at the same time.",
        "I compared the main history policy with current-only, fixed, rotating, staleness and random schedules. The frequency-matched comparison is especially important because it copies the history policy's average action frequency. I also checked four failure detectors. Random Forest was the main detector.",
        "Coverage answers whether the useful package was selected. Recall answers how many failures were found. Precision asks how many alarms were correct. F1 balances recall and precision. False-positive rate measures wrong alarms on normal rows. Average Precision summarizes ranking across thresholds. Accuracy is not central because almost all rows are normal.",
        "This is the clearest result. The history policy achieved 65.94 percent coverage. Current-only achieved 52.94 percent, and the equal-cost frequency comparison achieved 48.38 percent. Therefore, the improvement is not explained only by choosing one package more often. Recent history improved the timing of the choice.",
        "At the main threshold, the history policy found 60.06 percent of rule-based failures. It found more failures than fixed C and current-only. The confusion counts show both benefits and costs: 194 failures were found, 148 were missed, and 118 normal rows produced false alarms. So I report the gain without hiding the extra alarms.",
        "This graph shows recall and false alarms at several validation targets. Moving the threshold can increase recall, but it usually also increases wrong alarms. At the main one-percent validation target, history recall was 60.06 percent and test false-positive rate was 1.24 percent. The threshold was chosen without looking at test labels.",
        "The average result does not tell the whole story. The detector worked well for heat-dissipation and power failures, but it detected no tool-wear failures. This means the scheduling idea was useful, while the present detector remains a serious bottleneck for one failure type.",
        "The history policy used 2.219 sensors per inspection, fewer than current-only. Changing the inspection order reduced coverage, but history still remained useful. The automated verifier passed all 18 checks, and an exact rerun matched more than 1.4 million predictions. This gives confidence in the reported calculations.",
        "The study has clear limits. Both datasets are synthetic, tool-wear recall is zero, and cost is simplified as the number of sensors. Therefore, this is not a factory-safety claim. The next work should improve failure-type detection, use richer history and real costs, and finally test the policy on real inspection records.",
        "The final answer is that recent machine history improved the timing of partial sensor acquisition on this benchmark. The strongest contribution is the 65.94 percent package-coverage result under grouped, leakage-aware evaluation. Failure recall improved too, but it is less complete because tool-wear detection failed. Thank you. I am ready for questions.",
    ]
    assert len(speaker_notes) == 20
    for slide, note in zip(prs.slides, speaker_notes):
        slide.notes_slide.notes_text_frame.text = note

    assert len(prs.slides) == 20
    prs.save(PPTX)
    (OUT / "slide_titles.json").write_text(
        json.dumps({"slide_count": len(titles), "titles": titles}, indent=2) + "\n",
        encoding="utf-8",
    )
    notes_md = ["# Simple Speaker Notes", "", "Use these notes as a guide. Speak naturally; do not read every word exactly.", ""]
    for index, (title, note) in enumerate(zip(titles, speaker_notes), start=1):
        notes_md.extend([f"## Slide {index} — {title}", "", note, ""])
    (OUT / "SIMPLE_SPEAKER_NOTES.md").write_text("\n".join(notes_md), encoding="utf-8")
    print(f"Saved {len(prs.slides)} slides to {PPTX}")


if __name__ == "__main__":
    make_presentation()
