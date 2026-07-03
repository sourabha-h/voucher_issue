from dataclasses import dataclass
from datetime import date, datetime
from enum import Enum
from typing import Optional

from db_connection import get_smf_connection
from config import AppConfig


class VoucherStatus(str, Enum):
    NOT_FOUND = "NOT_FOUND"
    ACTIVE = "ACTIVE"
    RECHARGED = "RECHARGED"
    REDEEMED_DETAILS_MISSING = "REDEEMED_DETAILS_MISSING"
    ERROR = "ERROR"


@dataclass(frozen=True)
class VoucherResult:
    """Structured voucher result before Telegram formatting."""

    status: VoucherStatus
    serial_number: str
    ccs_id: Optional[int] = None
    redeemed_date: Optional[datetime | date] = None
    redeemed_by_msisdn: Optional[str] = None
    error_message: Optional[str] = None


def check_voucher_status(config: AppConfig, serial_number: str) -> VoucherResult:
    """
    Phase 1 business flow:
    1. Find voucher in SMF.CCS_VOUCHER_REFERENCE by SERIAL_NUMBER.
    2. If REDEEMED_DATE is null, voucher is active.
    3. If REDEEMED_DATE is present, use CCS ID to find redeemed MSISDN
       from SMF.DRG_VOUCHER_REFERENCE.
    """

    try:
        with get_smf_connection(config) as connection:
            ccs_row = _fetch_ccs_voucher(connection, serial_number)

            if ccs_row is None:
                return VoucherResult(
                    status=VoucherStatus.NOT_FOUND,
                    serial_number=serial_number,
                )

            ccs_id, redeemed_date = ccs_row

            if redeemed_date is None:
                return VoucherResult(
                    status=VoucherStatus.ACTIVE,
                    serial_number=serial_number,
                    ccs_id=ccs_id,
                )

            redeemed_by_msisdn = _fetch_redeemed_msisdn(connection, ccs_id)

            if redeemed_by_msisdn:
                return VoucherResult(
                    status=VoucherStatus.RECHARGED,
                    serial_number=serial_number,
                    ccs_id=ccs_id,
                    redeemed_date=redeemed_date,
                    redeemed_by_msisdn=redeemed_by_msisdn,
                )

            return VoucherResult(
                status=VoucherStatus.REDEEMED_DETAILS_MISSING,
                serial_number=serial_number,
                ccs_id=ccs_id,
                redeemed_date=redeemed_date,
            )

    except Exception as exc:
        return VoucherResult(
            status=VoucherStatus.ERROR,
            serial_number=serial_number,
            error_message=str(exc),
        )


def _fetch_ccs_voucher(connection, serial_number: str):
    """Read voucher master row from SMF.CCS_VOUCHER_REFERENCE."""

    sql = """
        SELECT ID, REDEEMED_DATE
        FROM SMF.CCS_VOUCHER_REFERENCE
        WHERE SERIAL_NUMBER = :serial_number
    """

    with connection.cursor() as cursor:
        cursor.execute(sql, serial_number=serial_number)
        return cursor.fetchone()


def _fetch_redeemed_msisdn(connection, ccs_id: int) -> Optional[str]:
    """Read redeemed MSISDN from SMF.DRG_VOUCHER_REFERENCE."""

    sql = """
        SELECT REDEEMED_BY_MSISDN
        FROM SMF.DRG_VOUCHER_REFERENCE
        WHERE CCS_VOUCHER_REFERENCE = :ccs_id
    """

    with connection.cursor() as cursor:
        cursor.execute(sql, ccs_id=ccs_id)
        row = cursor.fetchone()

    if row is None:
        return None

    return str(row[0]) if row[0] is not None else None
