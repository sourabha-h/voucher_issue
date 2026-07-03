import re
from typing import Tuple


SERIAL_PATTERN = re.compile(r"^\d+$")


def validate_serial_number(text: str) -> Tuple[bool, str]:
    """Accept only one numeric voucher serial number for Phase 1."""

    serial_number = text.strip()

    if not serial_number:
        return False, "Please send a voucher serial number."

    if " " in serial_number:
        return False, "Please send only one voucher serial number."

    if not SERIAL_PATTERN.match(serial_number):
        return False, "Voucher serial number should contain digits only."

    return True, serial_number
