"""Abstract base class for statutory holiday entitlement calculators."""

from abc import ABC, abstractmethod

from gig_rights.core.models import CalculationResult, PayPeriod, Worker


class BaseHolidayCalculator(ABC):
    """Define the interface for statutory holiday calculations."""

    @abstractmethod
    def calculate(
        self, worker: Worker, current_period: PayPeriod, **kwargs
    ) -> CalculationResult:
        """Calculate holiday entitlement and return an audit-ready result."""
        
        # Enforce implementation of this method in concrete calculator subclasses.
        raise NotImplementedError
