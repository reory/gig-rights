"""Regression tests for Phase 2 application correctness."""

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

import gig_rights.db.models  # noqa: F401
from gig_rights.core.calculators.reference_period import (
    ReferencePeriodCalculator,
)
from gig_rights.core.classification import WorkerType
from gig_rights.core.models import PayPeriod, Worker
from gig_rights.db.session import Base


def test_orm_tables_registered():
    """Verify that SQLAlchemy knows about the required tables."""

    expected_tables = {
        "workers",
        "audit_logs",
    }

    assert expected_tables.issubset(Base.metadata.tables)


def test_invalid_pay_period_dates():
    """Reject a pay period whose end date precedes its start date."""

    with pytest.raises(
        ValidationError,
        match="Pay period end date cannot precede start date",
    ):
        PayPeriod(
            start_date=date(2026, 7, 8),
            end_date=date(2026, 7, 7),
            hours_worked=Decimal("1.00"),
            gross_pay=Decimal("10.00"),
        )


def test_negative_leave_rejected():
    """Reject negative requested holiday hours."""

    worker = Worker(
        id="W1",
        name="Test Worker",
        worker_type=WorkerType.IRREGULAR_HOURS,
        leave_year_start=date(2026, 1, 1),
    )

    current_period = PayPeriod(
        start_date=date(2026, 7, 1),
        end_date=date(2026, 7, 7),
        hours_worked=Decimal("0.00"),
        gross_pay=Decimal("0.00"),
    )

    calculator = ReferencePeriodCalculator()

    with pytest.raises(
        ValueError,
        match="Requested leave hours cannot be negative",
    ):
        calculator.calculate(
            worker,
            current_period,
            requested_leave_hours=Decimal("-1.00"),
        )