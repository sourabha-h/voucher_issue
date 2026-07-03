# Voucher Telegram Bot

Phase 1 flow:

```text
Telegram user -> Python bot -> SMF DB -> Telegram reply
```

The bot accepts one voucher serial number, checks `SMF.CCS_VOUCHER_REFERENCE`,
and replies whether the voucher is active or recharged.

It also has a small local RAG test path for approved voucher support guidance:

```text
/ask what does active mean?
```

## Files

| File | Purpose |
|---|---|
| `bot.py` | Telegram polling and message handling |
| `config.py` | Loads `.env` configuration |
| `db_connection.py` | Opens Oracle SMF DB connection |
| `voucher_service.py` | Voucher lookup and business logic |
| `response_formatter.py` | Telegram reply formatting |
| `services/rag_service.py` | Local approved-document retrieval for `/ask` questions |
| `validators.py` | Serial number validation |
| `knowledge_base/` | Approved voucher support documents used by RAG |
| `.env.example` | Sample configuration |

## Setup

```bash
cd voucher_telegram_bot
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env` and fill the Telegram token plus SMF DB details.

For SID-based Oracle connection, use:

```env
SMF_DB_SID=ORCL
SMF_DB_SERVICE_NAME=
```

For service-name based Oracle connection, use:

```env
SMF_DB_SID=
SMF_DB_SERVICE_NAME=ORCLPDB1
```

## Run

```bash
python bot.py
```

Send `/start` first. The terminal prints your `Chat ID`.
Put that value in `ADMIN_CHAT_ID` to allow only your Telegram account.

Ask approved support questions with:

```text
/ask what does recharged mean?
```

## Phase 1 Rules

1. Query `SMF.CCS_VOUCHER_REFERENCE` using `SERIAL_NUMBER`.
2. If no row is found, reply `Voucher Status: Not Found`.
3. If `REDEEMED_DATE` is null, reply `Voucher Status: Active`.
4. If `REDEEMED_DATE` is present, take `ID` from `CCS_VOUCHER_REFERENCE`.
5. Query `SMF.DRG_VOUCHER_REFERENCE` using `CCS_VOUCHER_REFERENCE = ID`.
6. If DRG row is found, reply with redeemed date and `REDEEMED_BY_MSISDN`.
7. If DRG row is missing, reply that redeemed MSISDN detail was not found.
