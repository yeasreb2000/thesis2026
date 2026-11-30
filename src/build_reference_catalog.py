"""Build a human-checkable reference catalogue from the thesis BibTeX file."""

from __future__ import annotations

import csv
import json
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BIB = ROOT / "references" / "validated" / "references.bib"
OUTPUT = ROOT / "references" / "validated" / "REFERENCE_CATALOG.csv"

LOCAL_PDFS = {
    "Lebbie2026": "pdfs/Lebbie_et_al_2026_Hidden_Faults.pdf",
    "Autran2024": "pdfs/Autran_et_al_2024_AI4I_PMDI.pdf",
    "Matzka2020": "pdfs/Matzka_2020_AI4I.pdf",
    "Ahmmed2026": "pdfs/Ahmmed_et_al_2026_Federated_PdM.pdf",
    "Zhao2025": "pdfs/Zhao_et_al_2025_AI4I_SHAP.pdf",
}

CATEGORIES = {
    "core benchmark and gap": {
        "Lebbie2026", "Autran2024", "Matzka2020", "Ahmmed2026", "Zhao2025"
    },
    "predictive maintenance background": {
        "Carvalho2019", "Zonta2020", "Jardine2006", "Susto2015", "Ran2019",
        "Lei2018", "Zhao2019Deep", "Khan2018", "Tsallis2025", "Azeta2026",
        "Rajaoarisoa2025", "Dereci2024", "Xiao2025",
    },
    "models, imbalance, and evaluation": {
        "Chen2016", "Breiman2001", "Pedregosa2011", "Saito2015", "Davis2006",
        "He2009", "Chicco2020", "Pimentel2014", "Branco2016", "Galar2012",
        "Krawczyk2016", "Kuhn2013", "Alnahhal2026",
    },
    "missing data and temporal history": {
        "Che2018", "VanBuuren2011", "Stekhoven2012", "LittleRubin2019",
        "Josse2024", "Pierros2024", "Zhao2025Imputation", "Toye2025", "Gama2014",
    },
    "validation, uncertainty, and external datasets": {
        "Efron1993", "Roberts2017", "Bergmeir2018", "Veloso2022", "Saxena2008",
        "Matania2024", "Qahtani2026",
    },
    "explainability": {"Lundberg2017", "Ribeiro2016", "Molnar2022"},
}


def category(key: str) -> str:
    for name, keys in CATEGORIES.items():
        if key in keys:
            return name
    return "supporting literature"


def main() -> None:
    process = subprocess.run(
        ["pandoc", str(BIB), "-f", "biblatex", "-t", "csljson"],
        check=True,
        capture_output=True,
        text=True,
    )
    records = json.loads(process.stdout)
    rows = []
    for record in records:
        key = record["id"]
        authors = "; ".join(
            " ".join(value for value in (person.get("given", ""), person.get("family", "")) if value)
            for person in record.get("author", [])
        )
        year = record.get("issued", {}).get("date-parts", [[""]])[0][0]
        doi = record.get("DOI", "")
        url = record.get("URL", "") or (f"https://doi.org/{doi}" if doi else "")
        rows.append(
            {
                "citekey": key,
                "year": year,
                "authors": authors,
                "title": record.get("title", ""),
                "source": record.get("container-title", ""),
                "category": category(key),
                "doi": doi,
                "persistent_url": url,
                "local_pdf": LOCAL_PDFS.get(key, ""),
                "metadata_basis": (
                    "supplied PDF title page"
                    if key in LOCAL_PDFS
                    else "bibliography record and persistent identifier"
                ),
            }
        )
    with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} references to {OUTPUT}")


if __name__ == "__main__":
    main()
