from datetime import date, datetime

from voucher_service import VoucherResult, VoucherStatus


def format_voucher_response(result: VoucherResult) -> str:
    """Convert structured voucher result into a readable Telegram reply."""

    if result.status == VoucherStatus.NOT_FOUND:
        return (
            "Voucher Status: Not Found\n\n"
            f"Serial Number: {result.serial_number}\n"
            "No matching voucher was found in SMF.CCS_VOUCHER_REFERENCE."
        )

    if result.status == VoucherStatus.ACTIVE:
        return (
            "Voucher Status: Active\n\n"
            f"Serial Number: {result.serial_number}\n"
            "This voucher has not been redeemed yet."
        )

    if result.status == VoucherStatus.RECHARGED:
        return (
            "Voucher Status: Recharged\n\n"
            f"Serial Number: {result.serial_number}\n"
            f"Redeemed Date: {_format_date(result.redeemed_date)}\n"
            f"Redeemed By MSISDN: {result.redeemed_by_msisdn}"
        )

    if result.status == VoucherStatus.REDEEMED_DETAILS_MISSING:
        return (
            "Voucher Status: Redeemed\n\n"
            f"Serial Number: {result.serial_number}\n"
            f"Redeemed Date: {_format_date(result.redeemed_date)}\n\n"
            "MSISDN detail was not found in SMF.DRG_VOUCHER_REFERENCE. "
            "Please verify manually."
        )

    return (
        "Voucher Status: Error\n\n"
        f"Serial Number: {result.serial_number}\n"
        f"Error: {result.error_message or 'Unknown error'}"
    )


def format_help_message() -> str:
    return (
        "Voucher Issue Bot is active.\n"
        "Use /services to see available services.\n\n"
        "Examples:\n"
        "/serial 1234567890\n"
        "/ask what does active mean?"
    )


def format_service_list_message() -> str:
    return (
        "/serial <voucher_serial_number> - Check voucher status by serial number\n"
        "Example: /serial 73446541\n\n"
        "/ask <question> - Ask a knowledge question about vouchers\n"
        "Example: /ask what does active mean?"
    )


def format_invalid_input_message(reason: str) -> str:
    return (
        f"{reason}\n\n"
        "Wrong command. Use /services to see available services."
    )


def _format_date(value: datetime | date | None) -> str:
    if value is None:
        return "N/A"

    if isinstance(value, datetime):
        return value.strftime("%d-%b-%Y %H:%M:%S")

    return value.strftime("%d-%b-%Y")
