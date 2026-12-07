---
title: Webhook receiving without loss or duplicate processing
question: When receiving webhooks from a payment provider, how do you make sure events are not lost and side effects (updating orders, sending emails) take effect exactly once?
status: draft
created: 2026-12-06
verified_at: 2026-12-06
review_by: 2027-06-06
volatility: medium
stack: [python3.12, fastapi, postgresql16, redis7]
tags: [webhook, idempotency, payments, inbox, outbox, queue, postgres, skip-locked]
confidence: high
---
# Webhook receiving without loss or duplicate processing

## Answer
Verify the signature first, then write the event into a Postgres inbox table (unique constraint on the provider's event id, ON CONFLICT DO NOTHING) and return 2xx only after the commit; hand the business processing to a worker that runs asynchronously [E5][E6][E15].
The worker takes one row with `FOR UPDATE SKIP LOCKED` and processes it and marks it done in the same transaction; if the process dies, the transaction rolls back and the row is picked up again [E16][E17][E18].
External side effects such as email go through an outbox and are deduplicated by "business object" (not only by event id), because providers sometimes send two events with different ids for the same occurrence [E2].

## Approaches
| Approach | Who uses it (evidence) | Fits when | Known problems | Maturity |
|---|---|---|---|---|
| Synchronous in-request processing + event-id deduplication | dj-stripe ★1801 [E24] | Very low volume, fast processing, no external side effects | Check-then-create has a race [E25]; slow processing times out → provider resends [E5][E11]; email is outside the transaction | high (but cannot reach "exactly once") |
| **Postgres inbox table + SKIP LOCKED worker (self-built)** | PG docs state it is meant for queue tables [E16]; procrastinate uses the same SQL [E29] | Already on Postgres, low-to-medium volume | Long transactions bloat the table [E20]; a stuck worker holds its lock indefinitely → set a timeout [E19] | high |
| Postgres job library (Procrastinate) | procrastinate ★1471 [E29] | Many kinds of background jobs later on | After a worker is force-killed, jobs stay stuck "forever" unless a recovery job is configured separately [E26]; one more dependency | medium |
| Redis queue (Celery / RQ / arq) | Celery docs [E22] | Reliable Redis persistence already in place, and the tasks themselves are idempotent | Default RDB snapshots can lose a few minutes of data [E21]; when the visibility timeout expires the task runs again [E22]; the DB write and the enqueue are not in one transaction (dual write) | high (but unsuitable as the only reliable store) |
| FastAPI BackgroundTasks | — | Small jobs where losing one does not matter | Runs inside this process; on shutdown it only waits until the timeout [E23]; lost if force-killed (estimate) | — |
| Managed webhook gateway (Hookdeck, Svix ingest, etc.) | Not evaluated | You do not want to operate it yourself | Not researched → see Unknown | — |

## Recommendation
For this project (FastAPI + PG16, low-to-medium volume, payments): use a self-built **Postgres inbox + outbox**, do not use Redis as the reliable store, and do not introduce a job library yet.
- Fact: providers deliver duplicates [E1][E12], do not guarantee order [E3], require a fast 2xx and recommend an asynchronous queue [E5][E6][E11], and retry failures for days [E7].
- Fact: PG's `ON CONFLICT DO NOTHING` inserts only one row even under concurrency [E15]; locks are held until the end of the transaction [E17], and an abnormal connection drop also rolls back [E18]. So "process inside the transaction that holds the row lock" survives a process crash by design.
- Recommendation: handle out-of-order delivery by "re-fetching the provider's current state and copying it", not by the time in the event (Stripe says not to use `created` to determine order [E4], and the object in the payload may be outdated [E10]). For providers without a lookup API, compare per-object timestamps [E30].
- Recommendation: add a reconciliation job that backfills missed events through the provider's event list API [E8][E13].
- Not applicable: thousands of events per second, or processing that takes minutes → the transactions get too long and bloat the table [E20]; switch to "claim + lease" or a dedicated queue.

## Pitfalls and tests
- Same event delivered twice concurrently → only 1 inbox row, both requests return 200 [E15]
- Two different event ids for the same occurrence → only 1 email sent (deduplicate by business object id) [E2]
- Two partial refunds on one order → 2 emails sent (do not use `(order_id, type)` as the unique key)
- Refund event arrives before the payment-succeeded event → final order state is "refunded" [E3]
- `kill -9` the worker mid-processing → processed exactly once after restart, no half-updated order [E18]
- Worker stuck (sleeping inside the transaction) → after `idle_in_transaction_session_timeout` the row is picked up by another worker [E19]
- Database down on receipt → return 503, never 2xx [E5]
- Bad signature or timestamp older than 5 minutes → 400, not stored [E9]
- Email sent but crash before commit → resending with an idempotency key does not send twice (holds only if the email provider supports idempotency keys) [E28]

## Build notes
- Verify the signature against the raw body; the Stripe library's default timestamp tolerance is 5 minutes [E9], and every retry is re-signed, so it does not affect the 3-day retry window [E32]. A redirect (3xx) also counts as a failure [E31].
- Deduplication key per provider docs: Stripe uses the event id [E1], Adyen uses `eventCode` + `pspReference` [E12], Standard Webhooks uses `webhook-id` [E14].
- Response time: GitHub requires a 2xx within 10 seconds [E11]; aim to write one row and return (< 1 second).
- Retention: the Stripe events API can be queried for 30 days [E8], so keep the inbox for at least 30 days (suggest purging after 90 days).
- Keep slow work out of the worker's transaction; give the lookup API a 10-second timeout; set `idle_in_transaction_session_timeout` on the worker's database role [E19].
- The outbox relay can still send duplicates (the outbox pattern itself lists this as a drawback) [E27], so emails must carry an idempotency key; Resend keeps idempotency keys for 24 hours [E28].

## Evidence
### E1 · fact · 2026-12-06
Claim: Stripe recommends logging the event ids you have processed and skipping events that are already logged.
Source: https://docs.stripe.com/webhooks
Quote: "You can guard against duplicated event receipts by logging the event IDs you’ve processed, and then not processing already-logged events."

### E2 · fact · 2026-12-06
Claim: Stripe sometimes generates two different Event objects for the same occurrence (deduplicating by event id alone is not enough).
Source: https://docs.stripe.com/webhooks
Quote: "In some cases, two separate Event objects are generated and sent."

### E3 · fact · 2026-12-06
Claim: Stripe does not guarantee delivery order.
Source: https://docs.stripe.com/webhooks
Quote: "Stripe doesn’t guarantee the delivery of events in the order that they’re generated."

### E4 · fact · 2026-12-06
Claim: Stripe says not to use `created` to determine event order or whether an event has already been processed.
Source: https://docs.stripe.com/webhooks
Quote: "Don’t use created to determine event order or whether you’ve already processed an event."

### E5 · fact · 2026-12-06
Claim: Stripe requires returning 2xx before any complex logic.
Source: https://docs.stripe.com/webhooks
Quote: "Quickly returns a successful status code ( 2xx ) before any complex logic that might cause a timeout."

### E6 · fact · 2026-12-06
Claim: Stripe recommends processing events with an asynchronous queue.
Source: https://docs.stripe.com/webhooks
Quote: "Configure your handler to process incoming events with an asynchronous queue."

### E7 · fact · 2026-12-06
Claim: In live mode Stripe retries failed deliveries for up to 3 days, with exponential backoff.
Source: https://docs.stripe.com/webhooks
Quote: "Stripe attempts to deliver events to your destination for up to three days with an exponential back off in live mode."

### E8 · fact · 2026-12-06
Claim: Stripe events can be retrieved through the API for 30 days (the window for reconciliation backfill).
Source: https://docs.stripe.com/api/events
Quote: "You can access events through the Retrieve Event API for 30 days."

### E9 · fact · 2026-12-06
Claim: The Stripe libraries' default signature timestamp tolerance is 5 minutes.
Source: https://docs.stripe.com/webhooks
Quote: "Our libraries have a default tolerance of 5 minutes between the timestamp and the current time."

### E10 · fact · 2026-12-06
Claim: The object in an event may already be outdated by the time it is processed.
Source: https://docs.stripe.com/events/how-events-work
Quote: "The object in the event payload might be outdated by the time you process the event."

### E11 · fact · 2026-12-06
Claim: GitHub requires a 2xx response within 10 seconds.
Source: https://docs.github.com/en/webhooks/using-webhooks/best-practices-for-using-webhooks
Quote: "Your server should respond with a 2XX response within 10 seconds of receiving a webhook delivery."

### E12 · fact · 2026-12-06
Claim: Adyen duplicate events have the same `eventCode` and `pspReference`; other fields may differ.
Source: https://docs.adyen.com/development-resources/webhooks/handle-webhook-events
Quote: "These duplicate webhook events have the same values in the eventCode and pspReference fields, while the eventDate and other fields can be different."

### E13 · fact · 2026-12-06
Claim: Shopify recommends periodic reconciliation jobs as a safety net.
Source: https://shopify.dev/docs/apps/webhooks/best-practices
Quote: "For redundancy, use reconciliation jobs to periodically fetch data from Shopify so that your app stays consistent with Shopify's data."

### E14 · fact · 2026-12-06
Claim: Standard Webhooks spec: the webhook id serves as the idempotency key.
Source: https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md
Quote: "The ID is often used as an idempotency key, which lets a consumer ensure that they only process a specific event once, even if sent multiple times maliciously, in error, or due to networking issues."

### E15 · fact · 2026-12-06
Claim: Under PG16 Read Committed, ON CONFLICT DO NOTHING may skip the insert because of the outcome of another transaction (concurrent duplicates insert only one row).
Source: https://www.postgresql.org/docs/16/transaction-iso.html
Quote: "INSERT with an ON CONFLICT DO NOTHING clause may have insertion not proceed for a row due to the outcome of another transaction whose effects are not visible to the INSERT snapshot."

### E16 · fact · 2026-12-06
Claim: SKIP LOCKED is meant for multiple consumers reading a queue table.
Source: https://www.postgresql.org/docs/16/sql-select.html
Quote: "Skipping locked rows provides an inconsistent view of the data, so this is not suitable for general purpose work, but can be used to avoid lock contention with multiple consumers accessing a queue-like table."

### E17 · fact · 2026-12-06
Claim: A lock is normally held until the end of the transaction.
Source: https://www.postgresql.org/docs/16/explicit-locking.html
Quote: "Once acquired, a lock is normally held until the end of the transaction."

### E18 · fact · 2026-12-06
Claim: When a connection terminates, normally or abnormally, any open transaction is rolled back rather than committed.
Source: https://www.postgresql.org/docs/16/protocol-flow.html
Quote: "For either normal or abnormal termination, any open transaction is rolled back, not committed."

### E19 · fact · 2026-12-06
Claim: `idle_in_transaction_session_timeout` terminates sessions that stay idle inside a transaction for too long.
Source: https://www.postgresql.org/docs/16/runtime-config-client.html
Quote: "Terminate any session that has been idle (that is, waiting for a client query) within an open transaction for longer than the specified amount of time."

### E20 · fact · 2026-12-06
Claim: (PlanetScale blog) Long transactions pin the MVCC horizon, VACUUM cannot remove dead rows, and the queue table bloats.
Source: https://www.planetscale.com/blog/keeping-a-postgres-queue-healthy
Quote: "Dead tuples accumulate when VACUUM cannot clean them, and VACUUM cannot clean them when long-running or overlapping transactions pin the MVCC horizon."

### E21 · fact · 2026-12-06
Claim: With Redis RDB snapshots, an abnormal stop can lose the most recent few minutes of data (RDB snapshots are the default).
Source: https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/
Quote: "However you'll usually create an RDB snapshot every five minutes or more, so in case of Redis stopping working without a correct shutdown for any reason you should be prepared to lose the latest minutes of data."

### E22 · fact · 2026-12-06
Claim: Celery + Redis: a task that is not acknowledged within the visibility timeout is handed to another worker and executed again.
Source: https://docs.celeryq.dev/en/stable/getting-started/backends-and-brokers/redis.html
Quote: "If a task isn’t acknowledged within the Visibility Timeout the task will be redelivered to another worker and executed."

### E23 · fact · 2026-12-06
Claim: When Uvicorn shuts down, in-flight responses and tasks must finish within the configured timeouts.
Source: https://uvicorn.dev/server-behavior/
Quote: "During a shutdown period Uvicorn will ensure that responses and tasks must still complete within the configured timeout periods."

### E24 · code · 2026-12-06
Claim: dj-stripe processes events synchronously inside the request; its deduplication is "check whether the Event exists, then create it".
Source: https://github.com/dj-stripe/dj-stripe/blob/2c9985f15619223ffd69166b1ad1c1f1e1792642/djstripe/models/core.py#L1623-L1635
Quote: "if qs.exists():"

### E25 · user report · 2026-12-06
Claim: dj-stripe user report: get-or-create is not atomic (race condition).
Source: https://github.com/dj-stripe/dj-stripe/issues/429
Quote: "_get_or_create_from_stripe_object is not atomic"

### E26 · fact · 2026-12-06
Claim: Procrastinate: after a worker is force-killed, stalled jobs stay in the queue forever unless handled.
Source: https://procrastinate.readthedocs.io/en/main/howto/production/retry_stalled_jobs.html
Quote: "And, if no specific action is taken, these stalled jobs will remain in the queue forever, and their execution will never resume."

### E27 · fact · 2026-12-06
Claim: The transactional outbox pattern itself states that the message relay may publish a message more than once.
Source: https://microservices.io/patterns/data/transactional-outbox.html
Quote: "The Message relay might publish a message more than once."

### E28 · vendor claim · 2026-12-06
Claim: Resend checks whether an email with the same idempotency key was already sent in the last 24 hours.
Source: https://resend.com/docs/dashboard/emails/idempotency-keys
Quote: "Resend checks whether an email with the same idempotency key has already been sent in the last 24 hours"

### E29 · code · 2026-12-06
Claim: procrastinate's SQL for fetching jobs uses FOR UPDATE SKIP LOCKED.
Source: https://github.com/procrastinate-org/procrastinate/blob/de0a2c0d270a0005d03161094267216fb41600fd/procrastinate/sql/schema.sql#L221-L284
Quote: "FOR UPDATE OF jobs SKIP LOCKED"

### E30 · fact · 2026-12-06
Claim: Adyen recommends using the timestamp to determine the order of events.
Source: https://docs.adyen.com/development-resources/webhooks/handle-webhook-events
Quote: "To ensure you are processing events in the correct chronological order, always check the timestamp."

### E31 · fact · 2026-12-06
Claim: Stripe counts redirect responses as delivery failures.
Source: https://docs.stripe.com/webhooks
Quote: "We consider redirect responses to webhook requests as failures."

### E32 · fact · 2026-12-06
Claim: Stripe regenerates the timestamp and signature on every send.
Source: https://docs.stripe.com/webhooks
Quote: "Stripe generates the timestamp and signature each time we send an event to your endpoint."

## Unknown
- Managed webhook gateways (Hookdeck, Svix ingest) were not evaluated.
- Whether Postmark / SendGrid / SES support idempotency keys (besides Resend): not found.
- After how many days a provider automatically disables an endpoint that keeps failing: the Stripe page does not say.
- Adyen retry duration, Shopify timeout and retry count: not found.
- The original text for "Redis AOF is off by default" was not quoted; the Uvicorn graceful-shutdown default was not found.
- Public post-mortems of webhooks lost during a deploy: not found.
- Performance: no measured numbers; "low-to-medium volume" means up to a few dozen events per second (estimate).

## History
- 2026-12-06 · created (standard depth, run folder runs/2026-12-06-webhook-receive/)
