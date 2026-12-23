"""Tests for the 52-week reference-period calculator."""

from datetime import date, timedelta
from decimal import Decimal

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from gig_rights.core.calculators.reference_period import (
    ReferencePeriodCalculator,
)
from gig_rights.core.models import (
    CalculationMethod,
    PayPeriod,
    Worker,
    WorkerType,
)


@pytest.fixture
def sample_worker():
    """Provide a sample irregular-hours worker for testing."""

    return Worker(
        id="WORKER-002",
        name="Sam Taylor",
        worker_type=WorkerType.IRREGULAR_HOURS,
        leave_year_start=date(2026, 1, 1),
    )


@pytest.fixture
def sample_period():
    """Provide a sample pay period with zero hours and earnings."""

    return PayPeriod(
        start_date=date(2026, 7, 1),
        end_date=date(2026, 7, 7),
        hours_worked=Decimal("0.00"),
        gross_pay=Decimal("0.00"),
    )


def make_week(weeks_back, hours="10.00", pay="200.00"):
    """Create a distinct historical seven-day pay period."""

    start = date(2026, 6, 23) - timedelta(weeks=weeks_back)

    return PayPeriod(
        start_date=start,
        end_date=start + timedelta(days=6),
        hours_worked=Decimal(hours),
        gross_pay=Decimal(pay),
    )


class TestReferencePeriodCalculatorUnit:

    def test_standard_reference_calculation(
        self, sample_worker, sample_period
    ):
        """Calculate holiday pay using two paid historical weeks."""

        historical = [
            make_week(0),
            make_week(1),
        ]

        result = ReferencePeriodCalculator().calculate(
            sample_worker,
            sample_period,
            historical_periods=historical,
            requested_leave_hours=Decimal("8.00"),
        )

        assert result.holiday_pay_due == Decimal("160.00")
        assert result.entitlement_hours == Decimal("8.00")

        assert (
            result.method_used
            == CalculationMethod.REFERENCE_PERIOD_52_WEEKS
        )

        assert result.audit_metadata["derived_hourly_rate"] == "20.0000"
        assert result.audit_metadata["weeks_evaluated_count"] == 2
        assert result.audit_metadata["zero_pay_weeks_excluded"] == 0

    def test_zero_pay_weeks_are_excluded(
        self, sample_worker, sample_period
    ):
        """Exclude unpaid weeks from the average."""

        historical = [
            make_week(0, "10.00", "150.00"),
            make_week(1, "0.00", "0.00"),
            make_week(2, "10.00", "150.00"),
        ]

        result = ReferencePeriodCalculator().calculate(
            sample_worker,
            sample_period,
            historical_periods=historical,
            requested_leave_hours=Decimal("10.00"),
        )

        assert result.holiday_pay_due == Decimal("150.00")
        assert result.audit_metadata["weeks_evaluated_count"] == 2
        assert result.audit_metadata["zero_pay_weeks_excluded"] == 1

    def test_lookback_capped_at_52_eligible_weeks(
        self, sample_worker, sample_period
    ):
        """Use no more than 52 eligible paid weeks."""

        historical = [
            make_week(i, "10.00", "100.00")
            for i in range(60)
        ]

        result = ReferencePeriodCalculator().calculate(
            sample_worker,
            sample_period,
            historical_periods=historical,
            requested_leave_hours=Decimal("5.00"),
        )

        assert result.audit_metadata["weeks_evaluated_count"] == 52

    def test_history_is_sorted_newest_first(
        self, sample_worker, sample_period
    ):
        """Input ordering must not change the calculated result."""

        historical = [
            make_week(2, "10.00", "100.00"),
            make_week(0, "10.00", "300.00"),
            make_week(1, "10.00", "200.00"),
        ]

        result = ReferencePeriodCalculator().calculate(
            sample_worker,
            sample_period,
            historical_periods=historical,
            requested_leave_hours=Decimal("10.00"),
        )

        assert result.holiday_pay_due == Decimal("200.00")

    def test_no_earning_history_raises_error(
        self, sample_worker, sample_period
    ):
        """Reject calculations without historical earnings."""

        with pytest.raises(
            ValueError,
            match="Insufficient earning history",
        ):
            ReferencePeriodCalculator().calculate(
                sample_worker,
                sample_period,
                historical_periods=[],
                requested_leave_hours=Decimal("10.00"),
            )

    def test_all_zero_pay_weeks_raise_error(
        self, sample_worker, sample_period
    ):
        """Reject history containing only unpaid weeks."""

        historical = [
            make_week(0, "0.00", "0.00"),
            make_week(1, "0.00", "0.00"),
        ]

        with pytest.raises(
            ValueError,
            match="Insufficient earning history",
        ):
            ReferencePeriodCalculator().calculate(
                sample_worker,
                sample_period,
                historical_periods=historical,
                requested_leave_hours=Decimal("5.00"),
            )

    def test_positive_earnings_without_hours_rejected(
        self, sample_worker, sample_period
    ):
        """Do not silently calculate zero pay for missing hours."""

        historical = [
            make_week(0, "0.00", "100.00"),
        ]

        with pytest.raises(
            ValueError,
            match="positive recorded hours",
        ):
            ReferencePeriodCalculator().calculate(
                sample_worker,
                sample_period,
                historical_periods=historical,
                requested_leave_hours=Decimal("5.00"),
            )

    def test_duplicate_historical_periods_rejected(
        self, sample_worker, sample_period
    ):
        """Reject duplicated weekly pay records."""

        historical = [
            make_week(0),
            make_week(0),
        ]

        with pytest.raises(
            ValueError,
            match="Duplicate historical pay period",
        ):
            ReferencePeriodCalculator().calculate(
                sample_worker,
                sample_period,
                historical_periods=historical,
                requested_leave_hours=Decimal("5.00"),
            )

    def test_overlapping_periods_rejected(
        self, sample_worker, sample_period
    ):
        """Reject overlapping seven-day pay records."""

        first = make_week(0)

        overlapping = PayPeriod(
            start_date=date(2026, 6, 20),
            end_date=date(2026, 6, 26),
            hours_worked=Decimal("10.00"),
            gross_pay=Decimal("200.00"),
        )

        with pytest.raises(
            ValueError,
            match="overlap",
        ):
            ReferencePeriodCalculator().calculate(
                sample_worker,
                sample_period,
                historical_periods=[first, overlapping],
                requested_leave_hours=Decimal("5.00"),
            )

    def test_records_outside_104_weeks_excluded(
        self, sample_worker, sample_period
    ):
        """Exclude records beyond the configured lookback window."""

        historical = [
            make_week(0, "10.00", "200.00"),
            make_week(110, "10.00", "1000.00"),
        ]

        result = ReferencePeriodCalculator().calculate(
            sample_worker,
            sample_period,
            historical_periods=historical,
            requested_leave_hours=Decimal("5.00"),
        )

        assert result.audit_metadata["weeks_evaluated_count"] == 1
        assert result.holiday_pay_due == Decimal("100.00")


