# Voucher Support FAQ

## What does Active mean?

Active means the voucher was found in SMF.CCS_VOUCHER_REFERENCE, but REDEEMED_DATE is blank. The voucher has not been redeemed yet.

## What does Recharged mean?

Recharged means the voucher has a REDEEMED_DATE in SMF.CCS_VOUCHER_REFERENCE and a matching redeemed MSISDN in SMF.DRG_VOUCHER_REFERENCE.

## What does Not Found mean?

Not Found means no voucher row was found in SMF.CCS_VOUCHER_REFERENCE for the supplied SERIAL_NUMBER.

## What if redeemed MSISDN is missing?

If REDEEMED_DATE is present but no matching row is found in SMF.DRG_VOUCHER_REFERENCE, the voucher appears redeemed but the customer MSISDN detail is missing. This case should be verified manually.

## What input does the bot accept?

For voucher status checks, the bot accepts one numeric voucher serial number. Do not send spaces, letters, or multiple serial numbers in one message.

## Which commands are available?

Use /start or /help to see bot usage. Send a numeric voucher serial number to check status. Use /ask followed by a question to ask about approved voucher support guidance.
