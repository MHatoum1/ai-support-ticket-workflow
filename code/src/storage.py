from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from config import get_settings


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class StorageInterface:
    def save_classification(self, ticket_id: str, payload: Dict[str, Any]) -> None: ...
    def get_classification(self, ticket_id: str) -> Optional[Dict[str, Any]]: ...
    def list_classifications(self) -> Dict[str, Dict[str, Any]]: ...

    def save_override_event(self, payload: Dict[str, Any]) -> None: ...
    def list_override_events(self) -> List[Dict[str, Any]]: ...

    def save_historical_ticket(self, payload: Dict[str, Any]) -> None: ...
    def list_historical_tickets(self) -> List[Dict[str, Any]]: ...

    def save_duplicate_feedback(self, payload: Dict[str, Any]) -> None: ...
    def list_duplicate_feedback(self) -> List[Dict[str, Any]]: ...

    def save_workflow_run(self, ticket_id: str, payload: Dict[str, Any]) -> None: ...
    def get_workflow_run(self, ticket_id: str) -> Optional[Dict[str, Any]]: ...
    def list_workflow_runs(self) -> List[Dict[str, Any]]: ...


@dataclass
class InMemoryStorage(StorageInterface):
    def __init__(self) -> None:
        self._classifications: Dict[str, Dict[str, Any]] = {}
        self._override_events: List[Dict[str, Any]] = []
        self._historical_tickets: Dict[str, Dict[str, Any]] = {}
        self._duplicate_feedback: List[Dict[str, Any]] = []
        self._workflow_runs: Dict[str, Dict[str, Any]] = {}

    def save_classification(self, ticket_id: str, payload: Dict[str, Any]) -> None:
        self._classifications[ticket_id] = payload

    def get_classification(self, ticket_id: str) -> Optional[Dict[str, Any]]:
        return self._classifications.get(ticket_id)

    def list_classifications(self) -> Dict[str, Dict[str, Any]]:
        return dict(self._classifications)

    def save_override_event(self, payload: Dict[str, Any]) -> None:
        self._override_events.append(payload)

    def list_override_events(self) -> List[Dict[str, Any]]:
        return list(self._override_events)

    def save_historical_ticket(self, payload: Dict[str, Any]) -> None:
        self._historical_tickets[payload["ticket_id"]] = payload

    def list_historical_tickets(self) -> List[Dict[str, Any]]:
        return list(self._historical_tickets.values())

    def save_duplicate_feedback(self, payload: Dict[str, Any]) -> None:
        self._duplicate_feedback.append(payload)

    def list_duplicate_feedback(self) -> List[Dict[str, Any]]:
        return list(self._duplicate_feedback)

    def save_workflow_run(self, ticket_id: str, payload: Dict[str, Any]) -> None:
        self._workflow_runs[ticket_id] = payload

    def get_workflow_run(self, ticket_id: str) -> Optional[Dict[str, Any]]:
        return self._workflow_runs.get(ticket_id)

    def list_workflow_runs(self) -> List[Dict[str, Any]]:
        return list(self._workflow_runs.values())


