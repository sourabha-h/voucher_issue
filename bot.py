import time

import requests

from config import load_config, validate_config
from response_formatter import (
    format_help_message,
    format_invalid_input_message,
    format_service_list_message,
    format_voucher_response,
)
from services.serial_status import process_serial_command
from validators import validate_serial_number
from voucher_service import check_voucher_status


config = load_config()
BASE_URL = f"https://api.telegram.org/bot{config.telegram_bot_token}"


def send_message(chat_id: int, text: str) -> None:
    """Send text response back to Telegram."""

    response = requests.post(
        f"{BASE_URL}/sendMessage",
        json={"chat_id": chat_id, "text": text},
        timeout=10,
    )
    response.raise_for_status()


def get_bot_info() -> dict:
    """Validate bot token and fetch bot details from Telegram."""

    response = requests.get(f"{BASE_URL}/getMe", timeout=10)
    response.raise_for_status()
    return response.json()


def handle_message(chat_id: int, text: str, sender_name: str) -> None:
    """Handle one Telegram message from one user."""

    print(f"From: {sender_name}")
    print(f"Chat ID: {chat_id}")
    print(f"Message: {text}")
    print("-" * 50)

    # Optional safety lock: after ADMIN_CHAT_ID is set, only your account can use it.
    if config.admin_chat_id is not None and chat_id != config.admin_chat_id:
        send_message(chat_id, "Unauthorized.")
        return

    normalized = text.strip()
    command = normalized.split(maxsplit=1)[0].lower()

    if normalized in {"/start", "/help"}:
        send_message(chat_id, format_help_message())
        return

    if normalized in {"/service", "/services"}:
        send_message(chat_id, format_service_list_message())
        return

    if command == "/serial":
        tokens = normalized.split(maxsplit=1)
        if len(tokens) == 1 or not tokens[1].strip():
            send_message(
                chat_id,
                format_invalid_input_message("Please provide a serial number with /serial."),
            )
            return

        serial_input = tokens[1].strip()
        is_valid, serial_or_reason = validate_serial_number(serial_input)
        if not is_valid:
            send_message(chat_id, format_invalid_input_message(serial_or_reason))
            return

        reply = process_serial_command(serial_or_reason, config)
        send_message(chat_id, reply)
        return

    if command == "/ask":
        question = normalized[len("/ask") :].strip()
        if not question:
            send_message(
                chat_id,
                format_invalid_input_message("Please provide a question after /ask."),
            )
            return

        try:
            from services.rag_service import answer_voucher_question, format_rag_response

            result = answer_voucher_question(question)
            send_message(chat_id, format_rag_response(result))
        except Exception:
            send_message(
                chat_id,
                "RAG support is temporarily unavailable. Voucher status check is still available.",
            )
        return

    send_message(chat_id, "Wrong command. Use /services to see available services.")


def main() -> None:
    validate_config(config)

    bot_info = get_bot_info()
    if not bot_info.get("ok"):
        raise RuntimeError(f"Telegram token check failed: {bot_info}")

    bot_username = bot_info["result"].get("username")
    print(f"Bot connected: @{bot_username}")
    print("Listening for Telegram voucher serial numbers. Press Ctrl+C to stop.")
    if config.admin_chat_id is None:
        print("ADMIN_CHAT_ID is blank. First run mode: any sender can use the bot.")
        print("Send a message to your bot, copy your Chat ID from here, then set ADMIN_CHAT_ID.")
    print("-" * 50)

    offset = None

    while True:
        try:
            response = requests.get(
                f"{BASE_URL}/getUpdates",
                params={"timeout": 30, "offset": offset},
                timeout=40,
            )
            response.raise_for_status()
            payload = response.json()

            for update in payload.get("result", []):
                offset = update["update_id"] + 1

                message = update.get("message") or {}
                text = message.get("text")
                chat = message.get("chat") or {}
                chat_id = chat.get("id")
                sender_name = chat.get("first_name") or chat.get("username") or "Unknown"

                if chat_id is not None and text:
                    handle_message(chat_id, text, sender_name)

        except KeyboardInterrupt:
            print("\nStopped.")
            break
        except Exception as exc:
            print(f"Error: {exc}")
            time.sleep(5)


if __name__ == "__main__":
    main()
