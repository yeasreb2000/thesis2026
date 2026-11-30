"""Quality checks for the complete Version 1 thesis artifacts."""

from __future__ import annotations

import csv
import json
import re
import subprocess
import zipfile
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
THESIS = ROOT / "thesis_v1"
BUILD = THESIS / "build"
PDF = BUILD / "History_Aware_Next_Control_Thesis_V1.pdf"
DOCX = BUILD / "History_Aware_Next_Control_Thesis_V1.docx"
BIB = ROOT / "references" / "validated" / "references.bib"
CATALOG = ROOT / "references" / "validated" / "REFERENCE_CATALOG.csv"


def main() -> None:
    checks: list[dict[str, str]] = []

    def check(name: str, condition: bool, evidence: str) -> None:
        checks.append(
            {
                "check": name,
                "status": "PASS" if condition else "FAIL",
                "evidence": evidence,
            }
        )

    info = subprocess.run(
        ["pdfinfo", str(PDF)], check=True, capture_output=True, text=True
    ).stdout
    pages = int(re.search(r"^Pages:\s+(\d+)", info, re.MULTILINE).group(1))
    page_size = re.search(r"^Page size:\s+(.+)$", info, re.MULTILINE).group(1)
    check("PDF page requirement", 71 <= pages <= 79, f"{pages} pages")
    check("A4 page format", "595.276 x 841.89" in page_size, page_size)

    text = subprocess.run(
        ["pdftotext", str(PDF), "-"], check=True, capture_output=True, text=True
    ).stdout
    words = len(text.split())
    check("substantive length", words >= 17_000, f"{words:,} extracted words")

    required_sections = [
        "INTRODUCTION",
        "LITERATURE REVIEW",
        "METHODOLOGY",
        "RESULTS",
        "DISCUSSION AND CONCLUSION",
        "REFERENCES",
        "DATA DICTIONARY AND AUDIT DETAIL",
        "VERSION 1 SUBMISSION CHECKLIST",
    ]
    missing_sections = [value for value in required_sections if value not in text]
    check(
        "complete thesis structure",
        not missing_sections,
        "all five chapters, references, and appendices present"
        if not missing_sections
        else f"missing={missing_sections}",
    )

    markdown = "\n".join(
        path.read_text(encoding="utf-8")
        for path in sorted(THESIS.rglob("*.md"))
    )
    cited = set(re.findall(r"@([A-Za-z0-9]+)", markdown))
    bibliography = set(
        re.findall(r"@\w+\{([^,]+),", BIB.read_text(encoding="utf-8"))
    )
    unknown = cited - bibliography
    check(
        "citation requirement",
        len(cited) >= 30 and not unknown,
        f"{len(cited)} unique cited works; unknown keys={sorted(unknown)}",
    )

    with CATALOG.open(encoding="utf-8", newline="") as handle:
        catalog_rows = list(csv.DictReader(handle))
    persistent = sum(bool(row["doi"] or row["persistent_url"]) for row in catalog_rows)
    local_pdfs = list((ROOT / "references" / "validated" / "pdfs").glob("*.pdf"))
    check(
        "reference catalogue",
        len(catalog_rows) >= 30 and persistent >= 30,
        f"{len(catalog_rows)} records; {persistent} persistent identifiers/links",
    )
    check(
        "unique core PDFs",
        len(local_pdfs) == 5,
        f"{len(local_pdfs)} non-duplicate supplied PDFs retained",
    )

    expected_figures = [f"Figure 4.{index}." for index in range(1, 8)]
    missing_figures = [caption for caption in expected_figures if caption not in text]
    check(
        "thesis figures",
        not missing_figures,
        "seven numbered analytical figures present"
        if not missing_figures
        else f"missing={missing_figures}",
    )

    primary = pd.read_csv(ROOT / "outputs" / "tables" / "primary_policy_comparison.csv")
    values = primary.set_index("policy")
    expected_results = {
        "history coverage": f"{100 * values.loc['history', 'coverage']:.2f}%",
        "current coverage": f"{100 * values.loc['current', 'coverage']:.2f}%",
        "matched coverage": f"{100 * values.loc['frequency_matched', 'coverage']:.2f}%",
        "history recall": f"{100 * values.loc['history', 'designated_recall']:.2f}%",
        "history FPR": f"{100 * values.loc['history', 'fpr']:.2f}%",
    }
    missing_results = {
        name: value for name, value in expected_results.items() if value not in text
    }
    check(
        "result-to-table consistency",
        not missing_results,
        "headline percentages match verified CSV outputs"
        if not missing_results
        else f"missing={missing_results}",
    )
    check(
        "critical limitation retained",
        "no tool-wear failures were detected" in text.lower()
        and "0.00%" in text,
        "zero TWF recall is stated in narrative and tables",
    )

    placeholders = {
        "[STUDENT NAME]",
        "[STUDENT ID]",
        "[DEPARTMENT NAME]",
        "[UNIVERSITY NAME]",
        "[SUPERVISOR NAME]",
    }
    present_placeholders = {value for value in placeholders if value in text}
    check(
        "personal-information placeholders",
        present_placeholders == placeholders,
        f"present={sorted(present_placeholders)}",
    )

    suspicious = ["TODO", "CITATION NEEDED", "undefined reference", "225/323", "69.66%"]
    found_suspicious = [value for value in suspicious if value.lower() in text.lower()]
    check(
        "draft residue",
        not found_suspicious,
        f"forbidden provisional markers found={found_suspicious}",
    )

    with zipfile.ZipFile(DOCX) as archive:
        media = [name for name in archive.namelist() if name.startswith("word/media/")]
        png_media = [name for name in media if name.lower().endswith(".png")]
    check(
        "editable Word export",
        DOCX.stat().st_size > 100_000 and len(png_media) >= 7,
        f"{DOCX.stat().st_size:,} bytes; {len(png_media)} embedded PNG figures",
    )

    failures = [item for item in checks if item["status"] == "FAIL"]
    result = {
        "status": "PASS" if not failures else "FAIL",
        "checks_passed": len(checks) - len(failures),
        "checks_total": len(checks),
        "pdf_pages": pages,
        "pdf_words": words,
        "unique_citations": len(cited),
        "reference_catalogue_records": len(catalog_rows),
        "checks": checks,
    }
    (BUILD / "THESIS_V1_QA.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# Thesis Version 1 quality report",
        "",
        f"Overall status: **{result['status']}**",
        "",
        f"Checks passed: **{result['checks_passed']}/{result['checks_total']}**",
        "",
        "| Check | Status | Evidence |",
        "|---|---:|---|",
    ]
    lines.extend(
        f"| {item['check']} | {item['status']} | {item['evidence']} |"
        for item in checks
    )
    lines.extend(
        [
            "",
            "The PDF is the authoritative rendered draft. The DOCX is provided for editing and "
            "must be visually reviewed after any Word-side changes.",
            "",
        ]
    )
    (BUILD / "THESIS_V1_QA.md").write_text("\n".join(lines), encoding="utf-8")
    if failures:
        raise RuntimeError(
            "Thesis verification failed: "
            + ", ".join(item["check"] for item in failures)
        )
    print(
        f"Thesis QA PASS: {len(checks)}/{len(checks)} checks, "
        f"{pages} pages, {words:,} words, {len(cited)} citations."
    )


if __name__ == "__main__":
    main()
