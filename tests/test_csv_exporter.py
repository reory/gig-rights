"""Generate CSV exports from calculation audit records."""

import csv
from collections.abc import Iterable
from io import StringIO

from gig_rights.db.models import AuditLogModel
from gig_rights.reports.export_schema import (
    AUDIT_EXPORT_HEADERS,
    iter_audit_export_rows,
)


def generate_audit_csv(
    records: Iterable[AuditLogModel],
) -> str:
    """Export calculation audit records as structured CSV text."""
    output = StringIO(newline="")

    writer = csv.writer(
        output,
        lineterminator="\n",
    )

    writer.writerow(AUDIT_EXPORT_HEADERS)

    for row in iter_audit_export_rows(iter(records)):
        writer.writerow(row)

    return output.getvalue()