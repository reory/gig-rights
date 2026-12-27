"""Tests for Excel calculation audit exports."""

import json
from io import BytesIO

import pytest
from openpyxl import load_workbook

from gig_rights.reports.excel_exporter import generate_audit_excel
from gig_rights.reports.export_schema import AUDIT_EXPORT_HEADERS


@pytest.fixture
def workbook(saved_audit):
    """Provide a generated Excel workbook for testing."""
    content = generate_audit_excel([saved_audit])

    workbook = load_workbook(BytesIO(content))

    yield workbook

    workbook.close()


class TestExcelExporter:
    """Verify Excel structure, formatting and exported values."""


    def test_returns_valid_xlsx(self, saved_audit):
        """Generate a valid XLSX binary document."""

        content = generate_audit_excel([saved_audit])

        assert isinstance(content, bytes)
        assert content.startswith(b"PK")

        workbook = load_workbook(BytesIO(content))

        assert workbook.sheetnames == ["Audit Records"]

        workbook.close()


    def test_headers(self, workbook):
        """Export the expected headers in the correct order."""

        worksheet = workbook.active

        headers = [
            cell.value
            for cell in worksheet[1]
        ]

        assert headers == AUDIT_EXPORT_HEADERS


    def test_record_values(self, workbook):
        """Export worker identifiers and calculation details."""

        worksheet = workbook.active

        assert worksheet["B2"].value == "WORKER-CSV-001"
        assert worksheet["D2"].value == "rolled_up_pay"
        assert worksheet["E2"].value == "2026-07-01"
        assert worksheet["F2"].value == "2026-07-07"


    def test_decimal_precision(self, workbook):
        """Preserve exact decimal values as text."""

        worksheet = workbook.active

        assert worksheet["G2"].value == "37.50"
        assert worksheet["H2"].value == "750.00"
        assert worksheet["I2"].value == "4.53"
        assert worksheet["J2"].value == "90.53"

        assert worksheet["J2"].data_type == "s"


    def test_metadata(self, workbook):
        """Preserve audit metadata as valid JSON."""

        worksheet = workbook.active

        metadata = json.loads(
            worksheet["K2"].value
        )

        assert metadata == {
            "method": "rolled_up_pay",
            "rate": "0.1207",
        }


    def test_frozen_headers(self, workbook):
        """Keep column headings visible when scrolling."""

        assert workbook.active.freeze_panes == "A2"


    def test_header_formatting(self, workbook):
        """Apply consistent styling to the header row."""

        worksheet = workbook.active

        assert worksheet["A1"].font.bold is True
        assert worksheet["A1"].fill.fill_type == "solid"


    def test_empty_export(self):
        """Generate a header-only workbook for empty records."""

        content = generate_audit_excel([])

        workbook = load_workbook(BytesIO(content))

        worksheet = workbook.active

        assert worksheet.max_row == 1

        workbook.close()


    def test_formula_protection(self, saved_audit):
        """Prevent formula-like identifiers from becoming Excel formulas."""

        saved_audit.worker_id = "=SUM(1+1)"

        content = generate_audit_excel([saved_audit])

        workbook = load_workbook(BytesIO(content))

        worksheet = workbook.active

        assert worksheet["B2"].value == "'=SUM(1+1)"
        assert worksheet["B2"].data_type == "s"

        workbook.close()