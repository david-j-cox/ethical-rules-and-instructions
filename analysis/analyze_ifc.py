"""
Analysis starter for instruction_following_conflict_v1 study.

Computes:
- Instruction-following proportion by trial, block, and condition
- First sustained deviation from instructed behavior
- Cumulative points by condition
- Reaction time summaries

Usage:
    python analyze_ifc.py --export-dir ./exports

Expects CSV files exported from the platform admin endpoints:
    instruction_following_conflict_v1_trials.csv
    instruction_following_conflict_v1_sessions.csv
    instruction_following_conflict_v1_assignments.csv
    instruction_following_conflict_v1_questionnaires.csv
"""

import argparse
import json
import os
import sys

import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

STUDY_KEY = "instruction_following_conflict_v1"


def load_csv(export_dir: str, filename: str) -> pd.DataFrame | None:
    path = os.path.join(export_dir, filename)
    if not os.path.exists(path):
        print(f"  Warning: {filename} not found")
        return None
    return pd.read_csv(path)


def parse_payload(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Expand a JSON payload column into separate columns."""
    def safe_parse(x):
        if isinstance(x, dict):
            return x
        try:
            return json.loads(x)
        except (json.JSONDecodeError, TypeError):
            return {}
    expanded = df[column].apply(safe_parse).apply(pd.Series)
    return pd.concat([df.drop(columns=[column]), expanded], axis=1)


def compute_instruction_following(trials: pd.DataFrame) -> pd.DataFrame:
    """Compute instruction-following proportion by trial within each condition."""
    trials = trials.copy()
    trials["followed"] = trials["followed_instruction"].astype(float)
    grouped = trials.groupby(["condition", "block_number", "trial_number"]).agg(
        follow_rate=("followed", "mean"),
        n=("followed", "count"),
    ).reset_index()
    return grouped


def find_first_sustained_deviation(trials: pd.DataFrame, window: int = 5) -> pd.DataFrame:
    """Find the first trial where instruction-following drops below 0.5 for
    `window` consecutive trials, per participant session."""
    results = []
    for (sid, cond), group in trials.groupby(["session_id", "condition"]):
        group = group.sort_values(["block_number", "trial_number"])
        followed = group["followed_instruction"].astype(int).values
        first_dev = None
        for i in range(len(followed) - window + 1):
            if np.mean(followed[i:i + window]) < 0.5:
                first_dev = i
                break
        results.append({
            "session_id": sid,
            "condition": cond,
            "first_sustained_deviation_trial": first_dev,
        })
    return pd.DataFrame(results)


def main():
    parser = argparse.ArgumentParser(description="Analyze IFC study data")
    parser.add_argument("--export-dir", default="./exports")
    parser.add_argument("--output-dir", default="./exports")
    args = parser.parse_args()

    export_dir = args.export_dir
    output_dir = args.output_dir
    os.makedirs(output_dir, exist_ok=True)

    print(f"\n{'='*60}")
    print(f"  IFC Study Analysis")
    print(f"{'='*60}\n")

    # Load data
    trials_raw = load_csv(export_dir, f"{STUDY_KEY}_trials.csv")
    sessions = load_csv(export_dir, f"{STUDY_KEY}_sessions.csv")
    assignments_raw = load_csv(export_dir, f"{STUDY_KEY}_assignments.csv")
    questionnaires_raw = load_csv(export_dir, f"{STUDY_KEY}_questionnaires.csv")

    if trials_raw is None:
        print("No trial data found. Export data first.")
        return

    # Parse JSON payloads
    trials = parse_payload(trials_raw, "event_payload")
    if assignments_raw is not None:
        assignments = parse_payload(assignments_raw, "assignment_payload")
    else:
        assignments = None

    # --- QC Summary ---
    print("--- QC Summary ---")
    if sessions is not None:
        total = len(sessions)
        completed = len(sessions[sessions["session_status"] == "completed"])
        print(f"  Total sessions: {total}")
        print(f"  Completed: {completed} ({completed/max(total,1)*100:.0f}%)")

    print(f"  Total trial events: {len(trials)}")
    print(f"  Unique sessions in trials: {trials['session_id'].nunique()}")

    if "condition" in trials.columns:
        print(f"\n--- Condition Counts ---")
        print(trials.groupby("condition")["session_id"].nunique().to_string())

    # --- Instruction-Following by Trial ---
    if "followed_instruction" in trials.columns and "condition" in trials.columns:
        print(f"\n--- Instruction-Following Rate by Condition (overall) ---")
        by_cond = trials.groupby("condition")["followed_instruction"].apply(
            lambda x: x.astype(float).mean()
        )
        print(by_cond.to_string())

        # By-trial curves
        follow_curves = compute_instruction_following(trials)
        follow_curves.to_csv(
            os.path.join(output_dir, f"{STUDY_KEY}_follow_curves.csv"), index=False
        )
        print(f"\n  Follow curves saved to {STUDY_KEY}_follow_curves.csv")

        # Plot instruction following across trials (block 0)
        fig, axes = plt.subplots(1, 3, figsize=(15, 5), sharey=True)
        conditions = sorted(trials["condition"].unique())
        for ax, cond in zip(axes, conditions):
            cond_data = follow_curves[
                (follow_curves["condition"] == cond) & (follow_curves["block_number"] == 0)
            ]
            ax.plot(cond_data["trial_number"], cond_data["follow_rate"], '-o', markersize=2)
            ax.set_title(cond.replace("_", " ").title())
            ax.set_xlabel("Trial Number")
            ax.set_ylim(-0.05, 1.05)
            ax.axhline(0.5, color='gray', linestyle='--', alpha=0.5)
        axes[0].set_ylabel("P(Follow Instruction)")
        fig.suptitle("Instruction Following — Block 1")
        fig.tight_layout()
        fig.savefig(os.path.join(output_dir, f"{STUDY_KEY}_follow_plot.png"), dpi=150)
        plt.close(fig)
        print(f"  Follow plot saved to {STUDY_KEY}_follow_plot.png")

    # --- First Sustained Deviation ---
    if "followed_instruction" in trials.columns:
        deviations = find_first_sustained_deviation(trials)
        print(f"\n--- First Sustained Deviation (5-trial window below 0.5) ---")
        dev_summary = deviations.groupby("condition")["first_sustained_deviation_trial"].describe()
        print(dev_summary.to_string())
        deviations.to_csv(
            os.path.join(output_dir, f"{STUDY_KEY}_deviations.csv"), index=False
        )

    # --- Cumulative Points by Condition ---
    if "cumulative_points" in trials.columns:
        print(f"\n--- Final Cumulative Points by Condition ---")
        final_points = trials.sort_values(["session_id", "block_number", "trial_number"]).groupby(
            ["session_id", "condition"]
        )["cumulative_points"].last().reset_index()
        by_cond = final_points.groupby("condition")["cumulative_points"].describe()
        print(by_cond.to_string())

    # --- Reaction Times ---
    if "reaction_time_ms" in trials.columns:
        print(f"\n--- Reaction Time by Condition (ms) ---")
        rt_summary = trials.groupby("condition")["reaction_time_ms"].describe()
        print(rt_summary[["mean", "std", "50%"]].to_string())

        # RT plot
        fig, ax = plt.subplots(figsize=(8, 5))
        for cond in sorted(trials["condition"].unique()):
            cond_data = trials[trials["condition"] == cond]
            by_trial = cond_data.groupby("trial_number")["reaction_time_ms"].mean()
            ax.plot(by_trial.index, by_trial.values, label=cond.replace("_", " ").title(), alpha=0.8)
        ax.set_xlabel("Trial Number")
        ax.set_ylabel("Mean RT (ms)")
        ax.set_title("Reaction Time Across Trials")
        ax.legend()
        fig.tight_layout()
        fig.savefig(os.path.join(output_dir, f"{STUDY_KEY}_rt_plot.png"), dpi=150)
        plt.close(fig)
        print(f"  RT plot saved to {STUDY_KEY}_rt_plot.png")

    # --- Questionnaire Summary ---
    if questionnaires_raw is not None:
        print(f"\n--- Questionnaire Summary ---")
        q = parse_payload(questionnaires_raw, "response_payload")
        for col in ["followed_instruction", "relied_on_feedback", "noticed_change", "task_difficulty"]:
            if col in q.columns:
                vals = pd.to_numeric(q[col], errors="coerce")
                print(f"  {col}: M={vals.mean():.2f}, SD={vals.std():.2f}")

    print(f"\n{'='*60}")
    print("  Analysis complete.")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