class PostgresStorage(StorageInterface):
    def __init__(self, url: str, auto_create_tables: bool = True) -> None:
        from sqlalchemy import JSON, DateTime, String, Text, create_engine
        from sqlalchemy.orm import declarative_base, mapped_column, sessionmaker

        Base = declarative_base()

        class ClassificationRecord(Base):
            __tablename__ = "classification_records"
            ticket_id = mapped_column(String(120), primary_key=True)
            payload = mapped_column(JSON, nullable=False)
            updated_at = mapped_column(DateTime(timezone=True), nullable=False, default=_utc_now)

        class OverrideEvent(Base):
            __tablename__ = "override_events"
            id = mapped_column(String(64), primary_key=True)
            payload = mapped_column(JSON, nullable=False)
            created_at = mapped_column(DateTime(timezone=True), nullable=False, default=_utc_now)

        class HistoricalTicket(Base):
            __tablename__ = "historical_tickets"
            ticket_id = mapped_column(String(120), primary_key=True)
            subject = mapped_column(Text, nullable=False)
            description = mapped_column(Text, nullable=False)
            payload = mapped_column(JSON, nullable=False)
            updated_at = mapped_column(DateTime(timezone=True), nullable=False, default=_utc_now)

        class DuplicateFeedback(Base):
            __tablename__ = "duplicate_feedback"
            id = mapped_column(String(64), primary_key=True)
            payload = mapped_column(JSON, nullable=False)
            created_at = mapped_column(DateTime(timezone=True), nullable=False, default=_utc_now)

        class WorkflowRun(Base):
            __tablename__ = "workflow_runs"
            ticket_id = mapped_column(String(120), primary_key=True)
            payload = mapped_column(JSON, nullable=False)
            updated_at = mapped_column(DateTime(timezone=True), nullable=False, default=_utc_now)

        self._Base = Base
        self._ClassificationRecord = ClassificationRecord
        self._OverrideEvent = OverrideEvent
        self._HistoricalTicket = HistoricalTicket
        self._DuplicateFeedback = DuplicateFeedback
        self._WorkflowRun = WorkflowRun

        self._engine = create_engine(url, future=True)
        self._Session = sessionmaker(bind=self._engine, future=True)

        if auto_create_tables:
            Base.metadata.create_all(self._engine)

    def save_classification(self, ticket_id: str, payload: Dict[str, Any]) -> None:
        with self._Session() as session:
            row = session.get(self._ClassificationRecord, ticket_id)
            if row is None:
                row = self._ClassificationRecord(ticket_id=ticket_id, payload=payload, updated_at=_utc_now())
                session.add(row)
            else:
                row.payload = payload
                row.updated_at = _utc_now()
            session.commit()

    def get_classification(self, ticket_id: str) -> Optional[Dict[str, Any]]:
        with self._Session() as session:
            row = session.get(self._ClassificationRecord, ticket_id)
            return None if row is None else dict(row.payload)

    def list_classifications(self) -> Dict[str, Dict[str, Any]]:
        with self._Session() as session:
            rows = session.query(self._ClassificationRecord).all()
            return {row.ticket_id: dict(row.payload) for row in rows}

    def save_override_event(self, payload: Dict[str, Any]) -> None:
        event_id = payload.get("event_id") or f"ovr-{payload.get('ticket_id','na')}-{int(_utc_now().timestamp()*1000)}"
        with self._Session() as session:
            row = self._OverrideEvent(id=event_id, payload=payload, created_at=_utc_now())
            session.add(row)
            session.commit()

    def list_override_events(self) -> List[Dict[str, Any]]:
        with self._Session() as session:
            rows = session.query(self._OverrideEvent).order_by(self._OverrideEvent.created_at.asc()).all()
            return [dict(row.payload) for row in rows]

    def save_historical_ticket(self, payload: Dict[str, Any]) -> None:
        ticket_id = payload["ticket_id"]
        with self._Session() as session:
            row = session.get(self._HistoricalTicket, ticket_id)
            if row is None:
                row = self._HistoricalTicket(
                    ticket_id=ticket_id,
                    subject=payload.get("subject", ""),
                    description=payload.get("description", ""),
                    payload=payload,
                    updated_at=_utc_now(),
                )
                session.add(row)
            else:
                row.subject = payload.get("subject", "")
                row.description = payload.get("description", "")
                row.payload = payload
                row.updated_at = _utc_now()
            session.commit()

    def list_historical_tickets(self) -> List[Dict[str, Any]]:
        with self._Session() as session:
            rows = session.query(self._HistoricalTicket).all()
            return [dict(row.payload) for row in rows]

    def save_duplicate_feedback(self, payload: Dict[str, Any]) -> None:
        feedback_id = payload.get("feedback_id") or f"dfb-{payload.get('ticket_id','na')}-{int(_utc_now().timestamp()*1000)}"
        with self._Session() as session:
            row = self._DuplicateFeedback(id=feedback_id, payload=payload, created_at=_utc_now())
            session.add(row)
            session.commit()

    def list_duplicate_feedback(self) -> List[Dict[str, Any]]:
        with self._Session() as session:
            rows = session.query(self._DuplicateFeedback).order_by(self._DuplicateFeedback.created_at.asc()).all()
            return [dict(row.payload) for row in rows]

    def save_workflow_run(self, ticket_id: str, payload: Dict[str, Any]) -> None:
        with self._Session() as session:
            row = session.get(self._WorkflowRun, ticket_id)
            if row is None:
                row = self._WorkflowRun(ticket_id=ticket_id, payload=payload, updated_at=_utc_now())
                session.add(row)
            else:
                row.payload = payload
                row.updated_at = _utc_now()
            session.commit()

    def get_workflow_run(self, ticket_id: str) -> Optional[Dict[str, Any]]:
        with self._Session() as session:
            row = session.get(self._WorkflowRun, ticket_id)
            return None if row is None else dict(row.payload)

    def list_workflow_runs(self) -> List[Dict[str, Any]]:
        with self._Session() as session:
            rows = session.query(self._WorkflowRun).order_by(self._WorkflowRun.updated_at.desc()).all()
            return [dict(row.payload) for row in rows]


_storage_singleton: StorageInterface | None = None


def get_storage() -> StorageInterface:
    global _storage_singleton
    if _storage_singleton is not None:
        return _storage_singleton

    settings = get_settings()
    if settings.storage_backend == "postgres":
        _storage_singleton = PostgresStorage(settings.postgres_url, auto_create_tables=settings.auto_create_tables)
    else:
        _storage_singleton = InMemoryStorage()

    return _storage_singleton
