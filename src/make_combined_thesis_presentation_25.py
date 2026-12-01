"""Build the combined, exactly 25-slide thesis-defense presentation."""

from __future__ import annotations

import json
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches

import make_thesis_presentation as b


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "presentation"
PPTX = OUT / "History_Aware_Next_Control_Combined_Thesis_Presentation_25_Slides.pptx"
FIGURES = ROOT / "outputs" / "figures"


def bullet_card(slide, title, bullets, x, y, w, h, accent=b.BLUE, body_size=16):
    b.add_box(slide, x, y, w, h, b.WHITE, "E4E7EC")
    b.add_text(slide, title, x + 0.25, y + 0.18, w - 0.5, 0.38, 19, accent, True)
    text = "\n".join(f"• {item}" for item in bullets)
    b.add_text(slide, text, x + 0.25, y + 0.72, w - 0.5, h - 0.9, body_size, b.BLACK)


def flow_step(slide, number, title, body, x, y, w=1.8, color=b.BLUE):
    b.add_box(slide, x, y, w, 1.75, b.WHITE, "D5DAE2")
    circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + w / 2 - 0.25), Inches(y - 0.30), Inches(0.5), Inches(0.5))
    circle.fill.solid()
    circle.fill.fore_color.rgb = b.rgb(color)
    circle.line.fill.background()
    b.add_text(slide, str(number), x + w / 2 - 0.25, y - 0.22, 0.5, 0.25, 14, b.WHITE, True, PP_ALIGN.CENTER)
    b.add_text(slide, title, x + 0.12, y + 0.35, w - 0.24, 0.38, 17, color, True, PP_ALIGN.CENTER)
    b.add_text(slide, body, x + 0.15, y + 0.82, w - 0.3, 0.66, 13, b.BLACK, False, PP_ALIGN.CENTER)


def matrix_cell(slide, value, label, x, y, fill, line, value_color=b.NAVY):
    b.add_box(slide, x, y, 2.25, 1.25, fill, line)
    b.add_text(slide, value, x, y + 0.17, 2.25, 0.42, 28, value_color, True, PP_ALIGN.CENTER)
    b.add_text(slide, label, x, y + 0.68, 2.25, 0.30, 14, b.GRAY, True, PP_ALIGN.CENTER)


def metric_row(slide, name, value, explanation, x, y, accent=b.BLUE):
    b.add_box(slide, x, y, 5.35, 0.56, b.WHITE, "E4E7EC")
    b.add_text(slide, name, x + 0.18, y + 0.10, 1.62, 0.28, 14, accent, True)
    b.add_text(slide, value, x + 1.78, y + 0.08, 0.92, 0.30, 17, b.NAVY, True, PP_ALIGN.CENTER)
    b.add_text(slide, explanation, x + 2.85, y + 0.10, 2.28, 0.28, 12, b.GRAY)


