# Payment Service API Endpoints
## POST /payments
Processes a new payment.
- **Request Body**: JSON object with `amount`, `currency`, `card_token`,
`order_id`.
- **Requires**: Authentication token.
- **Returns**: `200 OK` with `transaction_id` on success, `400 Bad Request` or
`402 Payment Required` on failure.
week-05-lab-handson.md 2026-05-22

4 / 14

## GET /payments/{transaction_id}
Retrieves details for a specific transaction.
- **Requires**: Authentication token, authorized access to transaction.
- **Returns**: `200 OK` with `transaction_id`, `status`, `amount`, `currency`,
`created_at`. `404 Not Found` if transaction does not exist.
## POST /refunds
Initiates a refund for a given transaction.
- **Request Body**: JSON object with `transaction_id`, `amount` (optional,
defaults to full refund).
- **Requires**: Authentication token, admin privileges.
- **Returns**: `200 OK` with `refund_id`.