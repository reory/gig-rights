from io import BytesIO
from pathlib import Path

import pytest

from gig_rights.reports.pdf_generator import generate_compliance_pdf


class TestPdfGenerator:
    """Tests for ReportLab compliance PDF generation."""

    @pytest.fixture
    def default_pdf_args(self):
        """Provide valid arguments for generating a compliance PDF."""

        return {
            "worker_id": "WORKER-PDF-TEST-001",
            "worker_type": "irregular_hours",
            "pay_period_start": "2026-07-01",
            "pay_period_end": "2026-07-07",
            "hours_worked": 37.5,
            "gross_pay": 750.00,
            "accrued_hours": 4.53,
            "holiday_pay_due": 90.53,
            "rationale": (
                "Calculated using the 12.07% statutory accrual method."
            ),
        }

    def test_generate_pdf_default_returns_bytes(self, default_pdf_args):
        """Default generation returns valid PDF bytes."""

        pdf_bytes = generate_compliance_pdf(**default_pdf_args)

        assert isinstance(pdf_bytes, bytes)
        assert len(pdf_bytes) > 0
        assert pdf_bytes.startswith(b"%PDF-")

    def test_generate_pdf_with_bytesio_target(self, default_pdf_args):
        """A BytesIO target receives the generated PDF."""

        buffer = BytesIO()

        pdf_bytes = generate_compliance_pdf(
            **default_pdf_args,
            output_target=buffer,
        )

        assert isinstance(pdf_bytes, bytes)
        assert len(pdf_bytes) > 0
        assert pdf_bytes.startswith(b"%PDF-")
        assert buffer.getvalue() == pdf_bytes

    def test_generate_pdf_with_file_path_string(
        self, default_pdf_args, tmp_path
    ):
        """A string path causes the generator to write a PDF file."""

        target_path = str(tmp_path / "test_report.pdf")

        result = generate_compliance_pdf(
            **default_pdf_args,
            output_target=target_path,
        )

        assert result == target_path

        path_obj = Path(target_path)

        assert path_obj.exists()
        assert path_obj.stat().st_size > 0
        assert path_obj.read_bytes().startswith(b"%PDF-")

    def test_generate_pdf_with_path_object(
        self, default_pdf_args, tmp_path
    ):
        """A pathlib.Path target causes the generator to write a PDF."""

        target_path = tmp_path / "path_report.pdf"

        result = generate_compliance_pdf(
            **default_pdf_args,
            output_target=target_path,
        )

        assert result == target_path
        assert target_path.exists()
        assert target_path.stat().st_size > 0
        assert target_path.read_bytes().startswith(b"%PDF-")