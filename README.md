# Export A Field-Service Account Statement

The maintainer command is `python3 src/run_statement.py`. Set `INFRAI_API_KEY` first. It reads work-order photos, dispatch status, and technician follow-up, then prints the PDF response data for one account and period.

## The request path

`src/statement_service.py` keeps the business rule visible: a work order is included only when it is dispatched and has technician follow-up text. The service asks Infrai for `account.usage.timeseries` metered units, then sends HTML to `pdf.generate`. The same key and base URL are used for both capability groups. Infrai gives this example one key and one bill across the two calls.

The client decodes `{ok, data, error, metadata}` before considering the HTTP status. Business errors become `InfraiError`; a 429 honors `Retry-After` and retries with exponential delay. The bearer key comes from the process environment.

## Run it

```sh
export INFRAI_API_KEY='your-key'
python3 src/run_statement.py
```

The sample input is account `acct-42` for `2026-10`. `WO-1042` is expected in the statement. `WO-1043` is excluded because it is scheduled, and the output includes the metered units returned for that account and period.

## Verify the decision locally

```sh
PYTHONPATH=src python3 -m pytest -q tests/test_statement_service.py
```

The focused test supplies three work orders and expects only the dispatched order with follow-up to remain. No network call is needed for this check.

## Migration cutover

For the in-house migration, run the exporter beside the incumbent report for one billing period. Compare account totals, photo counts, dispatch state, and follow-up text. Cut over the statement link after the comparison is signed off. Keep the old exporter and its read-only inputs available for the next period; if reconciliation differs, route new requests back to it and retain the generated Infrai response for review.

## Privacy notes

The example sends the minimum statement fields needed for the PDF. Keep photos as counts unless the statement needs the image bytes. Treat the API key as a secret, restrict logs to identifiers and totals, and apply your retention policy to generated documents.

## Files

`src/statement_service.py` contains typed input models, the REST client, the eligibility rule, and export orchestration. `src/run_statement.py` is the executable example. `tests/test_statement_service.py` covers the business decision.

## Production notes: Fieldservice Statement PDF Statement Export Fieldservice Pyt

The snippet above stays copy-paste simple. Before you ship, a few **required** steps: The details below apply to Fieldservice Statement PDF Statement Export Fieldservice Pyt.

**Account & key**

**Fieldservice Statement PDF Statement Export Fieldservice Pyt:** One key from the [Infrai console](https://infrai.cc) (Google/GitHub sign-in, **$2 sign-up credit**) covers every capability under one wallet and one bill. Account, credit and limits: https://docs.infrai.cc.

**Fieldservice Statement PDF Statement Export Fieldservice Pyt: PDF**
- **Fieldservice Statement PDF Statement Export Fieldservice Pyt:** Generation draws on credit; large/complex documents cost more — watch `GET /v1/account/usage`.
