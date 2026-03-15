"""
Starter analysis script for exported experiment data.

Usage:
    python analyze_study.py --study-key demo_study --export-dir ./exports
"""

import argparse
import os
import sys

import pandas as pd


def load_csv(export_dir: str, filename: str) -> pd.DataFrame | None:
    path = os.path.join(export_dir, filename)
    if not os.path.exists(path):
        print(f"  Warning: {filename} not found in {export_dir}")
        return None
    return pd.read_csv(path)


def main():
    parser = argparse.ArgumentParser(description="Analyze exported study data")
    parser.add_argument("--study-key", required=True, help="Study key (e.g., demo_study)")
    parser.add_argument("--export-dir", default="./exports", help="Directory containing exported CSVs")
    args = parser.parse_args()

    study_key = args.study_key
    export_dir = args.export_dir

    print(f"\n{'='*60}")
    print(f"  Analysis for study: {study_key}")
    print(f"  Export directory: {export_dir}")
    print(f"{'='*60}\n")

    # Load data
    sessions = load_csv(export_dir, f"{study_key}_sessions.csv")
    trials = load_csv(export_dir, f"{study_key}_trials.csv")
    questionnaires = load_csv(export_dir, f"{study_key}_questionnaires.csv")
    assignments = load_csv(export_dir, f"{study_key}_assignments.csv")

    # --- QC Summary ---
    print("--- QC Summary ---")
    if sessions is not None:
        total = len(sessions)
        completed = len(sessions[sessions["session_status"] == "completed"])
        rate = (completed / total * 100) if total > 0 else 0
        print(f"  Total sessions: {total}")
        print(f"  Completed sessions: {completed}")
        print(f"  Completion rate: {rate:.1f}%")
    else:
        print("  No session data available.")

    # --- Trial Summary ---
    print("\n--- Trial Summary ---")
    if trials is not None:
        print(f"  Total trial events: {len(trials)}")
        if "session_id" in trials.columns:
            trials_per_session = trials.groupby("session_id").size()
            print(f"  Mean trials per session: {trials_per_session.mean():.1f}")
            print(f"  Min trials per session: {trials_per_session.min()}")
            print(f"  Max trials per session: {trials_per_session.max()}")
    else:
        print("  No trial data available.")

    # --- Condition Summary ---
    print("\n--- Condition Summary ---")
    if assignments is not None:
        print(f"  Total assignments: {len(assignments)}")
        if "assignment_payload" in assignments.columns:
            # Parse JSON payloads to extract condition
            import json
            try:
                conditions = assignments["assignment_payload"].apply(
                    lambda x: json.loads(x).get("condition", "unknown") if isinstance(x, str) else x.get("condition", "unknown")
                )
                print(f"  Conditions:\n{conditions.value_counts().to_string()}")
            except Exception:
                print("  Could not parse condition assignments.")
    else:
        print("  No assignment data available.")

    # --- Questionnaire Summary ---
    print("\n--- Questionnaire Summary ---")
    if questionnaires is not None:
        print(f"  Total questionnaire responses: {len(questionnaires)}")
        if "instrument_key" in questionnaires.columns:
            for instrument, group in questionnaires.groupby("instrument_key"):
                print(f"  Instrument: {instrument} (n={len(group)})")
    else:
        print("  No questionnaire data available.")

    # --- Merge and save summary ---
    if sessions is not None and assignments is not None:
        merged = sessions.merge(assignments[["session_id", "assignment_payload"]], on="session_id", how="left")
        summary_path = os.path.join(export_dir, f"{study_key}_summary.csv")
        merged.to_csv(summary_path, index=False)
        print(f"\n  Summary saved to {summary_path}")

    print(f"\n{'='*60}")
    print("  Analysis complete.")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
