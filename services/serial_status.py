from response_formatter import format_voucher_response
from voucher_service import check_voucher_status


def process_serial_command(serial_number: str, config) -> str:
    """Handle /serial routing and return formatted voucher status."""

    # Business logic remains in voucher_service.py
    result = check_voucher_status(config, serial_number)
    return format_voucher_response(result)
