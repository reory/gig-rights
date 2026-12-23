"""
Custom SQLAlchemy types for exact decimal persistence.

SQLite does not have a native fixed-precision decimal storage type.

This module stores Decimal values as strings and restores them
as Decimal objects when records are retrieved.
"""

from decimal import Decimal, InvalidOperation

from sqlalchemy import String
from sqlalchemy.types import TypeDecorator


class DecimalString(TypeDecorator):
    """
    Persist decimal values without floating-point conversion.

    Database representation:
        TEXT

    Python representation:
        decimal.Decimal

    Example:
        Decimal("90.53") -> "90.53" -> Decimal("90.53")
    """

    impl = String(80)

    cache_ok = True

    def process_bind_param(self, value, dialect):
        """
        Convert a Decimal value into a database-safe string.
        """

        if value is None:
            return None

        if isinstance(value, float):
            raise TypeError(
                "Floating-point values are not accepted. "
                "Use Decimal or a decimal string."
            )

        try:
            decimal_value = Decimal(str(value))

        except (InvalidOperation, ValueError, TypeError) as exc:
            raise ValueError(
                f"Invalid decimal value: {value}"
            ) from exc

        if not decimal_value.is_finite():
            raise ValueError(
                "Decimal values must be finite."
            )

        return str(decimal_value)

    def process_result_value(self, value, dialect):
        """
        Restore a stored string to a Decimal object.
        """

        if value is None:
            return None

        return Decimal(value)