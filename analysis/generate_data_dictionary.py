"""
Generate a human-readable data dictionary for exported CSV files.

Usage:
    python generate_data_dictionary.py
"""

DATA_DICTIONARY = {
    "sessions": {
        "session_id": ("integer", "Unique session identifier"),
        "participant_code": ("string", "Anonymous participant code (no PII)"),
        "study_key": ("string", "Study module identifier"),
        "session_status": ("string", "Session status: started, completed, abandoned"),
        "started_at": ("datetime", "Session start timestamp (UTC)"),
        "ended_at": ("datetime", "Session end timestamp (UTC), null if incomplete"),
        "current_step": ("string", "Last recorded step in study flow"),
        "study_version": ("string", "Version of study config at time of session"),
    },
    "trials": {
        "trial_id": ("integer", "Unique trial event identifier"),
        "session_id": ("integer", "Foreign key to sessions table"),
        "participant_code": ("string", "Anonymous participant code"),
        "study_key": ("string", "Study module identifier"),
        "block_number": ("integer", "Block index (0-based)"),
        "trial_number": ("integer", "Trial index within block (0-based)"),
        "event_type": ("string", "Type of event: response, practice_response, etc."),
        "event_payload": ("json", "Trial data: stimulus, response, correct, rt_ms, etc."),
        "recorded_at": ("datetime", "Server-side timestamp of event recording"),
    },
    "questionnaires": {
        "response_id": ("integer", "Unique questionnaire response identifier"),
        "session_id": ("integer", "Foreign key to sessions table"),
        "participant_code": ("string", "Anonymous participant code"),
        "study_key": ("string", "Study module identifier"),
        "instrument_key": ("string", "Questionnaire instrument identifier (e.g., post_task)"),
        "response_payload": ("json", "Full questionnaire response data as key-value pairs"),
        "completed_at": ("datetime", "Timestamp of questionnaire submission"),
    },
    "assignments": {
        "assignment_id": ("integer", "Unique condition assignment identifier"),
        "session_id": ("integer", "Foreign key to sessions table"),
        "participant_code": ("string", "Anonymous participant code"),
        "study_key": ("string", "Study module identifier"),
        "assignment_payload": ("json", "Condition assignment details (condition, mode, etc.)"),
        "assigned_at": ("datetime", "Timestamp of condition assignment"),
        "randomization_seed": ("string", "Deterministic seed for reproducible assignment"),
    },
}


def main():
    print("=" * 70)
    print("  DATA DICTIONARY — Experiment Platform Exports")
    print("=" * 70)

    for table_name, columns in DATA_DICTIONARY.items():
        print(f"\n{'─' * 70}")
        print(f"  Table: {table_name}")
        print(f"{'─' * 70}")
        for col_name, (col_type, description) in columns.items():
            print(f"  {col_name:<25s} [{col_type:<10s}]  {description}")

    print(f"\n{'=' * 70}")
    print("  Notes:")
    print("  - All exports use anonymous participant_code, never Prolific IDs")
    print("  - JSON columns are serialized as strings in CSV exports")
    print("  - Timestamps are in UTC")
    print("  - Block and trial numbers are 0-based")
    print(f"{'=' * 70}\n")


if __name__ == "__main__":
    main()
