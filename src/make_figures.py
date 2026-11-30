"""Render thesis-ready figures from verified experiment artifacts."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter
from sklearn.metrics import precision_recall_curve


ROOT = Path(__file__).resolve().parents[1]
COLORS = {
    "history": "#1b6ca8",
    "current": "#e07a1f",
    "frequency_matched": "#4c956c",
    "fixed_C": "#8d5a97",
    "random": "#7a7a7a",
    "round_robin": "#bc4749",
    "staleness": "#d4a017",
    "fixed_A": "#5f6caf",
    "fixed_B": "#2a9d8f",
    "oracle": "#222222",
}
LABELS = {
    "history": "History-aware",
    "current": "Current-only",
    "frequency_matched": "Frequency-matched",
    "fixed_C": "Fixed C",
    "random": "Uniform random",
    "round_robin": "Round-robin",
    "staleness": "Staleness",
    "fixed_A": "Fixed A",
    "fixed_B": "Fixed B",
    "oracle": "Oracle reference",
}


def save(fig: plt.Figure, destination: Path, name: str) -> None:
    fig.savefig(destination / f"{name}.png", dpi=300, bbox_inches="tight")
    fig.savefig(destination / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)


def run(source: Path, tables: Path, destination: Path) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.titlesize": 12,
            "axes.labelsize": 10,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
        }
    )

    primary = pd.read_csv(tables / "primary_policy_comparison.csv").set_index("policy")
    policies = [
        "history", "current", "frequency_matched", "fixed_C", "random",
        "round_robin", "staleness",
    ]
    display = primary.loc[policies]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), sharey=True)
    for axis, metric, title in (
        (axes[0], "coverage", "Relevant-package coverage"),
        (axes[1], "designated_recall", "Designated-failure recall"),
    ):
        values = display[metric].to_numpy()
        errors = np.vstack(
            [
                values - display[f"{metric}_ci_low"].to_numpy(),
                display[f"{metric}_ci_high"].to_numpy() - values,
            ]
        )
        y = np.arange(len(display))
        axis.barh(
            y,
            values,
            xerr=errors,
            color=[COLORS[value] for value in policies],
            alpha=0.9,
            capsize=3,
        )
        axis.set_yticks(y, [LABELS[value] for value in policies])
        axis.set_xlim(0, 0.8)
        axis.xaxis.set_major_formatter(PercentFormatter(1))
        axis.set_xlabel("Pooled out-of-fold rate (95% System bootstrap CI)")
        axis.set_title(title)
        axis.grid(axis="x", alpha=0.2)
    axes[0].invert_yaxis()
    fig.suptitle("Primary comparison at the 1% validation false-alarm budget", y=1.02)
    fig.tight_layout()
    save(fig, destination, "figure_01_primary_comparison")

    budget = pd.read_csv(tables / "false_alarm_budget_results.csv")
    trade_policies = ["history", "current", "frequency_matched", "fixed_C", "random"]
    fig, axis = plt.subplots(figsize=(7.2, 5.2))
    for policy in trade_policies:
        part = budget.query("policy == @policy").sort_values("target_fpr")
        axis.plot(
            part.actual_fpr,
            part.designated_recall,
            marker="o",
            linewidth=2,
            color=COLORS[policy],
            label=LABELS[policy],
        )
    axis.xaxis.set_major_formatter(PercentFormatter(1))
    axis.yaxis.set_major_formatter(PercentFormatter(1))
    axis.set_xlabel("Observed false-positive rate on held-out Systems")
    axis.set_ylabel("Designated-failure recall")
    axis.set_title("Detection trade-off across validation false-alarm budgets")
    axis.grid(alpha=0.2)
    axis.legend(frameon=False)
    fig.tight_layout()
    save(fig, destination, "figure_02_false_alarm_tradeoff")

    predictions = pd.read_csv(source / "primary_predictions.csv.gz")
    curve_policies = ["history", "current", "fixed_C", "oracle"]
    fig, axis = plt.subplots(figsize=(7.2, 5.2))
    for policy in curve_policies:
        part = predictions.query(
            "order == 'date' and policy == @policy and seed == -1 and "
            "detector == 'random_forest'"
        )
        precision, recall, _ = precision_recall_curve(part.failure_all, part.score)
        ap = primary.loc[policy, "average_precision"]
        axis.plot(
            recall,
            precision,
            color=COLORS[policy],
            linewidth=2,
            label=f"{LABELS[policy]} (AP={ap:.3f})",
        )
    prevalence = predictions.query(
        "order == 'date' and policy == 'history' and seed == -1 and "
        "detector == 'random_forest'"
    ).failure_all.mean()
    axis.axhline(
        prevalence, color="#999999", linestyle="--", linewidth=1, label="Failure prevalence"
    )
    axis.set_xlim(0, 1)
    axis.set_ylim(0, 1.02)
    axis.xaxis.set_major_formatter(PercentFormatter(1))
    axis.yaxis.set_major_formatter(PercentFormatter(1))
    axis.set_xlabel("Recall")
    axis.set_ylabel("Precision")
    axis.set_title("Out-of-fold precision–recall curves")
    axis.grid(alpha=0.2)
    axis.legend(frameon=False, loc="upper right")
    fig.tight_layout()
    save(fig, destination, "figure_03_precision_recall_curves")

    modes = pd.read_csv(tables / "failure_mode_results.csv")
    mode_names = [
        "Heat Dissipation Failure", "Power Failure", "Overstrain Failure", "Tool Wear Failure"
    ]
    short_names = ["HDF", "PWF", "OSF", "TWF"]
    mode_policies = ["history", "current", "fixed_C"]
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.6), sharey=True)
    x = np.arange(len(mode_names))
    width = 0.24
    for offset, policy in enumerate(mode_policies):
        part = modes.query("policy == @policy").set_index("diagnostic").loc[mode_names]
        for axis, metric in zip(axes, ("coverage", "recall"), strict=True):
            axis.bar(
                x + (offset - 1) * width,
                part[metric],
                width,
                label=LABELS[policy],
                color=COLORS[policy],
            )
    for axis, title in zip(axes, ("Relevant-package coverage", "Failure recall"), strict=True):
        axis.set_xticks(x, short_names)
        axis.set_ylim(0, 1.05)
        axis.yaxis.set_major_formatter(PercentFormatter(1))
        axis.set_title(title)
        axis.grid(axis="y", alpha=0.2)
        axis.set_xlabel("Synthetic failure mode")
    axes[0].set_ylabel("Rate")
    axes[1].legend(frameon=False, loc="upper right")
    fig.suptitle("Failure-mode analysis at the primary threshold", y=1.02)
    fig.tight_layout()
    save(fig, destination, "figure_04_failure_mode_analysis")

    cost_policies = [
        "history", "current", "frequency_matched", "fixed_C", "random",
        "round_robin", "staleness", "fixed_A", "fixed_B",
    ]
    fig, axis = plt.subplots(figsize=(7.6, 5.4))
    for policy in cost_policies:
        row = primary.loc[policy]
        axis.scatter(
            row.mean_sensors,
            row.coverage,
            s=70,
            color=COLORS[policy],
            zorder=3,
        )
        axis.annotate(
            LABELS[policy],
            (row.mean_sensors, row.coverage),
            xytext=(5, 4),
            textcoords="offset points",
            fontsize=8.5,
        )
    axis.yaxis.set_major_formatter(PercentFormatter(1))
    axis.set_xlabel("Mean sensors measured per inspection")
    axis.set_ylabel("Relevant-package coverage")
    axis.set_title("Measurement cost and package-selection performance")
    axis.grid(alpha=0.2)
    fig.tight_layout()
    save(fig, destination, "figure_05_cost_performance")

    order_data = pd.read_csv(tables / "acquisition_order_sensitivity.csv")
    order_policies = ["history", "current", "frequency_matched", "fixed_C", "random"]
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.5), sharey=True)
    x = np.arange(len(order_policies))
    width = 0.36
    for offset, order_name in enumerate(("date", "udi")):
        part = order_data.query("order == @order_name").set_index("policy").loc[order_policies]
        for axis, metric in zip(axes, ("coverage", "designated_recall"), strict=True):
            axis.bar(
                x + (offset - 0.5) * width,
                part[metric],
                width,
                label="Date order" if order_name == "date" else "UDI order",
                color="#1b6ca8" if order_name == "date" else "#e6a15a",
            )
    for axis, title in zip(
        axes, ("Relevant-package coverage", "Designated-failure recall"), strict=True
    ):
        axis.set_xticks(x, [LABELS[value] for value in order_policies], rotation=25, ha="right")
        axis.set_ylim(0, 0.75)
        axis.yaxis.set_major_formatter(PercentFormatter(1))
        axis.set_title(title)
        axis.grid(axis="y", alpha=0.2)
    axes[0].set_ylabel("Rate")
    axes[1].legend(frameon=False)
    fig.suptitle("Sensitivity to the synthetic acquisition order", y=1.02)
    fig.tight_layout()
    save(fig, destination, "figure_06_order_sensitivity")

    actions = pd.read_csv(tables / "action_distribution.csv").set_index("policy")
    action_policies = ["history", "current", "frequency_matched", "random", "fixed_C"]
    fig, axis = plt.subplots(figsize=(7.6, 4.7))
    bottom = np.zeros(len(action_policies))
    for control, color in (("A", "#4c78a8"), ("B", "#f58518"), ("C", "#54a24b")):
        values = actions.loc[action_policies, f"share_{control}"].to_numpy()
        axis.bar(
            [LABELS[value] for value in action_policies],
            values,
            bottom=bottom,
            color=color,
            label=f"Control {control}",
        )
        bottom += values
    axis.set_ylim(0, 1)
    axis.yaxis.set_major_formatter(PercentFormatter(1))
    axis.set_ylabel("Share of scored inspections")
    axis.set_title("Selected-Control distribution")
    axis.tick_params(axis="x", rotation=25)
    axis.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.13))
    fig.tight_layout()
    save(fig, destination, "figure_07_action_distribution")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=ROOT / "outputs/runs/final")
    parser.add_argument("--tables", type=Path, default=ROOT / "outputs/tables")
    parser.add_argument("--destination", type=Path, default=ROOT / "outputs/figures")
    arguments = parser.parse_args()
    run(arguments.source, arguments.tables, arguments.destination)
