"""Create prespecified uncertainty analyses and thesis-ready result tables."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
PRIMARY_POLICIES = [
    "history",
    "current",
    "frequency_matched",
    "fixed_C",
    "random",
    "round_robin",
    "staleness",
    "fixed_A",
    "fixed_B",
    "xgboost_history",
    "oracle",
]
STOCHASTIC = {"random", "frequency_matched", "global_matched"}
RATE_DEFINITIONS = {
    "coverage": ("covered", "designated_failure"),
    "designated_recall": ("designated_caught", "designated_failure"),
    "all_recall": ("tp", "all_failure"),
    "fpr": ("fp", "normal"),
    "mean_sensors": ("cost_sum", "scored"),
}


def collapse_systems(system: pd.DataFrame, policy: str) -> pd.DataFrame:
    part = system.query("order == 'date' and policy == @policy").copy()
    numeric = [
        "scored", "normal", "all_failure", "designated_failure", "random_failure",
        "covered", "designated_caught", "random_caught", "tp", "fp", "cost_sum",
    ]
    if policy in STOCHASTIC:
        return part.groupby("System", as_index=False)[numeric].mean()
    assert part.seed.eq(-1).all()
    return part[["System", *numeric]].sort_values("System").reset_index(drop=True)


def rate(numerator: np.ndarray, denominator: np.ndarray) -> np.ndarray:
    return np.divide(
        numerator,
        denominator,
        out=np.full_like(numerator, np.nan, dtype=float),
        where=denominator != 0,
    )


def interval(values: np.ndarray) -> tuple[float, float]:
    return tuple(np.nanpercentile(values, [2.5, 97.5]))


def sign_probability(values: np.ndarray) -> float:
    return float(min(1.0, 2 * min(np.mean(values <= 0), np.mean(values >= 0))))


def weighted_ap_draws(
    frame: pd.DataFrame, draws: np.ndarray, system_to_column: dict[int, int]
) -> np.ndarray:
    scores = frame.score.to_numpy(dtype=float)
    labels = frame.failure_all.to_numpy(dtype=np.int8)
    system_columns = frame.System.map(system_to_column).to_numpy(dtype=int)
    order = np.argsort(-scores, kind="mergesort")
    scores = scores[order]
    labels = labels[order]
    system_columns = system_columns[order]
    endpoints = np.flatnonzero(np.r_[scores[:-1] != scores[1:], True])
    output = np.empty(len(draws), dtype=float)
    for index, draw in enumerate(draws):
        weights = draw[system_columns]
        cumulative_total = np.cumsum(weights)
        cumulative_positive = np.cumsum(weights * labels)
        positive_at_threshold = cumulative_positive[endpoints]
        total_at_threshold = cumulative_total[endpoints]
        positive_increment = np.diff(np.r_[0, positive_at_threshold])
        total_positive = positive_at_threshold[-1]
        precision = np.divide(
            positive_at_threshold,
            total_at_threshold,
            out=np.zeros_like(positive_at_threshold, dtype=float),
            where=total_at_threshold > 0,
        )
        output[index] = (
            np.sum(positive_increment * precision) / total_positive
            if total_positive > 0 else np.nan
        )
    return output


def run(source: Path, destination: Path) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    per_seed = pd.read_csv(source / "per_seed_metrics.csv")
    system = pd.read_csv(source / "system_metrics.csv.gz")
    predictions = pd.read_csv(source / "primary_predictions.csv.gz")

    systems = np.sort(system.System.unique())
    system_to_column = {int(value): index for index, value in enumerate(systems)}
    rng = np.random.default_rng(2026)
    bootstrap_draws = rng.multinomial(
        len(systems), np.repeat(1 / len(systems), len(systems)), size=20_000
    ).astype(np.int16)

    primary_rows: list[dict] = []
    bootstrap_rates: dict[str, dict[str, np.ndarray]] = {}
    primary_seed = per_seed.query(
        "order == 'date' and detector == 'random_forest' and target_fpr == 0.01"
    )
    for policy in PRIMARY_POLICIES:
        collapsed = collapse_systems(system, policy).set_index("System").loc[systems]
        policy_rates: dict[str, np.ndarray] = {}
        result: dict[str, float | int | str] = {
            "policy": policy,
            "seeds": 30 if policy in STOCHASTIC else 1,
        }
        for name, (numerator, denominator) in RATE_DEFINITIONS.items():
            numerator_values = collapsed[numerator].to_numpy(dtype=float)
            denominator_values = collapsed[denominator].to_numpy(dtype=float)
            samples = rate(
                bootstrap_draws @ numerator_values,
                bootstrap_draws @ denominator_values,
            )
            policy_rates[name] = samples
            point = numerator_values.sum() / denominator_values.sum()
            low, high = interval(samples)
            result[name] = point
            result[f"{name}_ci_low"] = low
            result[f"{name}_ci_high"] = high

        selected = primary_seed.query("policy == @policy")
        result["precision"] = selected.precision.mean()
        result["f1"] = selected.f1.mean()
        result["average_precision"] = selected.average_precision.mean()
        result["average_precision_seed_sd"] = selected.average_precision.std(ddof=1)
        primary_rows.append(result)
        bootstrap_rates[policy] = policy_rates

    primary = pd.DataFrame(primary_rows)
    primary["policy"] = pd.Categorical(
        primary.policy, categories=PRIMARY_POLICIES, ordered=True
    )
    primary.sort_values("policy").to_csv(
        destination / "primary_policy_comparison.csv", index=False
    )

    comparison_policies = [
        "current", "frequency_matched", "fixed_C", "random", "round_robin",
        "staleness", "fixed_A", "fixed_B",
    ]
    difference_rows: list[dict] = []
    for comparator in comparison_policies:
        row: dict[str, float | str] = {"comparison": f"history - {comparator}"}
        for metric in RATE_DEFINITIONS:
            differences = (
                bootstrap_rates["history"][metric]
                - bootstrap_rates[comparator][metric]
            )
            low, high = interval(differences)
            row[f"{metric}_difference"] = float(np.nanmean(differences))
            row[f"{metric}_ci_low"] = low
            row[f"{metric}_ci_high"] = high
            row[f"{metric}_two_sided_probability"] = sign_probability(differences)
        difference_rows.append(row)
    differences = pd.DataFrame(difference_rows)
    for column in (
        "average_precision_difference", "average_precision_ci_low",
        "average_precision_ci_high", "average_precision_two_sided_probability",
    ):
        differences[column] = np.nan

    ap_policies = ["history", "current", "fixed_C", "round_robin", "staleness", "oracle"]
    ap_rng = np.random.default_rng(2027)
    ap_draws = ap_rng.multinomial(
        len(systems), np.repeat(1 / len(systems), len(systems)), size=3_000
    ).astype(np.int16)
    ap_samples: dict[str, np.ndarray] = {}
    ap_rows: list[dict] = []
    for policy in ap_policies:
        frame = predictions.query(
            "order == 'date' and policy == @policy and seed == -1 and "
            "detector == 'random_forest'"
        )
        samples = weighted_ap_draws(frame, ap_draws, system_to_column)
        ap_samples[policy] = samples
        low, high = interval(samples)
        ap_rows.append(
            {
                "policy": policy,
                "average_precision": primary.set_index("policy").loc[policy, "average_precision"],
                "ci_low": low,
                "ci_high": high,
            }
        )
    pd.DataFrame(ap_rows).to_csv(destination / "average_precision_bootstrap.csv", index=False)
    for policy in [value for value in ap_policies if value != "history"]:
        diff = ap_samples["history"] - ap_samples[policy]
        low, high = interval(diff)
        differences.loc[len(differences)] = {
            "comparison": f"history - {policy} (AP only)",
            "average_precision_difference": float(np.mean(diff)),
            "average_precision_ci_low": low,
            "average_precision_ci_high": high,
            "average_precision_two_sided_probability": sign_probability(diff),
        }
    differences.to_csv(destination / "paired_bootstrap_differences.csv", index=False)

    selected_policies = [
        "history", "current", "frequency_matched", "fixed_C", "random", "oracle"
    ]
    mode_rows: list[dict] = []
    diagnostics = [
        "Heat Dissipation Failure", "Power Failure", "Overstrain Failure",
        "Tool Wear Failure", "Random Failures",
    ]
    pred_primary = predictions.query(
        "order == 'date' and detector == 'random_forest' and policy in @selected_policies"
    )
    for policy in selected_policies:
        part = pred_primary.query("policy == @policy")
        for diagnostic in diagnostics:
            mode = part.query("Diagnostic == @diagnostic")
            by_seed = mode.groupby("seed", observed=True).apply(
                lambda value: pd.Series(
                    {
                        "failures": len(value),
                        "covered": (
                            value.action.eq(value.required_index).mean()
                            if diagnostic != "Random Failures" else np.nan
                        ),
                        "recall": value.alarm_0p010.mean(),
                    }
                ),
                include_groups=False,
            )
            mode_rows.append(
                {
                    "policy": policy,
                    "diagnostic": diagnostic,
                    "failures": int(round(by_seed.failures.mean())),
                    "coverage": by_seed.covered.mean(),
                    "recall": by_seed.recall.mean(),
                    "seed_sd_coverage": by_seed.covered.std(ddof=1),
                    "seed_sd_recall": by_seed.recall.std(ddof=1),
                }
            )
    pd.DataFrame(mode_rows).to_csv(destination / "failure_mode_results.csv", index=False)

    budget = per_seed.query(
        "order == 'date' and detector == 'random_forest' and policy in @selected_policies"
    ).groupby(["policy", "target_fpr"], as_index=False).agg(
        coverage=("coverage", "mean"),
        designated_recall=("designated_recall", "mean"),
        all_recall=("all_recall", "mean"),
        precision=("precision", "mean"),
        f1=("f1", "mean"),
        actual_fpr=("fpr", "mean"),
        average_precision=("average_precision", "mean"),
    )
    budget.to_csv(destination / "false_alarm_budget_results.csv", index=False)

    detectors = per_seed.query(
        "order == 'date' and policy == 'history' and target_fpr == 0.01"
    )[
        [
            "detector", "coverage", "designated_recall", "all_recall", "precision",
            "f1", "fpr", "average_precision", "mean_sensors",
        ]
    ]
    detectors.to_csv(destination / "detector_sensitivity.csv", index=False)

    orders = per_seed.query(
        "policy in @selected_policies and detector == 'random_forest' and target_fpr == 0.01"
    ).groupby(["order", "policy"], as_index=False).agg(
        coverage=("coverage", "mean"),
        designated_recall=("designated_recall", "mean"),
        all_recall=("all_recall", "mean"),
        fpr=("fpr", "mean"),
        average_precision=("average_precision", "mean"),
        mean_sensors=("mean_sensors", "mean"),
    )
    orders.to_csv(destination / "acquisition_order_sensitivity.csv", index=False)

    action_rows: list[dict] = []
    for policy in selected_policies:
        part = pred_primary.query("policy == @policy")
        shares = part.groupby("seed", observed=True).action.value_counts(normalize=True).unstack(
            fill_value=0
        )
        action_rows.append(
            {
                "policy": policy,
                "share_A": shares.get(0, pd.Series([0.0])).mean(),
                "share_B": shares.get(1, pd.Series([0.0])).mean(),
                "share_C": shares.get(2, pd.Series([0.0])).mean(),
            }
        )
    pd.DataFrame(action_rows).to_csv(destination / "action_distribution.csv", index=False)

    tie_rows: list[dict] = []
    for policy in ["history", "current", "fixed_C", "round_robin", "staleness", "oracle"]:
        frame = predictions.query(
            "order == 'date' and detector == 'random_forest' and "
            "policy == @policy and seed == -1"
        )
        for analysis, part in (
            ("all_scored", frame),
            ("exclude_timestamp_ties", frame.loc[~frame.tie_with_previous.astype(bool)]),
        ):
            designated = part.failure_deterministic.astype(bool)
            tie_rows.append(
                {
                    "policy": policy,
                    "analysis": analysis,
                    "scored": len(part),
                    "designated_failures": int(designated.sum()),
                    "coverage": part.loc[designated, "action"].eq(
                        part.loc[designated, "required_index"]
                    ).mean(),
                    "designated_recall": part.loc[designated, "alarm_0p010"].mean(),
                    "fpr": part.loc[part.failure_all.eq(0), "alarm_0p010"].mean(),
                }
            )
    pd.DataFrame(tie_rows).to_csv(destination / "timestamp_tie_sensitivity.csv", index=False)

    manifest = {
        "status": "complete",
        "primary_system_bootstrap_draws": len(bootstrap_draws),
        "average_precision_bootstrap_draws": len(ap_draws),
        "systems": len(systems),
        "primary_order": "date",
        "primary_detector": "random_forest",
        "primary_target_fpr": 0.01,
        "note": (
            "Average Precision bootstrap intervals cover deterministic policies. "
            "Stochastic-policy AP is summarized over 30 prespecified seeds."
        ),
    }
    (destination / "analysis_manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=ROOT / "outputs/runs/final")
    parser.add_argument("--destination", type=Path, default=ROOT / "outputs/tables")
    arguments = parser.parse_args()
    run(arguments.source, arguments.destination)
