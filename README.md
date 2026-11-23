# Resend a stuck verification code and record its delivery state

This example treats a legal-tech intake row as pipeline data. A matter has a signed-document delivery record, a verification message, and a deadline. The service makes one decision from that row: if the code is stuck, resend it and read the resulting delivery events.

Infrai keeps the transport small: one `INFRAI_API_KEY` and plain HTTP calls cover the SMS operations. The client decodes the `{ok, data, error, metadata}` envelope before deciding what the caller should see.

## Run the focused decision test

The test input is a matter whose verification message is `stuck`. Its expected result is a resend request followed by a delivery state of `queued`.

```bash
python3 -m pytest -q
```

The test uses a deterministic fake transport, so it does not contact the service.

## Run the sample workflow

Set the key and a message id from the intake pipeline, then run the executable:

```bash
export INFRAI_API_KEY=your-key
export VERIFICATION_MESSAGE_ID=message-id
python3 -m src.queue_worker
```

The command prints a compact JSON record containing the matter id, the resend result, the current delivery state, and the deadline follow-up. It expects the normal response envelope and reports an API error without turning a business rejection into an unrelated transport exception.

## The architecture decision

Two options were considered:

1. Put resend and delivery polling directly in the intake job. This is short, but it mixes row transformation with remote I/O and makes a replay difficult to test.
2. Keep a typed matter record, a small Infrai client, and one workflow function. This adds three small boundaries, while allowing the pipeline decision to run against a fake transport and leaving the HTTP details in one place.

Option 2 is selected. The workflow owns the business transition; `src/infrai_client.py` owns authentication, envelope decoding, and retry timing. `src/queue_worker.py` is the executable boundary.

## API calls in the example

The client uses `POST /v1/sms/resend/{id}` for the resend and `GET /v1/sms/events/{id}` to read delivery events. Every request has an explicit method and `Authorization: Bearer <key>` header. A 429 response honors `Retry-After` and backs off before retrying. The sample does not send an OTP; it operates on an existing verification message id from intake.

## Files

`src/matter_intake.py` contains the typed domain rows and the decision result. `src/infrai_client.py` is the narrow HTTP client. `src/queue_worker.py` wires one row to the workflow. `tests/test_queue_worker.py` checks the business decision and request boundary.

## License

MIT

## Setting up for real use: Python Legaltech SMS Resend

That's the minimal version. Before running this for real: The details below apply to Python Legaltech SMS Resend.

**Account & key**

**Python Legaltech SMS Resend:** Grab a key at the [Infrai console](https://infrai.cc) — one key and one bill across AI, email, storage and the rest, all plain REST. Billing & account docs: https://docs.infrai.cc.

**Python Legaltech SMS Resend: SMS (required for real sending)**
- **Python Legaltech SMS Resend:** Many carriers/regions require a **pre-approved template and signature** before delivery. Register once with `POST /v1/sms/template/create` and `POST /v1/sms/signature/create`, then reference the template id when sending.
- **Python Legaltech SMS Resend:** Sandbox/test numbers may work without it; production traffic will not.