def make_presentation() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    prs = Presentation()
    prs.slide_width = Inches(b.W)
    prs.slide_height = Inches(b.H)
    blank = prs.slide_layouts[6]
    titles: list[str] = []

    # 1 — Title and agenda
    slide = prs.slides.add_slide(blank)
    b.set_bg(slide, b.NAVY)
    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.22), Inches(b.H))
    stripe.fill.solid(); stripe.fill.fore_color.rgb = b.rgb(b.TEAL); stripe.line.fill.background()
    b.add_pill(slide, "UNDERGRADUATE THESIS DEFENSE", 0.8, 0.45, 3.25, b.LIGHT_TEAL, b.TEAL, 13)
    b.add_text(slide, "History-Aware Next-Control Selection", 0.8, 1.20, 11.8, 0.68, 33, b.WHITE, True)
    b.add_text(slide, "Under Partial Sensor Acquisition", 0.8, 1.98, 11.7, 0.48, 25, "D6E4F2")
    b.add_text(slide, "A grouped evaluation on AI4I-PMDI", 0.82, 2.55, 10.5, 0.35, 17, "A8C6DF")
    b.add_box(slide, 0.82, 3.22, 5.25, 1.12, "21466F", "31577E")
    b.add_text(slide, "[STUDENT NAME]", 1.06, 3.46, 4.7, 0.34, 21, b.WHITE, True)
    b.add_text(slide, "ID: [STUDENT ID]", 1.06, 3.88, 4.7, 0.24, 13, "D6E4F2")
    b.add_box(slide, 6.35, 3.22, 5.65, 1.12, "21466F", "31577E")
    b.add_text(slide, "Supervisor: [SUPERVISOR NAME]", 6.62, 3.48, 5.0, 0.32, 19, b.WHITE, True)
    b.add_text(slide, "[UNIVERSITY NAME]", 6.62, 3.89, 5.0, 0.24, 13, "D6E4F2")
    b.add_text(slide, "AGENDA", 0.82, 4.78, 1.25, 0.28, 13, "9ED8D0", True)
    agenda = [("1", "Problem"), ("2", "Method"), ("3", "Results"), ("4", "Conclusion")]
    for i, (num, label) in enumerate(agenda):
        x = 0.82 + i * 2.98
        b.add_box(slide, x, 5.18, 2.62, 0.74, "21466F", "31577E")
        b.add_text(slide, num, x + 0.15, 5.36, 0.38, 0.28, 15, "9ED8D0", True, PP_ALIGN.CENTER)
        b.add_text(slide, label, x + 0.58, 5.34, 1.82, 0.30, 16, b.WHITE, True)
    b.add_text(slide, "December 2026", 0.82, 6.75, 2.3, 0.24, 12, "A8C6DF")
    b.add_text(slide, "1 / 25", 11.55, 6.75, 0.9, 0.24, 12, "A8C6DF", True, PP_ALIGN.RIGHT)
    titles.append("Thesis title and agenda")

    # 2 — Abstract
    slide = prs.slides.add_slide(blank); b.add_title(slide, "Abstract: the study in one minute", 2)
    b.add_card(slide, "Problem", "Only one partial sensor package is measured at each inspection. A poor choice may hide a fault.", 0.65, 1.42, 3.75, 2.05, b.RED)
    b.add_card(slide, "Method", "Use recent machine history to choose Control A, B or C for the next inspection.", 4.79, 1.42, 3.75, 2.05, b.TEAL)
    b.add_card(slide, "Main result", "History selected the useful package for 213 of 323 rule-based failures: 65.94%.", 8.93, 1.42, 3.75, 2.05, b.BLUE)
    b.add_box(slide, 0.9, 4.05, 11.5, 1.55, b.LIGHT_BLUE, b.LIGHT_BLUE)
    b.add_text(slide, "Main answer", 1.22, 4.28, 1.7, 0.34, 18, b.NAVY, True)
    b.add_text(slide, "Recent history improved when the system selected each sensor package. The evidence is from a synthetic benchmark, not a real factory.", 2.85, 4.17, 8.95, 0.84, 20, b.NAVY, True, valign=MSO_ANCHOR.MIDDLE)
    b.add_text(slide, "9,880 test inspections  •  120 Systems  •  5 grouped folds", 2.2, 6.18, 8.9, 0.30, 16, b.GRAY, False, PP_ALIGN.CENTER)
    titles.append("Abstract")

    # 3 — Introduction
    slide = prs.slides.add_slide(blank); b.add_title(slide, "Introduction", 3, "Predictive maintenance needs both prediction and useful measurements")
    b.add_card(slide, "Predictive maintenance", "Uses condition data to find possible failures before breakdown.", 0.75, 1.55, 3.8, 2.25, b.BLUE, body_size=18)
    b.add_card(slide, "Partial sensing", "Real inspections may measure only some sensors because time and cost are limited.", 4.77, 1.55, 3.8, 2.25, b.ORANGE, body_size=18)
    b.add_card(slide, "Decision problem", "The system must decide which sensor package should be measured next.", 8.79, 1.55, 3.8, 2.25, b.TEAL, body_size=18)
    b.add_box(slide, 1.25, 4.72, 10.8, 1.02, b.LIGHT_TEAL, b.LIGHT_TEAL)
    b.add_text(slide, "This thesis studies the measurement decision, not only the failure classifier.", 1.5, 5.02, 10.3, 0.35, 22, b.NAVY, True, PP_ALIGN.CENTER)
    titles.append("Introduction")

    # 4 — Background
    slide = prs.slides.add_slide(blank); b.add_title(slide, "Background and motivation", 4)
    b.add_card(slide, "Reactive", "Repair after failure.\nHigh downtime and unexpected cost.", 0.72, 1.52, 3.75, 2.45, b.RED, body_size=17)
    b.add_card(slide, "Preventive", "Repair on a fixed schedule.\nMay replace healthy parts.", 4.79, 1.52, 3.75, 2.45, b.ORANGE, body_size=17)
    b.add_card(slide, "Predictive", "Use machine condition.\nPlan maintenance when risk increases.", 8.86, 1.52, 3.75, 2.45, b.TEAL, body_size=17)
    b.add_box(slide, 1.05, 4.86, 11.25, 0.86, b.LIGHT_BLUE, b.LIGHT_BLUE)
    b.add_text(slide, "Motivation: good predictions require the right sensor information at the right time.", 1.35, 5.10, 10.65, 0.36, 21, b.NAVY, True, PP_ALIGN.CENTER)
    titles.append("Background and motivation")

    # 5 — Problem statement
    slide = prs.slides.add_slide(blank); b.add_title(slide, "Problem statement", 5)
    b.add_box(slide, 0.75, 1.45, 4.0, 4.75, b.LIGHT_ORANGE, b.LIGHT_ORANGE)
    b.add_text(slide, "What is wrong?", 1.05, 1.80, 3.4, 0.42, 24, b.RED, True, PP_ALIGN.CENTER)
    b.add_text(slide, "• Only one Control is observed per inspection.\n\n• Each Control hides some sensors.\n\n• A fixed schedule ignores the machine's recent condition.\n\n• A random row split can leak machine information.", 1.10, 2.50, 3.3, 3.2, 18, b.BLACK)
    b.add_arrow(slide, 4.95, 3.76, 6.05, 3.76, b.GRAY, 3)
    b.add_box(slide, 6.25, 1.45, 6.30, 4.75, b.LIGHT_TEAL, b.LIGHT_TEAL)
    b.add_text(slide, "The exact problem", 6.60, 1.80, 5.6, 0.42, 24, b.TEAL, True, PP_ALIGN.CENTER)
    b.add_text(slide, "Can recent machine history select a more useful next Control while keeping evaluation leakage-free and false alarms controlled?", 6.92, 2.65, 4.95, 1.50, 25, b.NAVY, True, PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    b.add_text(slide, "Control choice → available evidence → failure alarm", 6.80, 5.12, 5.2, 0.40, 18, b.GRAY, True, PP_ALIGN.CENTER)
    titles.append("Problem statement")

    # 6 — Scope and significance
    slide = prs.slides.add_slide(blank); b.add_title(slide, "Study scope and significance", 6)
    bullet_card(slide, "Inside the scope", ["AI4I 2020 and AI4I-PMDI", "Three Controls: A, B and C", "History-based next-Control selection", "Grouped, out-of-fold evaluation"], 0.75, 1.45, 5.7, 4.9, b.TEAL, 18)
    bullet_card(slide, "Why it matters", ["Connects prediction with data collection", "Tests timing, not only package frequency", "Reports false alarms and sensor cost", "Creates a reproducible benchmark study"], 6.88, 1.45, 5.7, 4.9, b.BLUE, 18)
    b.add_text(slide, "Not claimed: factory deployment, safety certification or real monetary savings.", 1.15, 6.52, 11.0, 0.32, 16, b.RED, True, PP_ALIGN.CENTER)
    titles.append("Study scope and significance")

    # 7 — Objectives
    slide = prs.slides.add_slide(blank); b.add_title(slide, "Research objectives", 7, "Two focused objectives")
    b.add_card(slide, "Objective 1", "Develop a leakage-free policy that uses recent machine history to select the next Control.", 0.95, 1.70, 5.55, 3.60, b.TEAL, 22, 20)
    b.add_card(slide, "Objective 2", "Evaluate package coverage, failure detection, false alarms, measurement cost and robustness against fair comparison schedules.", 6.83, 1.70, 5.55, 3.60, b.BLUE, 22, 20)
    b.add_box(slide, 2.05, 5.85, 9.25, 0.64, b.LIGHT_BLUE, b.LIGHT_BLUE)
    b.add_text(slide, "The first objective builds the idea; the second tests whether it actually helps.", 2.25, 6.01, 8.85, 0.28, 17, b.NAVY, True, PP_ALIGN.CENTER)
    titles.append("Research objectives")

    # 8 — Research questions
    slide = prs.slides.add_slide(blank); b.add_title(slide, "Research questions", 8)
    questions = [
        ("RQ1", "Does recent history improve useful-package coverage?", b.BLUE),
        ("RQ2", "Does it detect more failures at a controlled false-alarm level?", b.TEAL),
        ("RQ3", "Are the results stable across order, detector and failure type?", b.ORANGE),
    ]
    for i, (rq, question, color) in enumerate(questions):
        y = 1.45 + i * 1.65
        circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.92), Inches(y), Inches(0.84), Inches(0.84))
        circle.fill.solid(); circle.fill.fore_color.rgb = b.rgb(color); circle.line.fill.background()
        b.add_text(slide, rq, 0.92, y + 0.24, 0.84, 0.28, 14, b.WHITE, True, PP_ALIGN.CENTER)
        b.add_box(slide, 2.05, y - 0.05, 10.1, 0.95, b.WHITE, "DDE2EA")
        b.add_text(slide, question, 2.42, y + 0.20, 9.35, 0.38, 20, b.NAVY, True)
    b.add_text(slide, "RQ1 measures the scheduling contribution. RQ2 and RQ3 test its practical limits.", 1.15, 6.42, 11.0, 0.33, 17, b.GRAY, True, PP_ALIGN.CENTER)
    titles.append("Research questions")

    # 9 — Literature review
    slide = prs.slides.add_slide(blank); b.add_title(slide, "Literature review", 9, "Key findings from 49 thesis references")
    studies = [
        ("Matzka (2020)", "Created AI4I 2020 with complete sensor values.", b.BLUE),
        ("Autran et al. (2024)", "Added Systems, dates and partial Controls.", b.TEAL),
        ("Lebbie et al. (2026)", "Audited schedule leakage and used history for detection.", b.PURPLE),
        ("Missing-data research", "Imputation cannot recreate information that was never measured.", b.ORANGE),
        ("Evaluation research", "Use grouped splits and precision–recall for rare failures.", b.GREEN),
    ]
    for i, (name, finding, color) in enumerate(studies):
        y = 1.35 + i * 0.96
        b.add_box(slide, 0.75, y, 11.85, 0.78, b.WHITE, "E4E7EC")
        b.add_text(slide, name, 1.02, y + 0.20, 2.75, 0.28, 15, color, True)
        b.add_text(slide, finding, 3.58, y + 0.16, 8.55, 0.34, 16, b.BLACK)
    b.add_text(slide, "Literature message: prediction quality depends on what is measured and how evaluation is split.", 0.95, 6.30, 11.4, 0.34, 18, b.NAVY, True, PP_ALIGN.CENTER)
    titles.append("Literature review")

    # 10 — Research gap
    slide = prs.slides.add_slide(blank); b.add_title(slide, "Research gap", 10)
    b.add_box(slide, 0.75, 1.48, 5.45, 4.45, b.LIGHT_ORANGE, b.LIGHT_ORANGE)
    b.add_text(slide, "Earlier work", 1.1, 1.82, 4.75, 0.42, 24, b.RED, True, PP_ALIGN.CENTER)
    b.add_text(slide, "• Used history to help detect failures.\n\n• Studied partial Controls and schedule leakage.\n\n• Suggested history-aware next-Control selection as future work.\n\n• Did not implement and evaluate that policy.", 1.15, 2.48, 4.65, 2.95, 18, b.BLACK)
    b.add_arrow(slide, 6.35, 3.72, 7.08, 3.72, b.GRAY, 3)
    b.add_box(slide, 7.22, 1.48, 5.35, 4.45, b.LIGHT_TEAL, b.LIGHT_TEAL)
    b.add_text(slide, "This thesis", 7.58, 1.82, 4.62, 0.42, 24, b.TEAL, True, PP_ALIGN.CENTER)
    b.add_text(slide, "Implements the missing decision:\n\nUse recent history to choose A, B or C next, then compare it with fixed, random, current-only and equal-cost schedules on unseen Systems.", 7.80, 2.52, 4.18, 2.45, 21, b.NAVY, True, PP_ALIGN.CENTER)
    b.add_text(slide, "The gap is narrow, testable and directly linked to earlier published work.", 1.15, 6.38, 11.0, 0.34, 18, b.NAVY, True, PP_ALIGN.CENTER)
    titles.append("Research gap")

    # 11 — Contribution
    slide = prs.slides.add_slide(blank); b.add_title(slide, "Contribution and novelty", 11, "One main contribution, supported by three design choices")
    b.add_box(slide, 1.15, 1.40, 11.0, 1.18, b.NAVY, b.NAVY)
    b.add_text(slide, "A history-aware policy that improves the timing of partial sensor-package selection.", 1.45, 1.73, 10.4, 0.48, 24, b.WHITE, True, PP_ALIGN.CENTER)
    b.add_card(slide, "Decision novelty", "History selects what to measure next, not only whether failure is likely.", 0.75, 3.10, 3.75, 2.35, b.TEAL, body_size=18)
    b.add_card(slide, "Fair comparison", "Frequency matching uses the same A/B/C counts and the same mean sensor cost.", 4.79, 3.10, 3.75, 2.35, b.BLUE, body_size=18)
    b.add_card(slide, "Reliable evaluation", "Complete Systems stay separate; thresholds come only from validation data.", 8.83, 3.10, 3.75, 2.35, b.ORANGE, body_size=18)
    b.add_text(slide, "Defensible claim: history improved package-selection timing on this benchmark.", 1.0, 6.20, 11.35, 0.35, 19, b.NAVY, True, PP_ALIGN.CENTER)
    titles.append("Contribution and novelty")

    # 12 — Methodology
    slide = prs.slides.add_slide(blank); b.add_title(slide, "Proposed methodology", 12, "The complete experiment flow")
    method_steps = [
        ("Audit", "Pair and verify the files", b.BLUE),
        ("Split", "Separate complete Systems", b.TEAL),
        ("Prepare", "Build partial views", b.ORANGE),
        ("Schedule", "Choose next Control", b.PURPLE),
        ("Detect", "Score failure risk", b.GREEN),
        ("Evaluate", "Compare and verify", b.RED),
    ]
    for i, (title, body, color) in enumerate(method_steps):
        x = 0.45 + i * 2.12
        flow_step(slide, i + 1, title, body, x, 2.02, 1.72, color)
        if i < 5: b.add_arrow(slide, x + 1.75, 2.92, x + 2.05, 2.92, b.GRAY, 2)
    b.add_box(slide, 1.05, 4.75, 11.25, 0.98, b.LIGHT_BLUE, b.LIGHT_BLUE)
    b.add_text(slide, "Important rule: training, threshold selection and final testing use different Systems.", 1.3, 5.03, 10.75, 0.36, 21, b.NAVY, True, PP_ALIGN.CENTER)
    titles.append("Proposed methodology")

    # 13 — Dataset
    slide = prs.slides.add_slide(blank); b.add_title(slide, "Dataset description", 13, "Two related synthetic datasets joined by UDI")
    b.add_card(slide, "AI4I 2020", "10,000 rows\n5 complete sensor values\nFailure labels and rules", 0.82, 1.48, 4.6, 2.65, b.BLUE, 21, 18)
    b.add_card(slide, "AI4I-PMDI", "10,000 rows\n120 machine Systems\nDates and partial Controls", 7.92, 1.48, 4.6, 2.65, b.TEAL, 21, 18)
    b.add_arrow(slide, 5.62, 2.75, 7.65, 2.75, b.ORANGE, 3)
    b.add_pill(slide, "Pair by UDI", 5.78, 2.48, 1.70, b.LIGHT_ORANGE, b.ORANGE, 14)
    b.add_box(slide, 0.95, 4.72, 11.4, 1.10, b.WHITE, "DDE2EA")
    b.add_text(slide, "Data audit", 1.22, 5.02, 1.55, 0.30, 18, b.NAVY, True)
    b.add_text(slide, "10,000 matched rows  •  23,437 observed cells checked  •  0 value or mask mismatches", 2.72, 4.98, 9.15, 0.40, 17, b.TEAL, True, PP_ALIGN.CENTER)
    b.add_text(slide, "Sources: Matzka (2020); Autran et al. (2024)", 7.35, 6.45, 4.85, 0.25, 11, b.GRAY, False, PP_ALIGN.RIGHT)
    titles.append("Dataset description")

    # 14 — Controls
    slide = prs.slides.add_slide(blank); b.add_title(slide, "Partial sensor packages", 14, "Each inspection chooses only one Control")
    controls = [
        ("Control A", ["Air temperature", "Process temperature", "Speed"], "3 sensors", b.BLUE),
        ("Control B", ["Speed", "Torque"], "2 sensors", b.ORANGE),
        ("Control C", ["Torque", "Tool wear"], "2 sensors", b.TEAL),
    ]
    for i, (name, sensors, cost, color) in enumerate(controls):
        x = 0.67 + i * 4.23
        b.add_box(slide, x, 1.42, 3.55, 3.78, b.WHITE, color)
        b.add_text(slide, name, x + 0.30, 1.72, 2.95, 0.40, 22, color, True, PP_ALIGN.CENTER)
        for j, sensor in enumerate(sensors):
            b.add_pill(slide, sensor, x + 0.50, 2.45 + j * 0.63, 2.55, "F2F4F7", b.BLACK, 14)
        b.add_text(slide, cost, x + 0.45, 4.62, 2.65, 0.30, 15, b.GRAY, True, PP_ALIGN.CENTER)
    b.add_box(slide, 1.05, 5.83, 11.25, 0.70, b.LIGHT_ORANGE, b.LIGHT_ORANGE)
    b.add_text(slide, "No package contains every sensor. A poor choice can hide useful fault information.", 1.25, 5.99, 10.85, 0.36, 20, b.NAVY, True, PP_ALIGN.CENTER)
    titles.append("Partial sensor packages")

    # 15 — Preprocessing
    slide = prs.slides.add_slide(blank); b.add_title(slide, "Data preprocessing", 15, "All preprocessing decisions are learned without test leakage")
    preprocessing = [
        ("1", "Pair rows", "Join files by UDI only", b.BLUE),
        ("2", "Order within System", "Use Date; check UDI order", b.TEAL),
        ("3", "Build labels", "Map failure type to useful Control", b.ORANGE),
        ("4", "Create partial views", "Hide sensors outside A/B/C", b.PURPLE),
        ("5", "Fill missing values", "Use training-only medians", b.GREEN),
    ]
    for i, (num, title, body, color) in enumerate(preprocessing):
        x = 0.48 + i * 2.54
        flow_step(slide, num, title, body, x, 1.90, 2.05, color)
        if i < 4: b.add_arrow(slide, x + 2.08, 2.80, x + 2.45, 2.80, b.GRAY, 2)
    b.add_box(slide, 1.0, 4.75, 11.3, 1.02, b.LIGHT_TEAL, b.LIGHT_TEAL)
    b.add_text(slide, "The scheduler sees the current inspection and earlier history only. It never sees the next row or next label before choosing.", 1.28, 4.95, 10.75, 0.58, 19, b.NAVY, True, PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    titles.append("Data preprocessing")

    # 16 — Experimental setup
    slide = prs.slides.add_slide(blank); b.add_title(slide, "Experimental setup", 16, "Five grouped folds keep complete Systems separate")
    b.add_card(slide, "Training Systems", "Fit medians, scheduler and failure detector.", 0.72, 1.48, 3.78, 2.30, b.BLUE, body_size=18)
    b.add_card(slide, "Validation Systems", "Choose alarm thresholds from normal rows only.", 4.78, 1.48, 3.78, 2.30, b.ORANGE, body_size=18)
    b.add_card(slide, "Test Systems", "Measure final performance once on unseen Systems.", 8.84, 1.48, 3.78, 2.30, b.TEAL, body_size=18)
    stats = [("5", "grouped folds"), ("120", "Systems"), ("9,880", "test inspections"), ("323", "rule-based failures")]
    for i, (value, label) in enumerate(stats):
        x = 0.95 + i * 3.05
        b.add_box(slide, x, 4.45, 2.70, 1.18, b.WHITE, "DDE2EA")
        b.add_text(slide, value, x, 4.68, 2.70, 0.38, 25, b.NAVY, True, PP_ALIGN.CENTER)
        b.add_text(slide, label, x, 5.14, 2.70, 0.27, 14, b.TEAL, True, PP_ALIGN.CENTER)
    b.add_text(slide, "Primary validation false-alarm budget: 1%", 2.8, 6.18, 7.8, 0.32, 18, b.GRAY, True, PP_ALIGN.CENTER)
    titles.append("Experimental setup")

    # 17 — Comparisons
    slide = prs.slides.add_slide(blank); b.add_title(slide, "Comparison policies and detectors", 17, "Models are used only for fair experimental comparison")
    bullet_card(slide, "Scheduling policies", ["History-aware: main policy", "Current-only", "Fixed A, Fixed B and Fixed C", "Round-robin and staleness", "Random: 30 fixed seeds", "Frequency-matched: same package counts"], 0.72, 1.40, 6.0, 4.95, b.TEAL, 16)
    b.add_text(slide, "Failure detectors", 7.15, 1.45, 5.1, 0.35, 20, b.NAVY, True)
    detectors = [("Random Forest", "Main detector", b.BLUE), ("XGBoost", "Sensitivity check", b.TEAL), ("Decision Tree", "Simple nonlinear", b.ORANGE), ("Logistic", "Linear baseline", b.PURPLE)]
    for i, (name, role, color) in enumerate(detectors):
        x = 7.15 + (i % 2) * 2.72; y = 2.12 + (i // 2) * 1.48
        b.add_card(slide, name, role, x, y, 2.42, 1.18, color, 15, 12)
    b.add_box(slide, 7.25, 5.35, 5.05, 0.72, b.LIGHT_BLUE, b.LIGHT_BLUE)
    b.add_text(slide, "Settings were fixed before final test evaluation.", 7.48, 5.55, 4.60, 0.30, 15, b.NAVY, True, PP_ALIGN.CENTER)
    titles.append("Comparison policies and detectors")

    # 18 — Metrics
    slide = prs.slides.add_slide(blank); b.add_title(slide, "Evaluation metrics", 18, "Each metric answers a different question")
    metrics = [
        ("Coverage", "Was the useful Control selected?", b.BLUE),
        ("Recall", "How many failures were detected?", b.TEAL),
        ("Precision", "How many alarms were correct?", b.ORANGE),
        ("F1 score", "Balance of precision and recall.", b.PURPLE),
        ("False-positive rate", "How many normal rows raised alarms?", b.RED),
        ("Average Precision", "Ranking quality across thresholds.", b.GREEN),
    ]
    for i, (name, meaning, color) in enumerate(metrics):
        x = 0.68 + (i % 3) * 4.23; y = 1.42 + (i // 3) * 2.08
        b.add_card(slide, name, meaning, x, y, 3.75, 1.68, color, 18, 15)
    b.add_box(slide, 0.95, 5.78, 11.4, 0.72, b.LIGHT_ORANGE, b.LIGHT_ORANGE)
    b.add_text(slide, "Accuracy is reported, but it is not the main metric because 96.5% of test rows are normal.", 1.18, 5.98, 10.95, 0.34, 18, b.NAVY, True, PP_ALIGN.CENTER)
    titles.append("Evaluation metrics")

    # 19 — Coverage results
    slide = prs.slides.add_slide(blank); b.add_title(slide, "Results: useful-package coverage", 19, "Higher is better")
    labels = ["History-aware", "Current-only", "Frequency-matched", "Fixed C", "Uniform random"]
    values = [0.6594, 0.5294, 0.4838, 0.4334, 0.3305]
    colors = [b.BLUE, b.ORANGE, b.GREEN, b.PURPLE, b.GRAY]
    b.add_horizontal_bars(slide, labels, values, colors, 0.65, 1.42, 11.65, 4.40, 0.75)
    b.add_box(slide, 1.05, 6.00, 11.25, 0.62, b.LIGHT_TEAL, b.LIGHT_TEAL)
    b.add_text(slide, "History beat current-only by 12.91 points and equal-cost frequency matching by 17.71 points.", 1.28, 6.15, 10.80, 0.30, 17, b.NAVY, True, PP_ALIGN.CENTER)
    titles.append("Results: useful-package coverage")

    # 20 — Detection trade-off
    slide = prs.slides.add_slide(blank); b.add_title(slide, "Results: detection and false-alarm trade-off", 20, "A lower threshold finds more failures but also creates more false alarms")
    tradeoff = FIGURES / "figure_02_false_alarm_tradeoff.png"
    b.add_picture_contain(slide, tradeoff, 0.55, 1.35, 8.2, 5.35)
    b.add_card(slide, "Primary point", "Validation target: 1%\n\nDeterministic recall: 60.06%\n\nTest FPR: 1.24%", 9.05, 1.55, 3.35, 2.55, b.BLUE, 20, 17)
    b.add_card(slide, "Interpretation", "The threshold is an operating choice. Higher recall is not free.", 9.05, 4.45, 3.35, 1.62, b.ORANGE, 18, 16)
    titles.append("Results: detection trade-off")

    # 21 — Performance evaluation
    slide = prs.slides.add_slide(blank); b.add_title(slide, "Performance evaluation", 21, "History-aware Random Forest at the primary threshold")
    b.add_text(slide, "Confusion matrix: all 342 failures", 0.72, 1.34, 5.30, 0.36, 20, b.NAVY, True, PP_ALIGN.CENTER)
    b.add_text(slide, "Predicted alarm", 1.48, 1.91, 2.25, 0.30, 14, b.GRAY, True, PP_ALIGN.CENTER)
    b.add_text(slide, "Predicted normal", 3.94, 1.91, 2.25, 0.30, 14, b.GRAY, True, PP_ALIGN.CENTER)
    b.add_text(slide, "Failure", 0.42, 2.72, 0.92, 0.30, 13, b.GRAY, True, PP_ALIGN.CENTER)
    b.add_text(slide, "Normal", 0.42, 4.20, 0.92, 0.30, 13, b.GRAY, True, PP_ALIGN.CENTER)
    matrix_cell(slide, "194", "True positives", 1.48, 2.30, b.LIGHT_TEAL, b.TEAL)
    matrix_cell(slide, "148", "False negatives", 3.94, 2.30, "FBE8E8", b.RED)
    matrix_cell(slide, "118", "False positives", 1.48, 3.78, b.LIGHT_ORANGE, b.ORANGE)
    matrix_cell(slide, "9,420", "True negatives", 3.94, 3.78, b.LIGHT_BLUE, b.BLUE)
    b.add_text(slide, "Main metrics", 7.22, 1.34, 5.35, 0.36, 20, b.NAVY, True, PP_ALIGN.CENTER)
    metric_row(slide, "Accuracy", "97.31%", "All correct decisions", 7.22, 1.90, b.BLUE)
    metric_row(slide, "Precision", "62.18%", "Correct alarms", 7.22, 2.57, b.ORANGE)
    metric_row(slide, "Det. recall", "60.06%", "194 of 323", 7.22, 3.24, b.TEAL)
    metric_row(slide, "All recall", "56.73%", "194 of 342", 7.22, 3.91, b.TEAL)
    metric_row(slide, "F1 score", "59.33%", "Precision–recall balance", 7.22, 4.58, b.PURPLE)
    metric_row(slide, "Test FPR", "1.24%", "118 of 9,538 normals", 7.22, 5.25, b.RED)
    metric_row(slide, "Avg. Precision", "0.600", "Across thresholds", 7.22, 5.92, b.GREEN)
    b.add_text(slide, "Accuracy alone is misleading: an all-normal rule would already score 96.54%.", 0.80, 5.70, 5.95, 0.56, 16, b.RED, True, PP_ALIGN.CENTER)
    titles.append("Performance evaluation")

    # 22 — Discussion
    slide = prs.slides.add_slide(blank); b.add_title(slide, "Discussion", 22, "What the results mean")
    failure_modes = FIGURES / "figure_04_failure_mode_analysis.png"
    b.add_picture_contain(slide, failure_modes, 0.45, 1.35, 7.75, 5.35)
    b.add_card(slide, "Strong evidence", "Package coverage improved against every deployable comparison.", 8.48, 1.40, 4.15, 1.45, b.TEAL, 18, 15)
    b.add_card(slide, "Qualified evidence", "Recall improved over current-only, but the advantage over Fixed C was uncertain.", 8.48, 3.02, 4.15, 1.55, b.BLUE, 18, 15)
    b.add_card(slide, "Main weakness", "TWF recall was 0%. The detector was the bottleneck for tool-wear failure.", 8.48, 4.78, 4.15, 1.55, b.RED, 18, 15)
    titles.append("Discussion")

    # 23 — Robustness and verification
    slide = prs.slides.add_slide(blank); b.add_title(slide, "Robustness and verification", 23)
    b.add_card(slide, "Measurement cost", "History: 2.219 sensors\nCurrent-only: 2.426 sensors\nHistory used fewer sensors.", 0.70, 1.52, 3.82, 3.65, b.TEAL, 20, 18)
    b.add_card(slide, "Order sensitivity", "Date coverage: 65.94%\nUDI coverage: 61.35%\nThe direction stayed the same.", 4.76, 1.52, 3.82, 3.65, b.ORANGE, 20, 18)
    b.add_card(slide, "Reproducibility", "18/18 verification checks passed.\nExact rerun matched 1,422,720 predictions.", 8.82, 1.52, 3.82, 3.65, b.BLUE, 20, 18)
    b.add_box(slide, 1.0, 5.75, 11.3, 0.72, b.LIGHT_BLUE, b.LIGHT_BLUE)
    b.add_text(slide, "The package-selection result was more stable than the failure-detector result.", 1.25, 5.94, 10.8, 0.34, 19, b.NAVY, True, PP_ALIGN.CENTER)
    titles.append("Robustness and verification")

    # 24 — Limitations and future work
    slide = prs.slides.add_slide(blank); b.add_title(slide, "Limitations, conclusion and future work", 24)
    bullet_card(slide, "Limitations", ["Both datasets are synthetic", "Tool-wear recall was 0%", "Cost means sensor count only", "No factory-safety claim"], 0.65, 1.37, 3.82, 4.48, b.RED, 16)
    bullet_card(slide, "Conclusion", ["History improved package coverage", "Timing mattered beyond frequency", "Detection improved, but not for every failure", "The main claim is benchmark-specific"], 4.76, 1.37, 3.82, 4.48, b.TEAL, 16)
    bullet_card(slide, "Future work", ["Improve failure-type detection", "Use longer trends and richer history", "Add real measurement costs", "Test on real inspection histories"], 8.87, 1.37, 3.82, 4.48, b.BLUE, 16)
    b.add_box(slide, 1.05, 6.10, 11.25, 0.55, b.LIGHT_ORANGE, b.LIGHT_ORANGE)
    b.add_text(slide, "Next priority: fix TWF detection without tuning on test results.", 1.30, 6.22, 10.75, 0.28, 17, b.NAVY, True, PP_ALIGN.CENTER)
    titles.append("Limitations, conclusion and future work")

    # 25 — References and thanks
    slide = prs.slides.add_slide(blank); b.set_bg(slide, b.NAVY)
    b.add_pill(slide, "SELECTED REFERENCES", 0.75, 0.55, 2.20, b.LIGHT_TEAL, b.TEAL, 13)
    b.add_text(slide, "Key references", 0.75, 1.18, 5.55, 0.50, 28, b.WHITE, True)
    refs = (
        "Matzka, S. (2020). Explainable AI for predictive maintenance.\n\n"
        "Autran et al. (2024). AI4I-PMDI: A predictive maintenance dataset.\n\n"
        "Lebbie et al. (2026). Hidden faults under partial sensor acquisition.\n\n"
        "Breiman, L. (2001). Random forests.\n\n"
        "Saito, T., & Rehmsmeier, M. (2015). The precision–recall plot."
    )
    b.add_text(slide, refs, 0.78, 1.92, 5.65, 3.90, 15, "D6E4F2")
    b.add_box(slide, 6.85, 1.20, 5.55, 3.12, "21466F", "31577E")
    b.add_text(slide, "Final answer", 7.20, 1.62, 4.85, 0.38, 18, "9ED8D0", True, PP_ALIGN.CENTER)
    b.add_text(slide, "Recent machine history helped choose the useful sensor package at better times on this benchmark.", 7.38, 2.30, 4.48, 1.20, 24, b.WHITE, True, PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    b.add_text(slide, "65.94% coverage", 6.95, 4.75, 1.75, 0.35, 19, "9ED8D0", True, PP_ALIGN.CENTER)
    b.add_text(slide, "60.06% det. recall", 8.80, 4.75, 2.05, 0.35, 19, "A8C6DF", True, PP_ALIGN.CENTER)
    b.add_text(slide, "1.24% test FPR", 10.85, 4.75, 1.55, 0.35, 19, "F6C794", True, PP_ALIGN.CENTER)
    b.add_text(slide, "Thank you — Questions?", 6.80, 5.72, 5.65, 0.52, 29, b.WHITE, True, PP_ALIGN.CENTER)
    b.add_text(slide, "The full thesis reference list contains 49 unique sources.", 0.80, 6.62, 5.65, 0.25, 11, "A8C6DF")
    b.add_text(slide, "25 / 25", 11.55, 6.80, 0.85, 0.22, 11, "A8C6DF", True, PP_ALIGN.RIGHT)
    titles.append("References and thank you")

    speaker_notes = [
        "Good morning. My thesis studies how to choose the next sensor package when every sensor cannot be measured at every inspection. I will explain the problem, method, verified results and limits.",
        "In one minute, the problem is missing sensor information. My method uses recent machine history to choose Control A, B or C. The main result is 65.94 percent useful-package coverage. This is a synthetic benchmark result, not a factory claim.",
        "Predictive maintenance normally asks whether a machine may fail. This thesis adds another question: what should be measured next when only a partial package can be collected?",
        "Reactive maintenance waits for failure, preventive maintenance follows a schedule, and predictive maintenance uses condition data. My motivation is that useful prediction also needs useful measurements.",
        "The problem has four parts: only one Control is observed, each Control hides sensors, fixed schedules ignore recent condition, and careless row splitting can leak machine information. The research question joins these parts in one testable problem.",
        "The study is limited to two synthetic datasets, three Controls and grouped evaluation. It matters because it connects machine learning with the decision about what data to collect next.",
        "There are two objectives. First, build a leakage-free history policy. Second, test it using coverage, detection, false alarms, cost and robustness.",
        "RQ1 asks whether scheduling improves. RQ2 asks whether end-to-end failure detection improves. RQ3 checks whether the result remains stable under important changes.",
        "The literature gives five lessons: the base AI4I data, the PMDI extension, the closest history study, limits of imputation and the need for grouped precision-recall evaluation.",
        "The closest work used history for failure detection and suggested history-aware next-Control selection as future work. It did not implement and test that decision. This thesis fills that narrow gap.",
        "The main contribution is not a new general classifier. It is a tested next-Control decision. Fair frequency matching and grouped validation make the claim more defensible.",
        "The methodology has six stages: audit, group split, prepare partial views, choose a Control, detect failure and compare verified results. Test Systems are never used for fitting or threshold selection.",
        "AI4I 2020 provides complete measurements and labels. AI4I-PMDI provides Systems, dates and partial Controls. The UDI pairing audit found no mismatch in the observed cells.",
        "Control A measures temperature and speed, B measures speed and torque, and C measures torque and tool wear. No Control contains every sensor, so package timing matters.",
        "Preprocessing pairs the rows, orders each System, builds useful-Control labels, hides unavailable sensors and fills missing values using training-only medians. The scheduler never sees the next label.",
        "Five grouped folds keep complete Systems separate. Training fits the models, validation chooses alarm thresholds, and test Systems provide final results. The main false-alarm budget is one percent.",
        "The history policy is compared with current-only, fixed, rotating, stale and random choices. Frequency matching is the fairest timing comparison because it uses the same package counts. Four detectors check sensitivity.",
        "Coverage measures scheduling. Recall, precision and F1 measure alarm decisions. FPR measures false alarms. Average Precision measures ranking across thresholds. Accuracy is shown but not trusted alone because normal rows dominate.",
        "History achieved 65.94 percent coverage, clearly above current-only and equal-cost frequency matching. This is the strongest result of the thesis.",
        "This graph shows the recall and false-alarm trade-off. At the primary point, deterministic recall is 60.06 percent and test FPR is 1.24 percent. Higher recall requires accepting more false alarms.",
        "This slide separates the metrics carefully. The confusion matrix uses all 342 failures, so all-failure recall is 56.73 percent. Deterministic recall uses 323 rule-based failures and is 60.06 percent. Precision is 62.18 percent and F1 is 59.33 percent.",
        "The scheduler result is stronger than the detector result. HDF and PWF detection was good, but no TWF failures were found. The recall advantage over Fixed C was also uncertain at System level.",
        "The history policy used fewer sensors than current-only. The direction remained under UDI order. All 18 verification checks passed, and the exact rerun matched more than 1.4 million predictions.",
        "The study is limited by synthetic data, zero TWF recall and simplified sensor cost. The conclusion is a benchmark-specific package-selection improvement. Future work should improve detection and test real histories.",
        "These are the key sources; the thesis contains 49 unique references. The final answer is that history improved the timing of sensor-package selection on this benchmark. Thank you, and I am ready for questions.",
    ]
    assert len(prs.slides) == 25 and len(titles) == 25 and len(speaker_notes) == 25
    for slide, note in zip(prs.slides, speaker_notes, strict=True):
        slide.notes_slide.notes_text_frame.text = note

    prs.save(PPTX)
    (OUT / "combined_25_slide_titles.json").write_text(json.dumps({"slide_count": 25, "titles": titles}, indent=2) + "\n", encoding="utf-8")
    notes = ["# Simple Speaker Notes — Combined 25-Slide Presentation", "", "Use these notes as a guide and speak naturally.", ""]
    for number, (title, note) in enumerate(zip(titles, speaker_notes, strict=True), start=1):
        notes.extend([f"## Slide {number} — {title}", "", note, ""])
    (OUT / "COMBINED_25_SLIDE_SPEAKER_NOTES.md").write_text("\n".join(notes), encoding="utf-8")
    print(f"Saved {len(prs.slides)} slides to {PPTX}")


if __name__ == "__main__":
    make_presentation()
