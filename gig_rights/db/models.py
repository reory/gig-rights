"""
SQLAlchemy ORM models for GigRights.

Contains:
- Worker profiles
- Append-only calculation audit records
- SQLite audit immutability triggers
"""

from __future__ import annotations

import uuid
from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import (
    DDL,
    JSON,
    Date,
    DateTime,
    ForeignKey,
    String,
    event,
)
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from gig_rights.db.session import Base
from gig_rights.db.types import DecimalString


class WorkerModel(Base):
    """Persistent worker profile."""

    __tablename__ = "workers"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    worker_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    leave_year_start: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )

    audit_logs: Mapped[list[AuditLogModel]] = relationship(
        "AuditLogModel",
        back_populates="worker",
        passive_deletes="all",
    )


class AuditLogModel(Base):
    """
    Persistent calculation audit record.

    Audit records are append-only.

    Application code should only insert or retrieve records.
    SQLite triggers reject UPDATE and DELETE operations.
    """

    __tablename__ = "audit_logs"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    worker_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey(
            "workers.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
        index=True,
    )

    method_used: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    pay_period_start: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    pay_period_end: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    hours_worked: Mapped[Decimal] = mapped_column(
        DecimalString(),
        nullable=False,
    )

    gross_pay: Mapped[Decimal] = mapped_column(
        DecimalString(),
        nullable=False,
    )

    entitlement_hours: Mapped[Decimal] = mapped_column(
        DecimalString(),
        nullable=False,
    )

    holiday_pay_due: Mapped[Decimal] = mapped_column(
        DecimalString(),
        nullable=False,
    )

    audit_metadata: Mapped[dict[str, Any]] = mapped_column(
        JSON,
        nullable=False,
    )

    worker: Mapped[WorkerModel] = relationship(
        "WorkerModel",
        back_populates="audit_logs",
    )


# ---------------------------------------------------------
# SQLite database-level audit protection
# ---------------------------------------------------------

prevent_audit_update = DDL(
    """
    CREATE TRIGGER IF NOT EXISTS prevent_audit_update
    BEFORE UPDATE ON audit_logs
    FOR EACH ROW
    BEGIN
        SELECT RAISE(
            ABORT,
            'Audit records cannot be updated'
        );
    END;
    """
).execute_if(dialect="sqlite")


prevent_audit_delete = DDL(
    """
    CREATE TRIGGER IF NOT EXISTS prevent_audit_delete
    BEFORE DELETE ON audit_logs
    FOR EACH ROW
    BEGIN
        SELECT RAISE(
            ABORT,
            'Audit records cannot be deleted'
        );
    END;
    """
).execute_if(dialect="sqlite")


event.listen(
    AuditLogModel.__table__,
    "after_create",
    prevent_audit_update,
)

event.listen(
    AuditLogModel.__table__,
    "after_create",
    prevent_audit_delete,
)
