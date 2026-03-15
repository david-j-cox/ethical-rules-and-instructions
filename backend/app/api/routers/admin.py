import csv
import io
import json

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.export_service import (
    export_sessions,
    export_trial_events,
    export_questionnaires,
    export_condition_assignments,
    generate_data_dictionary,
)

router = APIRouter(prefix="/api/admin", tags=["admin"])


def _csv_response(data: list[dict], filename: str) -> StreamingResponse:
    if not data:
        return StreamingResponse(
            iter(["No data"]),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename={filename}"},
        )
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=data[0].keys())
    writer.writeheader()
    for row in data:
        flat = {}
        for k, v in row.items():
            flat[k] = json.dumps(v) if isinstance(v, (dict, list)) else v
        writer.writerow(flat)
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@router.get("/export/{study_key}/sessions")
def export_sessions_csv(study_key: str, db: Session = Depends(get_db)):
    data = export_sessions(db, study_key)
    return _csv_response(data, f"{study_key}_sessions.csv")


@router.get("/export/{study_key}/trials")
def export_trials_csv(study_key: str, db: Session = Depends(get_db)):
    data = export_trial_events(db, study_key)
    return _csv_response(data, f"{study_key}_trials.csv")


@router.get("/export/{study_key}/questionnaires")
def export_questionnaires_csv(study_key: str, db: Session = Depends(get_db)):
    data = export_questionnaires(db, study_key)
    return _csv_response(data, f"{study_key}_questionnaires.csv")


@router.get("/export/{study_key}/assignments")
def export_assignments_csv(study_key: str, db: Session = Depends(get_db)):
    data = export_condition_assignments(db, study_key)
    return _csv_response(data, f"{study_key}_assignments.csv")


@router.get("/export/{study_key}/data-dictionary")
def get_data_dictionary(study_key: str):
    return generate_data_dictionary()
