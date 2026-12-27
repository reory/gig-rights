"""Shared schema and formatting for audit exports."""

import json
from collections.abc import Iterator

from gig_rights.db.models import AuditLogModel

AUDIT_EXPORT_HEADERS = [
    "audit_id",
    "worker_id",
    "created_at",
    "method_used",
    "pay_period_start",
    "pay_period_end",
    "hours_worked",
    "gross_pay",
    "entitlement_hours",
    "holiday_pay_due",
    "audit_metadata",
]

def safe_spreadsheet_text(value: str) -> str:
    """Prevent spreadsheet formula interpretation."""

    if value.lstrip().startswith(("=", "+", "-", "@")):
        return f"'{value}"

    return value


def iter_audit_export_rows(
    records: Iterator[AuditLogModel],
) -> Iterator[list[str]]:
    """Convert audit records into consistently ordered export rows."""

    for record in records:
        metadata = json.dumps(
            record.audit_metadata,
            ensure_ascii=False,
            sort_keys=True,
            default=str,
        )

        yield [
            safe_spreadsheet_text(record.id),
            safe_spreadsheet_text(record.worker_id),
            record.created_at.isoformat(),
            safe_spreadsheet_text(record.method_used),
            record.pay_period_start.isoformat(),
            record.pay_period_end.isoformat(),
            str(record.hours_worked),
            str(record.gross_pay),
            str(record.entitlement_hours),
            str(record.holiday_pay_due),
            safe_spreadsheet_text(metadata),
        ]