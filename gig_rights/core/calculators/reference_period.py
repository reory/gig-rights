"""
52-week holiday pay reference-period calculator.

Features:
- Chronological sorting
- Zero-pay week exclusion
- Maximum 52 eligible paid weeks
- Maximum 104-week lookback
- Duplicate and overlapping period detection
- Decimal-based financial calculations
"""

from datetime import timedelta
from decimal import ROUND_HALF_UP, Decimal
from itertools import pairwise

from gig_rights.core.calculators.base import BaseHolidayCalculator
from gig_rights.core.models import (
    CalculationMethod,
    CalculationResult,
    PayPeriod,
    Worker,
)


class ReferencePeriodCalculator(BaseHolidayCalculator):
    """Calculate holiday pay using historical weekly earnings."""

    MAX_ELIGIBLE_WEEKS = 52
    MAX_LOOKBACK_WEEKS = 104

    def calculate(
        self,
        worker: Worker,
        current_period: PayPeriod,
        **kwargs,
    ) -> CalculationResult:
        """Calculate holiday pay using validated historical records."""

        historical_periods: list[PayPeriod] = kwargs.get(
            "historical_periods",
            [],
        )

        requested_leave_hours = Decimal(
            str(kwargs.get("requested_leave_hours", "0.0"))
        )

        if requested_leave_hours < 0:
            raise ValueError(
                "Requested leave hours cannot be negative"
            )

        ordered_periods = sorted(
            historical_periods,
            key=lambda period: period.end_date,
            reverse=True,
        )

        seen_start_dates = set()

        for period in ordered_periods:

            period_length = (
                period.end_date - period.start_date
            ).days

            if period_length != 6:
                raise ValueError(
                    "Historical pay periods must each cover seven days"
                )

            if period.end_date >= current_period.start_date:
                raise ValueError(
                    "Historical pay periods must precede "
                    "the current period"
                )

            if period.start_date in seen_start_dates:
                raise ValueError(
                    "Duplicate historical pay period"
                )

            seen_start_dates.add(period.start_date)

            if (
                period.gross_pay > 0
                and period.hours_worked <= 0
            ):
                raise ValueError(
                    "Positive earnings require positive recorded hours"
                )

        for newer, older in pairwise(ordered_periods):
            if older.end_date >= newer.start_date:
                raise ValueError(
                    "Historical pay periods overlap"
                )

        earliest_allowed_date = (
            current_period.start_date
            - timedelta(weeks=self.MAX_LOOKBACK_WEEKS)
        )

        lookback_periods = [
            period
            for period in ordered_periods
            if period.start_date >= earliest_allowed_date
        ]

        zero_pay_weeks = sum(
            1
            for period in lookback_periods
            if period.gross_pay == 0
        )

        eligible_periods = [
            period
            for period in lookback_periods
            if period.gross_pay > 0
        ][:self.MAX_ELIGIBLE_WEEKS]

        if not eligible_periods:
            raise ValueError(
                "Insufficient earning history to evaluate "
                "52-week reference period."
            )

        total_earnings = sum(
            (
                period.gross_pay
                for period in eligible_periods
            ),
            Decimal("0.00"),
        )

        total_hours = sum(
            (
                period.hours_worked
                for period in eligible_periods
            ),
            Decimal("0.00"),
        )

        if total_hours <= 0:
            raise ValueError(
                "Insufficient recorded hours to calculate "
                "an average hourly rate"
            )

        average_hourly_rate = (
            total_earnings / total_hours
        ).quantize(
            Decimal("0.0001"),
            rounding=ROUND_HALF_UP,
        )

        holiday_pay_due = (
            requested_leave_hours * average_hourly_rate
        ).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )

        return CalculationResult(
            worker_id=worker.id,
            method_used=CalculationMethod.REFERENCE_PERIOD_52_WEEKS,
            pay_period_start=current_period.start_date,
            pay_period_end=current_period.end_date,
            entitlement_hours=requested_leave_hours,
            holiday_pay_due=holiday_pay_due,
            audit_metadata={
                "weeks_evaluated_count": len(eligible_periods),
                "total_lookback_earnings": str(total_earnings),
                "total_lookback_hours": str(total_hours),
                "derived_hourly_rate": str(average_hourly_rate),
                "zero_pay_weeks_excluded": zero_pay_weeks,
                "max_eligible_weeks": self.MAX_ELIGIBLE_WEEKS,
                "max_lookback_weeks": self.MAX_LOOKBACK_WEEKS,
                "requested_leave_hours": str(requested_leave_hours),
            },
        )