class TestReferencePeriodCalculatorHypothesis:
    """Property-based tests for reference-period calculations."""

    @settings(deadline=None)
    @given(
        leave_hours=st.decimals(
            min_value=Decimal("0.00"),
            max_value=Decimal("100.00"),
            places=2,
        ),
        pay_per_week=st.decimals(
            min_value=Decimal("0.01"),
            max_value=Decimal("1000.00"),
            places=2,
        ),
        hours_per_week=st.decimals(
            min_value=Decimal("0.01"),
            max_value=Decimal("80.00"),
            places=2,
        ),
        num_weeks=st.integers(
            min_value=1,
            max_value=60,
        ),
    )
    def test_reference_period_invariants(
        self,
        leave_hours,
        pay_per_week,
        hours_per_week,
        num_weeks,
    ):
        """Verify non-negative results and 52-week selection limits."""

        worker = Worker(
            id="WORKER-HYP",
            name="Hypothesis Worker",
            worker_type=WorkerType.IRREGULAR_HOURS,
            leave_year_start=date(2026, 1, 1),
        )

        current_period = PayPeriod(
            start_date=date(2026, 7, 1),
            end_date=date(2026, 7, 7),
            hours_worked=Decimal("0.00"),
            gross_pay=Decimal("0.00"),
        )

        historical = [
            make_week(
                i,
                str(hours_per_week),
                str(pay_per_week),
            )
            for i in range(num_weeks)
        ]

        result = ReferencePeriodCalculator().calculate(
            worker,
            current_period,
            historical_periods=historical,
            requested_leave_hours=leave_hours,
        )

        assert result.holiday_pay_due >= Decimal("0.00")
        assert result.holiday_pay_due.as_tuple().exponent == -2

        expected_weeks = min(num_weeks, 52)

        assert (
            result.audit_metadata["weeks_evaluated_count"]
            == expected_weeks
        )