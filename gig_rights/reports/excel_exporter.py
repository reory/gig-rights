"""Generate Excel workbooks from calculation audit records."""

from collections.abc import Iterable
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from gig_rights.db.models import AuditLogModel
from gig_rights.reports.export_schema import (
    AUDIT_EXPORT_HEADERS,
    iter_audit_export_rows,
)

COLUMN_WIDTHS = [
    40,  # Audit ID
    25,  # Worker ID
    28,  # Created at
    30,  # Calculation method
    20,  # Period start
    20,  # Period end
    18,  # Hours worked
    18,  # Gross pay
    20,  # Entitlement hours
    20,  # Holiday pay due
    70,  # Audit metadata
]


def generate_audit_excel(records: Iterable[AuditLogModel]) -> bytes:
    """Export calculations audit records as an XLSX workbook."""

    workbook = Workbook()

    worksheet = workbook.active
    worksheet.title = "Audit Records"

    worksheet.append(AUDIT_EXPORT_HEADERS)

    for row in iter_audit_export_rows(iter(records)):
        worksheet.append(row)

    # Format the header row
    header_fill = PatternFill(
        fill_type="solid",
        fgColor="1E293B",
    )

    for cell in worksheet[1]:
        cell.font = Font(
            bold=True,
            color="FFFFFF",
        )
        cell.fill = header_fill
        cell.alignment = Alignment(
            horizontal="center",
        )

    # Keep column headings visible when scrolling
    worksheet.freeze_panes = "A2"

    # Apply consistent column widths
    for index, width in enumerate(COLUMN_WIDTHS, start=1):
        worksheet.column_dimensions[
            get_column_letter(index)
        ].width = width

    # Preserve exported values as text
    for row in worksheet.iter_rows(min_row=2):
        for cell in row:
            cell.number_format = "@"

    output = BytesIO()

    workbook.save(output)
    workbook.close()

    return output.getvalue()