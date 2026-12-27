"""Shared pytest fixtures for audit export testing."""

from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from gig_rights.core.classification import WorkerType
from gig_rights.core.models import (
    CalculationMethod,
    CalculationResult,
    PayPeriod,
    Worker,
)
from gig_rights.db.models import Base
from gig_rights.db.repository import AuditRepository


@pytest.fixture
def db_session():
    """Provide an isolated SQLite database session."""

    engine = create_engine("sqlite:///:memory:")

    Base.metadata.create_all(engine)

    with Session(engine) as session:
        yield session

    engine.dispose()


@pytest.fixture
def saved_audit(db_session):
    """Persist a sample worker and calculation audit record."""

    worker = Worker(
        id="WORKER-CSV-001",
        name="Alex Morgan",
        worker_type=WorkerType.IRREGULAR_HOURS,
        leave_year_start=date(2026, 4, 1),
    )

    period = PayPeriod(
        start_date=date(2026, 7, 1),
        end_date=date(2026, 7, 7),
        hours_worked=Decimal("37.50"),
        gross_pay=Decimal("750.00"),
    )

    result = CalculationResult(
        worker_id=worker.id,
        method_used=CalculationMethod.ROLLED_UP_PAY,
        pay_period_start=period.start_date,
        pay_period_end=period.end_date,
        entitlement_hours=Decimal("4.53"),
        holiday_pay_due=Decimal("90.53"),
        audit_metadata={
            "rate": "0.1207",
            "method": "rolled_up_pay",
        },
    )

    repository = AuditRepository(db_session)

    repository.get_or_create_worker(worker)

    return repository.log_calculation(result, period)