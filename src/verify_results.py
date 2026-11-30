"""Independently reconcile experiment artifacts and write a verification report."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score


ROOT = Path(__file__).resolve().parents[1]
EXPECTED_INPUTS = {
    "ai4i2020.csv": "dc6630cd9b1f0f853922fad78a1b6436570d3f1ec863f1dd5c4340ac56bc8a8e",
    "AI4I-PMDI.csv": "bace1346860a1ee879f8b8111a4f48c5ee573e537a8165c2c3db6aa3812a329c",
}
ACTION_NAME = np.array(["A", "B", "C"])


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(source: Path, destination: Path) -> None:
    checks: list[dict[str, str]] = []

    def check(name: str, condition: bool, detail: str) -> None:
        checks.append(
            {"check": name, "status": "PASS" if bool(condition) else "FAIL", "detail": detail}
        )

    audit = json.loads((ROOT / "outputs/audit/data_audit.json").read_text())
    check("data audit", audit["status"] == "PASS", "The pairing and mask audit reports PASS.")
    for filename, expected in EXPECTED_INPUTS.items():
        actual = digest(ROOT / "data/raw" / filename)
        check(f"input hash: {filename}", actual == expected, actual)

    manifest = json.loads((source / "manifest.json").read_text())
    check(
        "completed run",
        manifest["status"] == "complete" and manifest["fold_limit"] is None,
        f"orders={manifest['orders']}, fold_limit={manifest['fold_limit']}",
    )
    for filename, expected in manifest["source_files"].items():
        actual = digest(ROOT / "src" / filename)
        check(f"source hash: {filename}", actual == expected, actual)

    splits = pd.read_csv(source / "splits.csv")
    split_ok = True
    for fold, group in splits.groupby("fold"):
        split_ok &= group.system.nunique() == 120
        split_ok &= group.groupby("system").size().eq(1).all()
        split_ok &= set(group.role) == {"fit", "validation", "test"}
    test_once = splits.query("role == 'test'").groupby("system").size().eq(1).all()
    check(
        "grouped partitions",
        split_ok and test_once and len(splits) == 600,
        "Every System has one role per fold and appears in outer test exactly once.",
    )

    thresholds = pd.read_csv(source / "thresholds.csv")
    allowed = np.floor(thresholds.validation_normals * thresholds.target_fpr).astype(int)
    check(
        "validation false-alarm budgets",
        thresholds.validation_false_alarms.le(allowed).all(),
        f"Checked {len(thresholds):,} fold/policy/model/budget thresholds with tied scores.",
    )

    metrics = pd.read_csv(source / "fold_metrics.csv")
    predictions = pd.read_csv(source / "primary_predictions.csv.gz")
    check(
        "prediction controls",
        predictions.action.isin([0, 1, 2]).all()
        and predictions.selected_control.eq(ACTION_NAME[predictions.action]).all(),
        f"Checked {len(predictions):,} saved predictions.",
    )
    combo_sizes = predictions.groupby(
        ["order", "policy", "seed", "detector"], observed=True
    ).size()
    check(
        "out-of-fold completeness",
        combo_sizes.eq(9_880).all(),
        f"All {len(combo_sizes)} saved combinations contain 9,880 out-of-fold rows.",
    )
    check(
        "unique row identity",
        predictions.groupby(
            ["order", "policy", "seed", "detector", "UDI"], observed=True
        ).size().eq(1).all(),
        "No UDI is duplicated inside a saved out-of-fold policy/model combination.",
    )

    fixed_ok = True
    for policy, action in (("fixed_A", 0), ("fixed_B", 1), ("fixed_C", 2)):
        fixed_ok &= predictions.query("policy == @policy").action.eq(action).all()
    oracle = predictions.query("policy == 'oracle' and failure_deterministic == 1")
    oracle_ok = oracle.action.eq(oracle.required_index).all()
    check(
        "policy invariants",
        fixed_ok and oracle_ok,
        "Fixed controls are constant and the labelled oracle covers every designated failure.",
    )

    key_columns = ["order", "fold", "policy", "seed", "detector"]
    metric_index = metrics.set_index(key_columns + ["target_fpr"])
    discrepancies: list[str] = []
    reconciled = 0
    for key, group in predictions.groupby(key_columns, sort=False, observed=True):
        labels = group.failure_all.to_numpy(dtype=bool)
        designated = group.failure_deterministic.to_numpy(dtype=bool)
        actions = group.action.to_numpy(dtype=int)
        required = group.required_index.to_numpy(dtype=int)
        scores = group.score.to_numpy(dtype=float)
        ap = average_precision_score(labels, scores)
        for target in (0.005, 0.01, 0.02, 0.05):
            suffix = f"{target:.3f}".replace(".", "p")
            threshold_values = group[f"threshold_{suffix}"].unique()
            alarm = group[f"alarm_{suffix}"].to_numpy(dtype=bool)
            if len(threshold_values) != 1 or not np.array_equal(
                alarm, scores >= threshold_values[0]
            ):
                discrepancies.append(f"alarm rule {key}, {target}")
                continue
            row = metric_index.loc[(*key, target)]
            expected = {
                "covered": np.count_nonzero(designated & (actions == required)),
                "designated_caught": np.count_nonzero(designated & alarm),
                "tp": np.count_nonzero(labels & alarm),
                "fp": np.count_nonzero(~labels & alarm),
                "fn": np.count_nonzero(labels & ~alarm),
                "tn": np.count_nonzero(~labels & ~alarm),
            }
            if any(int(row[name]) != value for name, value in expected.items()):
                discrepancies.append(f"count reconciliation {key}, {target}")
            if not np.isclose(row.average_precision, ap, atol=1e-14, rtol=0):
                discrepancies.append(f"average precision {key}, {target}")
            reconciled += 1
    check(
        "prediction-to-metric reconciliation",
        not discrepancies,
        f"Recomputed {reconciled:,} saved fold evaluations; discrepancies={len(discrepancies)}.",
    )

    system = pd.read_csv(source / "system_metrics.csv.gz")
    system_keys = ["order", "fold", "policy", "seed"]
    summed = system.groupby(system_keys, as_index=False, observed=True).agg(
        scored=("scored", "sum"),
        normal=("normal", "sum"),
        all_failure=("all_failure", "sum"),
        designated_failure=("designated_failure", "sum"),
        random_failure=("random_failure", "sum"),
        covered=("covered", "sum"),
        designated_caught=("designated_caught", "sum"),
        random_caught=("random_caught", "sum"),
        tp=("tp", "sum"),
        fp=("fp", "sum"),
        cost_sum=("cost_sum", "sum"),
    )
    one_percent = metrics.query("target_fpr == 0.01 and detector == 'random_forest'")
    merged = summed.merge(one_percent, on=system_keys, suffixes=("_system", "_fold"))
    count_names = [
        "scored", "normal", "all_failure", "designated_failure", "random_failure",
        "covered", "designated_caught", "random_caught", "tp", "fp", "cost_sum",
    ]
    system_ok = all(
        merged[f"{name}_system"].eq(merged[f"{name}_fold"]).all()
        for name in count_names
    )
    check(
        "System-to-fold reconciliation",
        system_ok and len(merged) == len(summed),
        f"Reconciled {len(merged):,} primary fold/policy/seed groups.",
    )

    primary = predictions.query(
        "order == 'date' and policy == 'history' and detector == 'random_forest'"
    )
    check(
        "primary denominator",
        len(primary) == 9_880
        and primary.failure_all.sum() == 342
        and primary.failure_deterministic.sum() == 323,
        "Date order has 9,880 scored rows, 342 all failures and 323 designated failures.",
    )
    tied_udis = primary.loc[primary.tie_with_previous.astype(bool), "UDI"].nunique()
    check(
        "timestamp-tie flag",
        tied_udis == 3,
        f"Flagged {tied_udis} outcomes whose preceding inspection has the same timestamp.",
    )

    required_seeds = set(range(30))
    seed_ok = True
    for policy in ("random", "frequency_matched", "global_matched"):
        seed_ok &= set(metrics.loc[metrics.policy.eq(policy), "seed"]) == required_seeds
    check(
        "stochastic replications",
        seed_ok,
        "Random, frequency-matched and global-matched policies each use seeds 0–29.",
    )

    exact_path = destination / "exact_reproduction.json"
    if exact_path.exists():
        exact = json.loads(exact_path.read_text())
        exact_rows = exact.get("comparison", {}).get(
            "primary_predictions.csv.gz", {}
        ).get("rows", 0)
        check(
            "exact full reproduction",
            exact.get("status") == "PASS"
            and all(
                item.get("exact", False)
                for item in exact.get("comparison", {}).values()
            ),
            f"A fresh run exactly reproduced every artifact, including {exact_rows:,} prediction rows.",
        )

    failures = [item for item in checks if item["status"] == "FAIL"]
    result = {
        "status": "PASS" if not failures else "FAIL",
        "source": str(source.relative_to(ROOT)),
        "checks_passed": len(checks) - len(failures),
        "checks_total": len(checks),
        "checks": checks,
        "discrepancies": discrepancies[:20],
    }
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "verification.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# Experiment verification",
        "",
        f"Overall status: **{result['status']}**",
        "",
        f"Independent checks passed: **{result['checks_passed']}/{result['checks_total']}**",
        "",
        "| Check | Status | Evidence |",
        "|---|---:|---|",
    ]
    lines.extend(
        f"| {item['check']} | {item['status']} | {item['detail']} |" for item in checks
    )
    lines.extend(
        [
            "",
            "The verifier recomputes alarms, confusion counts, package coverage and Average "
            "Precision from the saved row-level predictions. It also reconciles System-level "
            "counts with fold-level outputs. A PASS is an internal reproducibility check, not "
            "evidence that this synthetic benchmark represents a deployed factory.",
            "",
        ]
    )
    (destination / "VERIFICATION.md").write_text("\n".join(lines), encoding="utf-8")
    if failures:
        raise RuntimeError(f"Verification failed: {[item['check'] for item in failures]}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=ROOT / "outputs/runs/final")
    parser.add_argument(
        "--destination", type=Path, default=ROOT / "outputs/verification"
    )
    arguments = parser.parse_args()
    run(arguments.source, arguments.destination)
