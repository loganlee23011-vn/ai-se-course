# Payment Service Troubleshooting Guide
## Error Code: PS-001 - Invalid Card Token
- **Cause**: The `card_token` provided for `POST /payments` is malformed or has
expired.
- **Resolution**: Prompt the user to re-enter their payment details. Ensure
client-side validation is working correctly.
## Error Code: PS-002 - Insufficient Funds
- **Cause**: The user's bank declined the transaction due to insufficient funds.
- **Resolution**: Inform the user and suggest trying a different payment method.
## Error Code: PS-003 - Gateway Timeout
- **Cause**: The third-party payment gateway did not respond within the expected
timeframe. This can be intermittent.
- **Resolution**: Implement retry logic on the client-side. If persistent, check
gateway status page.
## Common Issue: Missing Authentication Token
- **Symptom**: `401 Unauthorized` responses for any API call.
- **Resolution**: Ensure the client is sending a valid JWT token in the
`Authorization` header.