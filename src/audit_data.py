"""Validate and pair the authoritative AI4I 2020 and AI4I-PMDI files."""

from __future__ import annotations

import hashlib
import json
import platform
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "outputs" / "audit"

CLEAN_PATH = RAW / "ai4i2020.csv"
PMDI_PATH = RAW / "AI4I-PMDI.csv"

CLEAN_SENSORS = [
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]",
]
PMDI_SENSORS = [
    "Air temperature (K)",
    "Process temperature (K)",
    "Rotational speed (rpm)",
    "Torque (Nm)",
    "Tool wear (min)",
]
STANDARD_SENSORS = ["air", "process", "speed", "torque", "wear"]

CONTROL_MASK = {
    "A": np.array([True, True, True, False, False]),
    "B": np.array([False, False, True, True, False]),
    "C": np.array([False, False, False, True, True]),
}
REQUIRED_CONTROL = {
    "Heat Dissipation Failure": "A",
    "Power Failure": "B",
    "Overstrain Failure": "C",
    "Tool Wear Failure": "C",
    "Random Failures": "N",
    "No failure": "N",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def json_ready(value):
    if isinstance(value, dict):
        return {str(key): json_ready(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_ready(item) for item in value]
    if isinstance(value, (np.integer, np.floating)):
        return value.item()
    return value


def load_and_validate() -> tuple[pd.DataFrame, dict]:
    clean = pd.read_csv(CLEAN_PATH)
    pmdi = pd.read_csv(PMDI_PATH)

    assert clean.shape == (10_000, 14)
    assert pmdi.shape == (10_000, 12)
    assert clean["UDI"].is_unique and pmdi["UDI"].is_unique
    assert set(clean["UDI"]) == set(pmdi["UDI"])

    clean = clean.set_index("UDI").sort_index()
    pmdi = pmdi.set_index("UDI").sort_index()
    assert clean.index.equals(pmdi.index)
    assert clean["Product ID"].equals(pmdi["Product ID"])
    assert clean["Type"].equals(pmdi["Type"])

    complete = clean[CLEAN_SENSORS].to_numpy(dtype=float)
    published = pmdi[PMDI_SENSORS].to_numpy(dtype=float)
    observed = np.isfinite(published)
    expected_mask = np.vstack([CONTROL_MASK[value] for value in pmdi["Control"]])
    assert np.array_equal(observed, expected_mask)
    assert np.isfinite(complete).all()
    assert np.array_equal(complete[observed], published[observed])

    diagnostic = pmdi["Diagnostic"]
    assert diagnostic.isin(REQUIRED_CONTROL).all()
    failure_all = diagnostic.ne("No failure")
    deterministic = diagnostic.isin(
        [
            "Heat Dissipation Failure",
            "Power Failure",
            "Overstrain Failure",
            "Tool Wear Failure",
        ]
    )

    master = pmdi[["Date", "System", "Control", "Product ID", "Type", "Diagnostic"]].copy()
    master = master.rename(columns={"Control": "published_control"})
    master["time"] = pd.to_datetime(master["Date"], dayfirst=True, errors="raise")
    master[STANDARD_SENSORS] = complete
    master["failure_all"] = failure_all.astype(np.int8)
    master["failure_deterministic"] = deterministic.astype(np.int8)
    master["required_control"] = diagnostic.map(REQUIRED_CONTROL)
    master = master.reset_index()

    date_order = master.sort_values(["System", "time", "UDI"]).copy()
    date_order["date_position"] = date_order.groupby("System").cumcount()
    date_order["date_has_next"] = date_order.groupby("System")["UDI"].shift(-1).notna()
    date_order["date_next_udi"] = date_order.groupby("System")["UDI"].shift(-1)
    date_order["date_next_required"] = date_order.groupby("System")["required_control"].shift(-1)

    udi_order = master.sort_values(["System", "UDI"]).copy()
    udi_order["udi_position"] = udi_order.groupby("System").cumcount()

    date_diffs = date_order.groupby("System")["UDI"].diff()
    wear_diffs = date_order.groupby("System")["wear"].diff()
    scored_date = date_order[date_order["date_position"].gt(0)]
    scored_udi = udi_order[udi_order["udi_position"].gt(0)]

    control_diagnostic = pd.crosstab(pmdi["Diagnostic"], pmdi["Control"])
    control_diagnostic.to_csv(OUT / "published_control_by_diagnosis.csv")
    master.sort_values("UDI").to_csv(OUT / "paired_master.csv.gz", index=False)

    report = {
        "status": "PASS",
        "inputs": {
            CLEAN_PATH.name: {"sha256": sha256(CLEAN_PATH), "rows": len(clean)},
            PMDI_PATH.name: {"sha256": sha256(PMDI_PATH), "rows": len(pmdi)},
        },
        "pairing": {
            "paired_rows": len(master),
            "unique_udi": int(master["UDI"].nunique()),
            "systems": int(master["System"].nunique()),
            "product_id_mismatches": 0,
            "type_mismatches": 0,
            "observed_sensor_cells": int(observed.sum()),
            "missing_sensor_cells": int((~observed).sum()),
            "observed_value_mismatches": 0,
            "mask_mismatches": 0,
        },
        "labels": {
            "diagnostic_counts": diagnostic.value_counts().sort_index().to_dict(),
            "all_failures": int(failure_all.sum()),
            "deterministic_failures": int(deterministic.sum()),
            "random_failures": int(diagnostic.eq("Random Failures").sum()),
            "ai4i_machine_failure_count": int(clean["Machine failure"].sum()),
            "binary_label_conflicts": int(clean["Machine failure"].ne(failure_all).sum()),
        },
        "acquisition": {
            "control_counts": pmdi["Control"].value_counts().sort_index().to_dict(),
            "mean_observed_sensors": float(observed.sum(axis=1).mean()),
            "rows_at_shared_system_timestamp": int(
                master.duplicated(["System", "time"], keep=False).sum()
            ),
        },
        "ordering": {
            "date_order_scored_rows": len(scored_date),
            "date_order_scored_all_failures": int(scored_date["failure_all"].sum()),
            "date_order_scored_deterministic_failures": int(
                scored_date["failure_deterministic"].sum()
            ),
            "date_order_scored_random_failures": int(
                scored_date["Diagnostic"].eq("Random Failures").sum()
            ),
            "udi_order_scored_rows": len(scored_udi),
            "udi_order_scored_all_failures": int(scored_udi["failure_all"].sum()),
            "udi_order_scored_deterministic_failures": int(
                scored_udi["failure_deterministic"].sum()
            ),
            "udi_order_scored_random_failures": int(
                scored_udi["Diagnostic"].eq("Random Failures").sum()
            ),
            "date_order_udi_reversals": int(date_diffs.lt(0).sum()),
            "date_order_wear_reversals": int(wear_diffs.lt(0).sum()),
            "date_order_transitions": int(date_diffs.notna().sum()),
        },
        "software": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scikit_learn": sklearn.__version__,
        },
    }
    return master, json_ready(report)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    _, report = load_and_validate()
    (OUT / "data_audit.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
