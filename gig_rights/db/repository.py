"""
GigRights audit repository.

Responsibilities:
- Worker persistence
- Calculation audit logging
- Transaction management
- Audit history retrieval
"""

from loguru import logger
from sqlalchemy.orm import Session

from gig_rights.core.models import (
    CalculationResult,
    PayPeriod,
    Worker,
)
from gig_rights.db.models import (
    AuditLogModel,
    WorkerModel,
)


class AuditRepository:
    """Repository for worker profiles and calculation audit records."""

    def __init__(self, db: Session):
        self.db = db


    def get_or_create_worker(
        self,
        worker: Worker,
    ) -> WorkerModel:
        """
        Retrieve an existing worker or stage a new one.

        This method does not commit the transaction.
        """

        existing = self.db.get(
            WorkerModel,
            worker.id,
        )

        if existing is not None:

            if (
                existing.name != worker.name
                or existing.worker_type != worker.worker_type.value
                or existing.leave_year_start != worker.leave_year_start
            ):
                raise ValueError(
                    "Worker ID already exists with different "
                    "profile details."
                )

            logger.debug(
                f"Retrieved worker profile: {worker.id}"
            )

            return existing

        db_worker = WorkerModel(
            id=worker.id,
            name=worker.name,
            worker_type=worker.worker_type.value,
            leave_year_start=worker.leave_year_start,
        )

        self.db.add(db_worker)

        # Send the INSERT without committing.
        self.db.flush()

        logger.info(
            f"Staged new worker profile: {worker.id}"
        )

        return db_worker


    def log_calculation(
        self,
        result: CalculationResult,
        current_period: PayPeriod,
    ) -> AuditLogModel:
        """
        Persist an audit record and commit the transaction.

        Any previously staged worker record is committed
        together with the calculation.
        """

        log_entry = AuditLogModel(
            worker_id=result.worker_id,
            method_used=result.method_used.value,
            pay_period_start=result.pay_period_start,
            pay_period_end=result.pay_period_end,
            hours_worked=current_period.hours_worked,
            gross_pay=current_period.gross_pay,
            entitlement_hours=result.entitlement_hours,
            holiday_pay_due=result.holiday_pay_due,
            audit_metadata=result.audit_metadata,
        )

        try:
            self.db.add(log_entry)

            self.db.flush()

            self.db.commit()

            self.db.refresh(log_entry)

            logger.success(
                "Calculation committed successfully | "
                f"Worker: {result.worker_id} | "
                f"Audit ID: {log_entry.id}"
            )

            return log_entry

        except Exception:
            self.db.rollback()

            logger.exception(
                "Audit transaction failed | "
                f"Worker: {result.worker_id}"
            )

            raise


    def rollback(self):
        """Roll back any pending repository transaction."""

        self.db.rollback()


    def get_worker_audit_history(
        self,
        worker_id: str,
    ) -> list[AuditLogModel]:
        """Return audit records, newest first."""

        history = (
            self.db.query(AuditLogModel)
            .filter(
                AuditLogModel.worker_id == worker_id
            )
            .order_by(
                AuditLogModel.created_at.desc(),
                AuditLogModel.id.desc(),
            )
            .all()
        )

        logger.debug(
            f"Retrieved {len(history)} audit records "
            f"for worker {worker_id}"
        )

        return history