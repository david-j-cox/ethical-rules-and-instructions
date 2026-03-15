import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship

from app.db.base import Base


class Participant(Base):
    __tablename__ = "participants"

    id = Column(Integer, primary_key=True, index=True)
    public_participant_code = Column(String(64), unique=True, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    prolific_links = relationship("ProlificLink", back_populates="participant")
    consent_records = relationship("ConsentRecord", back_populates="participant")
    eligibility_records = relationship("EligibilityRecord", back_populates="participant")
    sessions = relationship("StudySession", back_populates="participant")


class ProlificLink(Base):
    __tablename__ = "prolific_links"

    id = Column(Integer, primary_key=True, index=True)
    participant_id = Column(Integer, ForeignKey("participants.id"), nullable=False)
    prolific_id = Column(String(128), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    participant = relationship("Participant", back_populates="prolific_links")


class ConsentRecord(Base):
    __tablename__ = "consent_records"

    id = Column(Integer, primary_key=True, index=True)
    participant_id = Column(Integer, ForeignKey("participants.id"), nullable=False)
    consent_version = Column(String(32), nullable=False)
    consented_at = Column(DateTime, default=datetime.datetime.utcnow)
    consent_method = Column(String(32), default="electronic")

    participant = relationship("Participant", back_populates="consent_records")


class EligibilityRecord(Base):
    __tablename__ = "eligibility_records"

    id = Column(Integer, primary_key=True, index=True)
    participant_id = Column(Integer, ForeignKey("participants.id"), nullable=False)
    age_18_or_older = Column(Boolean, nullable=False)
    english_fluent = Column(Boolean, nullable=False)
    eligible = Column(Boolean, nullable=False)
    screened_at = Column(DateTime, default=datetime.datetime.utcnow)

    participant = relationship("Participant", back_populates="eligibility_records")


class StudySession(Base):
    __tablename__ = "study_sessions"

    id = Column(Integer, primary_key=True, index=True)
    participant_id = Column(Integer, ForeignKey("participants.id"), nullable=False)
    study_key = Column(String(64), nullable=False, index=True)
    session_status = Column(String(32), default="started")
    started_at = Column(DateTime, default=datetime.datetime.utcnow)
    ended_at = Column(DateTime, nullable=True)
    current_step = Column(String(64), default="welcome")
    study_version = Column(String(32), nullable=True)

    participant = relationship("Participant", back_populates="sessions")
    condition_assignments = relationship("ConditionAssignment", back_populates="session")
    trial_events = relationship("TrialEvent", back_populates="session")
    questionnaire_responses = relationship("QuestionnaireResponse", back_populates="session")
    completion_record = relationship("CompletionRecord", back_populates="session", uselist=False)


class ConditionAssignment(Base):
    __tablename__ = "condition_assignments"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("study_sessions.id"), nullable=False)
    study_key = Column(String(64), nullable=False)
    assignment_payload = Column(JSON, nullable=False)
    assigned_at = Column(DateTime, default=datetime.datetime.utcnow)
    randomization_seed = Column(String(128), nullable=True)

    session = relationship("StudySession", back_populates="condition_assignments")


class TrialEvent(Base):
    __tablename__ = "trial_events"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("study_sessions.id"), nullable=False)
    study_key = Column(String(64), nullable=False)
    block_number = Column(Integer, nullable=False)
    trial_number = Column(Integer, nullable=False)
    event_type = Column(String(64), nullable=False)
    event_payload = Column(JSON, nullable=True)
    recorded_at = Column(DateTime, default=datetime.datetime.utcnow)

    session = relationship("StudySession", back_populates="trial_events")


class QuestionnaireResponse(Base):
    __tablename__ = "questionnaire_responses"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("study_sessions.id"), nullable=False)
    study_key = Column(String(64), nullable=False)
    instrument_key = Column(String(64), nullable=False)
    response_payload = Column(JSON, nullable=False)
    completed_at = Column(DateTime, default=datetime.datetime.utcnow)

    session = relationship("StudySession", back_populates="questionnaire_responses")


class CompletionRecord(Base):
    __tablename__ = "completion_records"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("study_sessions.id"), unique=True, nullable=False)
    completion_code = Column(String(64), nullable=False)
    completed_at = Column(DateTime, default=datetime.datetime.utcnow)

    session = relationship("StudySession", back_populates="completion_record")
