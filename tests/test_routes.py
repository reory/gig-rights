"""Integration tests for GigRights API endpoints."""

from datetime import date
from unittest.mock import MagicMock, patch

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from gig_rights.api.routes import calculate_holiday_rights
from gig_rights.core.models import CalculationMethod, WorkerType
from gig_rights.db.models import Base
from gig_rights.db.session import get_db
from gig_rights.main import app


@pytest.fixture
def test_engine():
    """Create a shared in-memory SQLite test database."""

    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(engine)

    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def test_db(test_engine):
    """Provide a database session for direct route tests."""

    TestingSessionLocal = sessionmaker(bind=test_engine)

    session = TestingSessionLocal()

    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client(test_engine):
    """Provide a FastAPI client with an isolated test database."""

    TestingSessionLocal = sessionmaker(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()

        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


def make_calculation_payload(
    worker_id="WORKER-001",
    method=CalculationMethod.STATUTORY_ACCRUAL_1207,
    worker_type=WorkerType.IRREGULAR_HOURS,
):
    """Build a standard API calculation request."""

    return {
        "worker_id": worker_id,
        "worker_name": "Test Worker",
        "worker_type": worker_type.value,
        "leave_year_start": "2026-04-01",
        "method": method.value,
        "current_period": {
            "start_date": "2026-07-01",
            "end_date": "2026-07-07",
            "hours_worked": 37.5,
            "gross_pay": 750.00,
        },
    }


class TestApiRoutes:
    """Integration tests for the GigRights REST API."""

    def test_classify_worker_endpoint(self, client):
        """POST /api/v1/classify returns worker classification."""

        payload = {
            "hours_vary_by_contractor": True,
            "fixed_rotation_pattern": False,
            "unpaid_weeks_in_leave_year": False,
        }

        response = client.post(
            "/api/v1/classify",
            json=payload,
        )

        assert response.status_code == 200

        data = response.json()

        assert data["worker_type"] == "irregular_hours"
        assert data["rolled_up_pay_lawful"] is True
        assert "rationale" in data

    def test_calculate_accrual_success(self, client):
        """POST /api/v1/calculate performs an accrual calculation."""

        payload = make_calculation_payload()

        response = client.post(
            "/api/v1/calculate",
            json=payload,
        )

        assert response.status_code == 200

        data = response.json()

        assert data["worker_id"] == "WORKER-001"
        assert float(data["entitlement_hours"]) > 0
        assert float(data["holiday_pay_due"]) == 0

    def test_calculate_rolled_up_pay_success(self, client):
        """POST /api/v1/calculate performs rolled-up pay calculation."""

        payload = make_calculation_payload(
            worker_id="WORKER-002",
            method=CalculationMethod.ROLLED_UP_PAY,
        )

        response = client.post(
            "/api/v1/calculate",
            json=payload,
        )

        assert response.status_code == 200

        data = response.json()

        assert float(data["holiday_pay_due"]) > 0

    def test_calculate_reference_period_success(self, client):
        """POST /api/v1/calculate performs a reference calculation."""

        payload = make_calculation_payload(
            worker_id="WORKER-003",
            method=CalculationMethod.REFERENCE_PERIOD_52_WEEKS,
            worker_type=WorkerType.PART_YEAR,
        )

        payload["historical_periods"] = [
            {
                "start_date": "2026-06-24",
                "end_date": "2026-06-30",
                "hours_worked": 40.0,
                "gross_pay": 800.0,
            }
        ]

        payload["requested_leave_hours"] = 8.0

        response = client.post(
            "/api/v1/calculate",
            json=payload,
        )

        assert response.status_code == 200
        assert float(response.json()["holiday_pay_due"]) == 160.00

    def test_unlawful_rolled_up_pay_returns_422(self, client):
        """Reject rolled-up pay for fixed-hours workers."""

        payload = make_calculation_payload(
            worker_id="WORKER-FIXED",
            method=CalculationMethod.ROLLED_UP_PAY,
            worker_type=WorkerType.REGULAR_FIXED,
        )

        response = client.post(
            "/api/v1/calculate",
            json=payload,
        )

        assert response.status_code == 422

        assert (
            "unlawful for fixed-hours workers"
            in response.json()["detail"]
        )

    def test_negative_requested_leave_returns_422(self, client):
        """Reject negative requested leave hours at API validation."""

        payload = make_calculation_payload(
            method=CalculationMethod.REFERENCE_PERIOD_52_WEEKS,
        )

        payload["requested_leave_hours"] = -5

        response = client.post(
            "/api/v1/calculate",
            json=payload,
        )

        assert response.status_code == 422

    def test_invalid_pay_period_dates_return_422(self, client):
        """Reject an invalid pay-period date range."""

        payload = make_calculation_payload()

        payload["current_period"]["start_date"] = "2026-07-08"
        payload["current_period"]["end_date"] = "2026-07-07"

        response = client.post(
            "/api/v1/calculate",
            json=payload,
        )

        assert response.status_code == 422

    def test_unsupported_method_returns_422(self, test_db):
        """Unsupported calculation strategies raise HTTP 422."""

        mock_payload = MagicMock()

        mock_payload.worker_id = "WORKER-UNSUPPORTED"
        mock_payload.worker_name = "Test Worker"
        mock_payload.worker_type = WorkerType.IRREGULAR_HOURS
        mock_payload.leave_year_start = date(2026, 1, 1)

        mock_method = MagicMock()
        mock_method.value = "UNSUPPORTED_METHOD"

        mock_payload.method = mock_method

        with pytest.raises(HTTPException) as exc_info:
            calculate_holiday_rights(mock_payload, test_db)

        assert exc_info.value.status_code == 422

    def test_get_audit_trail_success(self, client):
        """GET /api/v1/audit/{worker_id} returns saved records."""

        payload = make_calculation_payload(
            worker_id="WORKER-AUDIT",
        )

        calculation_response = client.post(
            "/api/v1/calculate",
            json=payload,
        )

        assert calculation_response.status_code == 200

        response = client.get(
            "/api/v1/audit/WORKER-AUDIT"
        )

        assert response.status_code == 200

        records = response.json()

        assert len(records) == 1
        assert records[0]["worker_id"] == "WORKER-AUDIT"

        # Datetime should be serialized without modifying ORM descriptors.
        assert isinstance(records[0]["created_at"], str)

    def test_get_audit_trail_not_found(self, client):
        """Unknown workers return HTTP 404."""

        response = client.get(
            "/api/v1/audit/NONEXISTENT-WORKER"
        )

        assert response.status_code == 404

        assert (
            "No audit records found"
            in response.json()["detail"]
        )

    @patch("gig_rights.api.routes.generate_compliance_pdf")
    def test_download_pdf_report_success(
        self, mock_generate_pdf, client
    ):
        """GET /api/v1/reports/{worker_id}/pdf returns a PDF."""

        mock_generate_pdf.return_value = b"%PDF-1.4 Mock PDF Bytes"

        payload = make_calculation_payload(
            worker_id="WORKER-PDF",
        )

        calculation_response = client.post(
            "/api/v1/calculate",
            json=payload,
        )

        assert calculation_response.status_code == 200

        response = client.get(
            "/api/v1/reports/WORKER-PDF/pdf"
        )

        assert response.status_code == 200
        assert response.headers["content-type"] == "application/pdf"
        assert response.content == b"%PDF-1.4 Mock PDF Bytes"

        assert (
            'filename="GigRights_Report_WORKER-PDF.pdf"'
            in response.headers["content-disposition"]
        )

        mock_generate_pdf.assert_called_once()

    def test_download_pdf_report_not_found(self, client):
        """PDF requests for unknown workers return HTTP 404."""

        response = client.get(
            "/api/v1/reports/NONEXISTENT-PDF/pdf"
        )

        assert response.status_code == 404

        assert (
            "No audit records found"
            in response.json()["detail"]
        )