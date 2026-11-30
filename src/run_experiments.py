"""Run the prespecified grouped next-control experiments."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
import xgboost
from sklearn.metrics import average_precision_score
from sklearn.model_selection import StratifiedGroupKFold

from common import (
    ACTION_NAMES,
    FPR_TARGETS,
    Sequence,
    detector_score_cube,
    load_master,
    order_frame,
    policy_actions,
    train_detectors,
    train_schedulers,
    training_medians,
    validation_cutoff,
)


ROOT = Path(__file__).resolve().parents[1]
PRIMARY_DETECTOR = "random_forest"
PREDICTION_POLICIES = {
    "history",
    "current",
    "xgboost_history",
    "fixed_A",
    "fixed_B",
    "fixed_C",
    "round_robin",
    "staleness",
    "oracle",
    "random",
    "frequency_matched",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def metric_values(
    frame: pd.DataFrame,
    actions: np.ndarray,
    scores: np.ndarray,
    alarms: np.ndarray,
) -> dict[str, float | int]:
    normal = frame["failure_all"].to_numpy() == 0
    all_failure = ~normal
    designated = frame["failure_deterministic"].to_numpy(dtype=bool)
    random_failure = frame["Diagnostic"].eq("Random Failures").to_numpy()
    required = frame["required_index"].to_numpy(dtype=int)
    covered = designated & (required == actions)

    tp = int(np.count_nonzero(alarms & all_failure))
    fp = int(np.count_nonzero(alarms & normal))
    fn = int(np.count_nonzero(~alarms & all_failure))
    tn = int(np.count_nonzero(~alarms & normal))
    designated_caught = int(np.count_nonzero(alarms & designated))
    random_caught = int(np.count_nonzero(alarms & random_failure))
    sensor_cost = 2 + (actions == 0).astype(int)

    precision = tp / (tp + fp) if tp + fp else np.nan
    all_recall = tp / (tp + fn) if tp + fn else np.nan
    return {
        "scored": len(frame),
        "normal": int(normal.sum()),
        "all_failure": int(all_failure.sum()),
        "designated_failure": int(designated.sum()),
        "random_failure": int(random_failure.sum()),
        "covered": int(covered.sum()),
        "designated_caught": designated_caught,
        "random_caught": random_caught,
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "cost_sum": int(sensor_cost.sum()),
        "action_A": int(np.count_nonzero(actions == 0)),
        "action_B": int(np.count_nonzero(actions == 1)),
        "action_C": int(np.count_nonzero(actions == 2)),
        "coverage": covered.sum() / designated.sum(),
        "designated_recall": designated_caught / designated.sum(),
        "random_recall": random_caught / random_failure.sum() if random_failure.sum() else np.nan,
        "all_recall": all_recall,
        "precision": precision,
        "f1": 2 * precision * all_recall / (precision + all_recall)
        if precision + all_recall
        else np.nan,
        "fpr": fp / normal.sum(),
        "accuracy": (tp + tn) / len(frame),
        "mean_sensors": sensor_cost.mean(),
        "average_precision": average_precision_score(all_failure, scores),
    }


def aggregate_counts(group: pd.DataFrame) -> pd.Series:
    count_columns = [
        "scored",
        "normal",
        "all_failure",
        "designated_failure",
        "random_failure",
        "covered",
        "designated_caught",
        "random_caught",
        "tp",
        "fp",
        "fn",
        "tn",
        "cost_sum",
        "action_A",
        "action_B",
        "action_C",
    ]
    values = group[count_columns].sum()
    precision = values.tp / (values.tp + values.fp) if values.tp + values.fp else np.nan
    recall = values.tp / values.all_failure
    values["coverage"] = values.covered / values.designated_failure
    values["designated_recall"] = values.designated_caught / values.designated_failure
    values["random_recall"] = values.random_caught / values.random_failure
    values["all_recall"] = recall
    values["precision"] = precision
    values["f1"] = 2 * precision * recall / (precision + recall) if precision + recall else np.nan
    values["fpr"] = values.fp / values.normal
    values["accuracy"] = (values.tp + values.tn) / values.scored
    values["mean_sensors"] = values.cost_sum / values.scored
    values["fold_mean_coverage"] = group.coverage.mean()
    values["fold_sd_coverage"] = group.coverage.std(ddof=1)
    values["fold_mean_designated_recall"] = group.designated_recall.mean()
    values["fold_sd_designated_recall"] = group.designated_recall.std(ddof=1)
    return values


def save_system_metrics(
    records: list[dict],
    frame: pd.DataFrame,
    actions: np.ndarray,
    alarms: np.ndarray,
    order: str,
    fold: int,
    policy: str,
    seed: int,
) -> None:
    working = frame[
        ["System", "failure_all", "failure_deterministic", "Diagnostic", "required_index"]
    ].copy()
    working["action"] = actions
    working["alarm"] = alarms
    working["normal"] = working.failure_all.eq(0)
    working["all_failure"] = working.failure_all.eq(1)
    working["random_failure"] = working.Diagnostic.eq("Random Failures")
    working["covered"] = working.failure_deterministic.eq(1) & working.required_index.eq(
        working.action
    )
    working["designated_caught"] = working.failure_deterministic.eq(1) & working.alarm
    working["random_caught"] = working.random_failure & working.alarm
    working["tp"] = working.all_failure & working.alarm
    working["fp"] = working.normal & working.alarm
    working["cost"] = 2 + working.action.eq(0).astype(int)
    grouped = working.groupby("System", as_index=False).agg(
        scored=("System", "size"),
        normal=("normal", "sum"),
        all_failure=("all_failure", "sum"),
        designated_failure=("failure_deterministic", "sum"),
        random_failure=("random_failure", "sum"),
        covered=("covered", "sum"),
        designated_caught=("designated_caught", "sum"),
        random_caught=("random_caught", "sum"),
        tp=("tp", "sum"),
        fp=("fp", "sum"),
        cost_sum=("cost", "sum"),
    )
    grouped.insert(0, "seed", seed)
    grouped.insert(0, "policy", policy)
    grouped.insert(0, "fold", fold)
    grouped.insert(0, "order", order)
    records.extend(grouped.to_dict("records"))


def run(destination: Path, orders: tuple[str, ...], fold_limit: int | None = None) -> None:
    destination.mkdir(parents=True, exist_ok=False)
    master = load_master()
    outer_cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=2026)

    split_records: list[tuple] = []
    threshold_records: list[dict] = []
    fold_metric_records: list[dict] = []
    system_metric_records: list[dict] = []
    prediction_parts: list[pd.DataFrame] = []
    score_parts: dict[tuple, list[tuple[np.ndarray, np.ndarray]]] = defaultdict(list)

    y = master["failure_all"].to_numpy()
    groups = master["System"].to_numpy()
    for fold, (outer_train, test_index) in enumerate(
        outer_cv.split(master, y, groups), start=1
    ):
        if fold_limit is not None and fold > fold_limit:
            break
        train_validation = master.iloc[outer_train]
        inner_cv = StratifiedGroupKFold(
            n_splits=4, shuffle=True, random_state=3000 + fold
        )
        fit_local, validation_local = next(
            inner_cv.split(
                train_validation,
                train_validation["failure_all"],
                train_validation["System"],
            )
        )
        fit = train_validation.iloc[fit_local].copy()
        validation = train_validation.iloc[validation_local].copy()
        test = master.iloc[test_index].copy()

        system_sets = [set(part.System) for part in (fit, validation, test)]
        assert not (
            system_sets[0] & system_sets[1]
            or system_sets[0] & system_sets[2]
            or system_sets[1] & system_sets[2]
        )
        for role, systems in zip(("fit", "validation", "test"), system_sets, strict=True):
            split_records.extend((fold, int(system), role) for system in sorted(systems))

        medians = training_medians(fit)
        detector_training_sequence = Sequence(order_frame(fit, "date"), medians)
        detectors = train_detectors(detector_training_sequence)

        for order in orders:
            fit_sequence = Sequence(order_frame(fit, order), medians)
            validation_sequence = Sequence(order_frame(validation, order), medians)
            test_sequence = Sequence(order_frame(test, order), medians)
            schedulers = train_schedulers(fit_sequence)
            validation_policies = policy_actions(validation_sequence, schedulers)
            test_policies = policy_actions(test_sequence, schedulers)
            assert [item[:2] for item in validation_policies] == [
                item[:2] for item in test_policies
            ]

            validation_scores = detector_score_cube(detectors, validation_sequence)
            test_scores = detector_score_cube(detectors, test_sequence)
            validation_scored = validation_sequence.position > 0
            validation_normal = validation_sequence.frame["failure_all"].eq(0).to_numpy()
            test_scored = test_sequence.position > 0
            test_frame = test_sequence.frame.loc[test_scored].reset_index(drop=True)

            for validation_policy, test_policy in zip(
                validation_policies, test_policies, strict=True
            ):
                policy, seed, validation_actions = validation_policy
                test_name, test_seed, test_actions_full = test_policy
                assert (policy, seed) == (test_name, test_seed)
                test_actions = test_actions_full[test_scored]
                assert np.isin(test_actions, [0, 1, 2]).all()

                detector_names = list(detectors) if policy == "history" else [PRIMARY_DETECTOR]
                for detector_name in detector_names:
                    validation_policy_scores = validation_scores[detector_name][
                        validation_actions, validation_sequence.rows
                    ]
                    normal_validation_scores = validation_policy_scores[
                        validation_scored & validation_normal
                    ]
                    test_policy_scores = test_scores[detector_name][
                        test_actions_full, test_sequence.rows
                    ][test_scored]

                    key = (order, policy, seed, detector_name)
                    score_parts[key].append(
                        (
                            test_policy_scores,
                            test_frame["failure_all"].to_numpy(dtype=np.int8),
                        )
                    )

                    cutoffs: dict[float, float] = {}
                    alarm_columns: dict[float, np.ndarray] = {}
                    for target_fpr in FPR_TARGETS:
                        cutoff, validation_false_alarms = validation_cutoff(
                            normal_validation_scores, target_fpr
                        )
                        cutoffs[target_fpr] = cutoff
                        alarms = test_policy_scores >= cutoff
                        alarm_columns[target_fpr] = alarms
                        threshold_records.append(
                            {
                                "order": order,
                                "fold": fold,
                                "policy": policy,
                                "seed": seed,
                                "detector": detector_name,
                                "target_fpr": target_fpr,
                                "threshold": cutoff,
                                "validation_normals": len(normal_validation_scores),
                                "validation_false_alarms": validation_false_alarms,
                            }
                        )
                        values = metric_values(
                            test_frame,
                            test_actions,
                            test_policy_scores,
                            alarms,
                        )
                        fold_metric_records.append(
                            {
                                "order": order,
                                "fold": fold,
                                "policy": policy,
                                "seed": seed,
                                "detector": detector_name,
                                "target_fpr": target_fpr,
                                **values,
                            }
                        )
                        if detector_name == PRIMARY_DETECTOR and target_fpr == 0.01:
                            save_system_metrics(
                                system_metric_records,
                                test_frame,
                                test_actions,
                                alarms,
                                order,
                                fold,
                                policy,
                                seed,
                            )

                    keep_predictions = (
                        detector_name == PRIMARY_DETECTOR and policy in PREDICTION_POLICIES
                    ) or (policy == "history" and detector_name != PRIMARY_DETECTOR)
                    if keep_predictions:
                        prediction = test_frame[
                            [
                                "UDI",
                                "System",
                                "Diagnostic",
                                "failure_all",
                                "failure_deterministic",
                                "tie_with_previous",
                                "required_control",
                                "required_index",
                            ]
                        ].copy()
                        prediction.insert(0, "detector", detector_name)
                        prediction.insert(0, "seed", seed)
                        prediction.insert(0, "policy", policy)
                        prediction.insert(0, "fold", fold)
                        prediction.insert(0, "order", order)
                        prediction["action"] = test_actions
                        prediction["selected_control"] = ACTION_NAMES[test_actions]
                        prediction["score"] = test_policy_scores
                        for target_fpr, alarms in alarm_columns.items():
                            suffix = f"{target_fpr:.3f}".replace(".", "p")
                            prediction[f"threshold_{suffix}"] = cutoffs[target_fpr]
                            prediction[f"alarm_{suffix}"] = alarms.astype(np.int8)
                        prediction_parts.append(prediction)

            print(
                f"Completed fold {fold}, {order} order, "
                f"{len(test_frame):,} held-out scored inspections.",
                flush=True,
            )

    splits = pd.DataFrame(split_records, columns=["fold", "system", "role"])
    splits.to_csv(destination / "splits.csv", index=False)
    thresholds = pd.DataFrame(threshold_records)
    thresholds.to_csv(destination / "thresholds.csv", index=False)
    fold_metrics = pd.DataFrame(fold_metric_records)
    fold_metrics.to_csv(destination / "fold_metrics.csv", index=False)
    system_metrics = pd.DataFrame(system_metric_records)
    system_metrics.to_csv(destination / "system_metrics.csv.gz", index=False)
    predictions = pd.concat(prediction_parts, ignore_index=True)
    predictions.to_csv(destination / "primary_predictions.csv.gz", index=False)

    group_columns = ["order", "policy", "seed", "detector", "target_fpr"]
    per_seed = fold_metrics.groupby(group_columns, as_index=False).apply(
        aggregate_counts, include_groups=False
    )
    per_seed = per_seed.reset_index(drop=True)
    ap_lookup = {}
    for key, parts in score_parts.items():
        scores = np.concatenate([part[0] for part in parts])
        labels = np.concatenate([part[1] for part in parts])
        ap_lookup[key] = average_precision_score(labels, scores)
    per_seed["average_precision"] = [
        ap_lookup[(row.order, row.policy, row.seed, row.detector)]
        for row in per_seed.itertuples()
    ]
    per_seed.to_csv(destination / "per_seed_metrics.csv", index=False)

    rate_columns = [
        "coverage",
        "designated_recall",
        "random_recall",
        "all_recall",
        "precision",
        "f1",
        "fpr",
        "accuracy",
        "mean_sensors",
        "average_precision",
    ]
    summary = per_seed.groupby(
        ["order", "policy", "detector", "target_fpr"], as_index=False
    )[rate_columns].agg(["mean", "std"])
    summary.columns = [
        "_".join(value for value in column if value) if isinstance(column, tuple) else column
        for column in summary.columns
    ]
    summary.to_csv(destination / "policy_summary.csv", index=False)

    manifest = {
        "status": "complete",
        "source_files": {
            path.name: sha256(path)
            for path in [Path(__file__), Path(__file__).with_name("common.py")]
        },
        "software": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scikit_learn": sklearn.__version__,
            "xgboost": xgboost.__version__,
        },
        "rows": {
            "splits": len(splits),
            "thresholds": len(thresholds),
            "fold_metrics": len(fold_metrics),
            "system_metrics": len(system_metrics),
            "saved_predictions": len(predictions),
        },
        "orders": list(orders),
        "fold_limit": fold_limit,
    }
    (destination / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "outputs" / "runs" / "main",
    )
    parser.add_argument("--orders", nargs="+", choices=["date", "udi"], default=["date", "udi"])
    parser.add_argument("--fold-limit", type=int)
    arguments = parser.parse_args()
    run(arguments.output, tuple(arguments.orders), arguments.fold_limit)
