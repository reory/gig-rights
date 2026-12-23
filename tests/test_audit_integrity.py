"""Tests for GigRights database and audit integrity."""

from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import (
    create_engine,
    delete,
    select,
    update,
)
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from gig_rights.core.classification import WorkerType
from gig_rights.core.models import (
    CalculationMethod,
    CalculationResult,
    PayPeriod,
    Worker,
)
from gig_rights.db.models import (
    AuditLogModel,
    Base,
    WorkerModel,
)
from gig_rights.db.repository import AuditRepository


@pytest.fixture
def db_session():
    """Provide a fresh SQLite database for each test."""

    engine = create_engine(
        "sqlite:///:memory:",
    )

    Base.metadata.create_all(engine)

    with Session(engine) as session:
        yield session

    engine.dispose()


@pytest.fixture
def worker():
    """Provide a sample irregular-hours worker for audit testing."""

    return Worker(
        id="WORKER-AUDIT-001",
        name="Alex Morgan",
        worker_type=WorkerType.IRREGULAR_HOURS,
        leave_year_start=date(2026, 4, 1),
    )


@pytest.fixture
def pay_period():
    """Provide a sample pay period with recorded hours and earnings."""

    return PayPeriod(
        start_date=date(2026, 7, 1),
        end_date=date(2026, 7, 7),
        hours_worked=Decimal("37.50"),
        gross_pay=Decimal("750.00"),
    )


@pytest.fixture
def calculation_result(worker, pay_period):
    """Provide a sample rolled-up holiday pay calculation result."""

    return CalculationResult(
        worker_id=worker.id,
        method_used=CalculationMethod.ROLLED_UP_PAY,
        pay_period_start=pay_period.start_date,
        pay_period_end=pay_period.end_date,
        entitlement_hours=Decimal("4.53"),
        holiday_pay_due=Decimal("90.53"),
        audit_metadata={
            "rate": "0.1207",
            "method": "rolled_up_pay",
        },
    )


@pytest.fixture
def saved_audit(
    db_session,
    worker,
    pay_period,
    calculation_result,
):
    """Persist a worker and one audit record."""

    repo = AuditRepository(db_session)

    repo.get_or_create_worker(worker)

    return repo.log_calculation(
        calculation_result,
        pay_period,
    )


def test_decimal_precision_preserved(
    db_session,
    saved_audit,
):
    """Financial values survive a database round trip."""

    db_session.expire_all()

    record = db_session.get(
        AuditLogModel,
        saved_audit.id,
    )

    assert record is not None

    assert record.hours_worked == Decimal("37.50")
    assert record.gross_pay == Decimal("750.00")
    assert record.entitlement_hours == Decimal("4.53")
    assert record.holiday_pay_due == Decimal("90.53")

    assert isinstance(
        record.holiday_pay_due,
        Decimal,
    )


def test_worker_and_audit_saved(
    db_session,
    saved_audit,
):
    """Worker and audit records are committed."""

    worker_record = db_session.get(
        WorkerModel,
        saved_audit.worker_id,
    )

    audit_record = db_session.get(
        AuditLogModel,
        saved_audit.id,
    )

    assert worker_record is not None
    assert audit_record is not None


def test_audit_update_rejected(
    db_session,
    saved_audit,
):
    """Database trigger prevents audit modification."""

    with pytest.raises(IntegrityError):
        db_session.execute(
            update(AuditLogModel)
            .where(
                AuditLogModel.id == saved_audit.id
            )
            .values(
                holiday_pay_due=Decimal("999.99")
            )
        )

    db_session.rollback()


def test_audit_delete_rejected(
    db_session,
    saved_audit,
):
    """Database trigger prevents audit deletion."""

    with pytest.raises(IntegrityError):
        db_session.execute(
            delete(AuditLogModel)
            .where(
                AuditLogModel.id == saved_audit.id
            )
        )

    db_session.rollback()


def test_worker_creation_not_committed_early(
    db_session,
    worker,
):
    """Worker creation remains pending until transaction commit."""

    repo = AuditRepository(db_session)

    repo.get_or_create_worker(worker)

    assert db_session.get(
        WorkerModel,
        worker.id,
    ) is not None

    db_session.rollback()

    assert db_session.get(
        WorkerModel,
        worker.id,
    ) is None


def test_conflicting_worker_details_rejected(
    db_session,
    worker,
    pay_period,
    calculation_result,
):
    """An existing worker ID cannot silently change identity."""

    repo = AuditRepository(db_session)

    repo.get_or_create_worker(worker)

    repo.log_calculation(
        calculation_result,
        pay_period,
    )

    conflicting_worker = Worker(
        id=worker.id,
        name="Different Worker",
        worker_type=WorkerType.IRREGULAR_HOURS,
        leave_year_start=date(2026, 4, 1),
    )

    with pytest.raises(
        ValueError,
        match="different profile details",
    ):
        repo.get_or_create_worker(
            conflicting_worker
        )


def test_audit_history_retrieval(
    db_session,
    saved_audit,
):
    """Audit history returns the committed record."""

    repo = AuditRepository(db_session)

    history = repo.get_worker_audit_history(
        saved_audit.worker_id
    )

    assert len(history) == 1

    assert history[0].id == saved_audit.id


def test_audit_record_survives_failed_update(
    db_session,
    saved_audit,
):
    """A rejected update leaves the original record unchanged."""

    original_id = saved_audit.id

    with pytest.raises(IntegrityError):
        db_session.execute(
            update(AuditLogModel)
            .where(
                AuditLogModel.id == original_id
            )
            .values(
                holiday_pay_due=Decimal("1.00")
            )
        )

    db_session.rollback()

    record = db_session.execute(
        select(AuditLogModel)
        .where(
            AuditLogModel.id == original_id
        )
    ).scalar_one()

    assert record.holiday_pay_due == Decimal("90.53")