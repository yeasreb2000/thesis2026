"""Shared data, feature and model utilities for the thesis experiment."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from sklearn.utils.class_weight import compute_sample_weight
from xgboost import XGBClassifier

from audit_data import load_and_validate


ROOT = Path(__file__).resolve().parents[1]
SENSORS = ["air", "process", "speed", "torque", "wear"]
TYPES = ["L", "M", "H"]
MASKS = np.array(
    [
        [True, True, True, False, False],
        [False, False, True, True, False],
        [False, False, False, True, True],
    ],
    dtype=bool,
)
ACTION_NAMES = np.array(["A", "B", "C"])
ACTION_INDEX = {name: index for index, name in enumerate(ACTION_NAMES)}
TARGET_INDEX = {"A": 0, "B": 1, "C": 2, "N": 3}
FPR_TARGETS = (0.005, 0.01, 0.02, 0.05)


def load_master() -> pd.DataFrame:
    master, _ = load_and_validate()
    master = master.sort_values("UDI").reset_index(drop=True)
    master["required_index"] = master["required_control"].map(TARGET_INDEX).astype(np.int8)
    return master


def order_frame(frame: pd.DataFrame, order: str) -> pd.DataFrame:
    if order == "date":
        columns = ["System", "time", "UDI"]
    elif order == "udi":
        columns = ["System", "UDI"]
    else:
        raise ValueError(f"Unknown acquisition order: {order}")
    ordered = frame.sort_values(columns).reset_index(drop=True).copy()
    ordered["position"] = ordered.groupby("System").cumcount()
    ordered["tie_with_previous"] = (
        ordered["time"].eq(ordered.groupby("System")["time"].shift(1))
        if order == "date"
        else False
    )
    ordered["has_next"] = ordered.groupby("System")["UDI"].shift(-1).notna()
    ordered["next_required_index"] = (
        ordered.groupby("System")["required_index"].shift(-1).fillna(3).astype(np.int8)
    )
    return ordered


def actions_for_seed(frame: pd.DataFrame, seed: int) -> np.ndarray:
    """Return a label-free action fixed by UDI, independent of acquisition order."""
    rng = np.random.default_rng(seed)
    by_udi = rng.integers(0, 3, size=10_000, dtype=np.int8)
    actions = by_udi[frame["UDI"].to_numpy(dtype=int) - 1]
    actions[frame["position"].to_numpy() == 0] = 0
    return actions


@dataclass
class Sequence:
    frame: pd.DataFrame
    medians: np.ndarray

    def __post_init__(self) -> None:
        self.frame = self.frame.reset_index(drop=True)
        self.clean = self.frame[SENSORS].to_numpy(dtype=float)
        self.rows = np.arange(len(self.frame))
        self.position = self.frame["position"].to_numpy(dtype=int)
        self.systems = self.frame["System"].to_numpy(dtype=int)
        self.system_codes, unique_systems = pd.factorize(self.frame["System"], sort=False)
        self.n_systems = len(unique_systems)
        self.groups = [values for _, values in self.frame.groupby("System", sort=False).indices.items()]
        self.rows_by_position = [
            np.flatnonzero(self.position == position)
            for position in range(int(self.position.max()) + 1)
        ]

        type_identity = np.eye(3, dtype=float)
        type_values = type_identity[[TYPES.index(value) for value in self.frame["Type"]]]
        action_identity = np.eye(3, dtype=float)
        views = []
        for action, mask in enumerate(MASKS):
            values = np.where(mask, self.clean, self.medians)
            missing = np.tile(~mask, (len(self.frame), 1)).astype(float)
            selected = np.tile(action_identity[action], (len(self.frame), 1))
            views.append(np.column_stack([values, missing, type_values, selected]))
        self.views = np.asarray(views)
        assert self.views.shape == (3, len(self.frame), 16)

    def scheduler_examples(self, seeds: range = range(7000, 7005)) -> tuple[np.ndarray, np.ndarray]:
        features: list[np.ndarray] = []
        targets: list[np.ndarray] = []
        target_values = self.frame["next_required_index"].to_numpy(dtype=np.int8)
        has_next = self.frame["has_next"].to_numpy(dtype=bool)

        for seed in seeds:
            actions = actions_for_seed(self.frame, seed)
            states = self.states_for_actions(actions)
            features.append(states[has_next])
            targets.append(target_values[has_next])

        x = np.concatenate(features)
        y = np.concatenate(targets)
        assert x.shape[1] == 31
        assert set(np.unique(y)) == {0, 1, 2, 3}
        return x, y

    def states_for_actions(self, actions: np.ndarray) -> np.ndarray:
        states = np.zeros((len(self.frame), 31), dtype=float)
        last_values = np.tile(self.medians, (self.n_systems, 1))
        last_positions = np.full((self.n_systems, 5), -1, dtype=int)
        for position, rows in enumerate(self.rows_by_position):
            codes = self.system_codes[rows]
            ages = np.where(
                last_positions[codes] >= 0,
                position - last_positions[codes] - 1,
                0,
            )
            history = np.column_stack(
                [
                    last_values[codes],
                    (last_positions[codes] < 0).astype(float),
                    np.log1p(ages),
                ]
            )
            states[rows] = np.column_stack([self.views[actions[rows], rows], history])
            for sensor in range(5):
                observed = MASKS[actions[rows], sensor]
                observed_rows = rows[observed]
                observed_codes = codes[observed]
                last_values[observed_codes, sensor] = self.clean[observed_rows, sensor]
                last_positions[observed_codes, sensor] = position
        return states

    def dynamic_actions(self, model, history: bool) -> tuple[np.ndarray, np.ndarray]:
        actions = np.zeros(len(self.frame), dtype=np.int8)
        states = np.zeros((len(self.frame), 31), dtype=float)
        width = 31 if history else 16
        last_values = np.tile(self.medians, (self.n_systems, 1))
        last_positions = np.full((self.n_systems, 5), -1, dtype=int)
        for position, rows in enumerate(self.rows_by_position):
            codes = self.system_codes[rows]
            ages = np.where(
                last_positions[codes] >= 0,
                position - last_positions[codes] - 1,
                0,
            )
            history_features = np.column_stack(
                [
                    last_values[codes],
                    (last_positions[codes] < 0).astype(float),
                    np.log1p(ages),
                ]
            )
            states[rows] = np.column_stack(
                [self.views[actions[rows], rows], history_features]
            )
            probabilities = model.predict_proba(states[rows, :width])
            has_next = self.frame.loc[rows, "has_next"].to_numpy(dtype=bool)
            next_rows = rows[has_next] + 1
            assert np.array_equal(
                self.system_codes[next_rows], self.system_codes[rows[has_next]]
            )
            actions[next_rows] = np.argmax(probabilities[has_next, :3], axis=1)
            for sensor in range(5):
                observed = MASKS[actions[rows], sensor]
                observed_rows = rows[observed]
                observed_codes = codes[observed]
                last_values[observed_codes, sensor] = self.clean[observed_rows, sensor]
                last_positions[observed_codes, sensor] = position
        return actions, states

    def staleness_actions(self) -> np.ndarray:
        actions = np.zeros(len(self.frame), dtype=np.int8)
        for group in self.groups:
            last_positions = np.full(5, -1, dtype=int)
            for offset, row in enumerate(group):
                position = self.position[row]
                if offset:
                    ages = np.where(last_positions >= 0, position - last_positions, position + 1)
                    priorities = np.array([ages[mask].mean() for mask in MASKS])
                    actions[row] = int(np.argmax(priorities))
                mask = MASKS[actions[row]]
                last_positions[mask] = position
        return actions

    def matched_actions(self, reference: np.ndarray, seed: int, within_system: bool) -> np.ndarray:
        actions = reference.copy()
        scored = self.position > 0
        if within_system:
            for group in self.groups:
                rows = group[scored[group]]
                rng = np.random.default_rng(seed * 10_000 + int(self.systems[group[0]]))
                actions[rows] = rng.permutation(reference[rows])
        else:
            rng = np.random.default_rng(seed)
            actions[scored] = rng.permutation(reference[scored])
        return actions


def training_medians(frame: pd.DataFrame) -> np.ndarray:
    values = frame[SENSORS].to_numpy(dtype=float)
    assert np.isfinite(values).all()
    return np.median(values, axis=0)


def train_detectors(sequence: Sequence) -> dict[str, object]:
    x = np.concatenate(sequence.views, axis=0)
    labels = sequence.frame["failure_all"].to_numpy(dtype=np.int8)
    y = np.tile(labels, 3)
    negative, positive = np.bincount(y, minlength=2)

    models: dict[str, object] = {
        "random_forest": RandomForestClassifier(
            n_estimators=300,
            min_samples_leaf=2,
            max_features="sqrt",
            class_weight="balanced_subsample",
            random_state=2026,
            n_jobs=-1,
        ),
        "logistic": make_pipeline(
            StandardScaler(),
            LogisticRegression(
                class_weight="balanced",
                C=1.0,
                max_iter=2000,
                random_state=2026,
            ),
        ),
        "decision_tree": DecisionTreeClassifier(
            max_depth=8,
            min_samples_leaf=3,
            class_weight="balanced",
            random_state=2026,
        ),
        "xgboost": XGBClassifier(
            n_estimators=500,
            max_depth=4,
            learning_rate=0.05,
            subsample=0.8,
            colsample_bytree=0.8,
            scale_pos_weight=negative / positive,
            objective="binary:logistic",
            eval_metric="logloss",
            random_state=2026,
            n_jobs=-1,
            tree_method="hist",
        ),
    }
    for model in models.values():
        model.fit(x, y)
    return models


def train_schedulers(sequence: Sequence) -> dict[str, object]:
    x, y = sequence.scheduler_examples()
    common = dict(
        n_estimators=200,
        min_samples_leaf=3,
        max_features="sqrt",
        class_weight="balanced_subsample",
        n_jobs=-1,
    )
    history = RandomForestClassifier(random_state=7070, **common).fit(x, y)
    current = RandomForestClassifier(random_state=7071, **common).fit(x[:, :16], y)

    sample_weight = compute_sample_weight(class_weight="balanced", y=y)
    xgboost_history = XGBClassifier(
        n_estimators=300,
        max_depth=4,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        objective="multi:softprob",
        num_class=4,
        eval_metric="mlogloss",
        random_state=7070,
        n_jobs=-1,
        tree_method="hist",
    ).fit(x, y, sample_weight=sample_weight)
    return {"history": history, "current": current, "xgboost_history": xgboost_history}


def detector_score_cube(models: dict[str, object], sequence: Sequence) -> dict[str, np.ndarray]:
    cubes = {}
    for name, model in models.items():
        cubes[name] = np.round(
            np.asarray(
                [model.predict_proba(sequence.views[action])[:, 1] for action in range(3)]
            ),
            decimals=12,
        )
    return cubes


def validation_cutoff(scores: np.ndarray, target_fpr: float) -> tuple[float, int]:
    """Return the least restrictive cutoff that respects the tied-score budget."""
    unique, counts = np.unique(scores, return_counts=True)
    allowed = int(np.floor(len(scores) * target_fpr))
    cumulative = np.cumsum(counts[::-1])
    eligible = unique[::-1][cumulative <= allowed]
    cutoff = eligible[-1] if len(eligible) else np.nextafter(unique[-1], np.inf)
    false_alarms = int(np.count_nonzero(scores >= cutoff))
    assert false_alarms <= allowed
    return float(cutoff), false_alarms


def policy_actions(sequence: Sequence, schedulers: dict[str, object]) -> list[tuple[str, int, np.ndarray]]:
    history, _ = sequence.dynamic_actions(schedulers["history"], history=True)
    current, _ = sequence.dynamic_actions(schedulers["current"], history=False)
    xgb_history, _ = sequence.dynamic_actions(schedulers["xgboost_history"], history=True)

    policies: list[tuple[str, int, np.ndarray]] = [
        ("history", -1, history),
        ("current", -1, current),
        ("xgboost_history", -1, xgb_history),
        ("fixed_A", -1, np.where(sequence.position == 0, 0, 0).astype(np.int8)),
        ("fixed_B", -1, np.where(sequence.position == 0, 0, 1).astype(np.int8)),
        ("fixed_C", -1, np.where(sequence.position == 0, 0, 2).astype(np.int8)),
        ("round_robin", -1, (sequence.position % 3).astype(np.int8)),
        ("staleness", -1, sequence.staleness_actions()),
    ]

    required = sequence.frame["required_index"].to_numpy(dtype=np.int8)
    deterministic = sequence.frame["failure_deterministic"].to_numpy(dtype=bool)
    oracle = history.copy()
    oracle[deterministic & (sequence.position > 0)] = required[
        deterministic & (sequence.position > 0)
    ]
    policies.append(("oracle", -1, oracle))

    for seed in range(30):
        policies.extend(
            [
                ("random", seed, actions_for_seed(sequence.frame, 9000 + seed)),
                (
                    "frequency_matched",
                    seed,
                    sequence.matched_actions(history, seed=10_000 + seed, within_system=True),
                ),
                (
                    "global_matched",
                    seed,
                    sequence.matched_actions(history, seed=11_000 + seed, within_system=False),
                ),
            ]
        )
    return policies
