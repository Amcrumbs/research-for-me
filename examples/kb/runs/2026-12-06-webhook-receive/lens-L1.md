# Lens L1 (official) + L4 (recency) — webhook receive, run 2026-12-06

### L1 official

### E1 · fact · 2026-12-06
Claim: (doc, Stripe docs, current) Stripe says the same event can arrive more than once.
Source: https://docs.stripe.com/webhooks
Quote: "Webhook endpoints might occasionally receive the same event more than once."

### E2 · fact · 2026-12-06
Claim: (doc, Stripe docs, current) Stripe's recommended dedupe is to log processed event IDs.
Source: https://docs.stripe.com/webhooks
Quote: "You can guard against duplicated event receipts by logging the event IDs you’ve processed, and then not processing already-logged events."

### E3 · fact · 2026-12-06
Claim: (doc, Stripe docs, current) Stripe does not guarantee event order.
Source: https://docs.stripe.com/webhooks
Quote: "Stripe doesn’t guarantee the delivery of events in the order that they’re generated."

### E4 · fact · 2026-12-06
Claim: (doc, Stripe docs, current) Stripe says not to use the `created` time for ordering or for "already processed" checks.
Source: https://docs.stripe.com/webhooks
Quote: "Don’t use created to determine event order or whether you’ve already processed an event."

### E5 · fact · 2026-12-06
Claim: (doc, Stripe docs, current) Stripe requires a quick 2xx before complex logic.
Source: https://docs.stripe.com/webhooks
Quote: "Quickly returns a successful status code ( 2xx ) before any complex logic that might cause a timeout."

### E6 · fact · 2026-12-06
Claim: (doc, Stripe docs, current) Stripe recommends an asynchronous queue and warns about synchronous processing.
Source: https://docs.stripe.com/webhooks
Quote: "Configure your handler to process incoming events with an asynchronous queue."

### E7 · fact · 2026-12-06
Claim: (doc, Stripe docs, current) Stripe gives the reason for a queue: smoothing spikes.
Source: https://docs.stripe.com/webhooks
Quote: "Asynchronous queues allow you to process the concurrent events at a rate your system can support."

### E8 · fact · 2026-12-06
Claim: (doc, Stripe docs, current) Stripe retries live-mode events for up to three days with exponential back off.
Source: https://docs.stripe.com/webhooks
Quote: "Stripe attempts to deliver events to your destination for up to three days with an exponential back off in live mode."

### E9 · fact · 2026-12-06
Claim: (doc, Stripe docs, current) The Stripe CLI can resend an event for up to 30 days after creation (the Dashboard Resend button: 15 days).
Source: https://docs.stripe.com/webhooks
Quote: "This works for up to 30 days after the event creation."

### E10 · fact · 2026-12-06
Claim: (doc, Stripe API reference, current) Stripe keeps events retrievable through the API for 30 days; this is the window for re-fetching after an outage.
Source: https://docs.stripe.com/api/events
Quote: "You can access events through the Retrieve Event API for 30 days."

### E11 · fact · 2026-12-06
Claim: (doc, Stripe docs, current) Stripe's libraries reject signatures with a timestamp more than 5 minutes old by default.
Source: https://docs.stripe.com/webhooks
Quote: "Our libraries have a default tolerance of 5 minutes between the timestamp and the current time."

### E12 · fact · 2026-12-06
Claim: (doc, Stripe docs, current) Each retry gets a fresh timestamp and signature, so a 5-minute tolerance does not break 3-day retries.
Source: https://docs.stripe.com/webhooks
Quote: "Stripe generates the timestamp and signature each time we send an event to your endpoint."

### E13 · fact · 2026-12-06
Claim: (doc, Stripe docs, current) Processing an event by hand does not stop Stripe's retries; only a 2xx delivery response does.
Source: https://docs.stripe.com/events/manage-webhook-endpoints
Quote: "Stripe still considers manually processed events as undelivered and continues its automatic retry schedule."

### E14 · fact · 2026-12-06
Claim: (doc, GitHub docs, current) GitHub requires a 2xx within 10 seconds.
Source: https://docs.github.com/en/webhooks/using-webhooks/best-practices-for-using-webhooks
Quote: "Your server should respond with a 2XX response within 10 seconds of receiving a webhook delivery."

### E15 · fact · 2026-12-06
Claim: (doc, GitHub docs, current) GitHub suggests a queue to respond in time.
Source: https://docs.github.com/en/webhooks/using-webhooks/best-practices-for-using-webhooks
Quote: "In order to respond in a timely manner, you may want to set up a queue to process webhook payloads asynchronously."

### E16 · fact · 2026-12-06
Claim: (doc, GitHub docs, current) GitHub does not auto-retry; the receiver must redeliver missed deliveries after downtime.
Source: https://docs.github.com/en/webhooks/using-webhooks/best-practices-for-using-webhooks
Quote: "If your server goes down, you should redeliver missed webhooks once your server is back up."

### E17 · fact · 2026-12-06
Claim: (doc, GitHub docs, current) A GitHub redelivery keeps the original delivery ID, so it can be the dedupe key.
Source: https://docs.github.com/en/webhooks/using-webhooks/best-practices-for-using-webhooks
Quote: "the X-GitHub-Delivery header will be the same as in the original delivery"

### E18 · fact · 2026-12-06
Claim: (doc, Adyen docs, current) Adyen says duplicates happen and the system must handle them.
Source: https://docs.adyen.com/development-resources/webhooks/handle-webhook-events
Quote: "In some cases it is possible that you receive the same webhook event twice, so make sure that your system is able to deal with duplicates."

### E19 · fact · 2026-12-06
Claim: (doc, Adyen docs, current) Adyen duplicates share eventCode and pspReference (a natural dedupe key); other fields can differ.
Source: https://docs.adyen.com/development-resources/webhooks/handle-webhook-events
Quote: "These duplicate webhook events have the same values in the eventCode and pspReference fields, while the eventDate and other fields can be different."

### E20 · fact · 2026-12-06
Claim: (doc, Adyen docs, current) Adyen expects a response within 10 seconds, else it marks the webhook Failing and queues a retry.
Source: https://docs.adyen.com/development-resources/webhooks/handle-webhook-events
Quote: "If Adyen does not receive this response within 10 seconds, for example because your server is down, we mark the webhook as Failing and put it in a retry queue ."

### E21 · fact · 2026-12-06
Claim: (doc, Adyen docs, current) Adyen does not promise order; use the timestamp (and sequenceNumber where present).
Source: https://docs.adyen.com/development-resources/webhooks/handle-webhook-events
Quote: "To ensure you are processing events in the correct chronological order, always check the timestamp."

### E22 · fact · 2026-12-06
Claim: (doc, Shopify docs, current) Shopify names X-Shopify-Webhook-Id as the per-delivery dedupe key.
Source: https://shopify.dev/docs/apps/build/webhooks/ignore-duplicates
Quote: "Use X-Shopify-Webhook-Id to deduplicate individual deliveries."

### E23 · fact · 2026-12-06
Claim: (doc, Shopify docs, current) X-Shopify-Event-Id is shared across several deliveries of one action, so it is not a per-delivery key.
Source: https://shopify.dev/docs/apps/build/webhooks/ignore-duplicates
Quote: "Each has a different X-Shopify-Webhook-Id but shares the same X-Shopify-Event-Id ."

### E24 · fact · 2026-12-06
Claim: (doc, Shopify docs, current) Shopify says do not depend on webhooks alone and run periodic reconciliation jobs.
Source: https://shopify.dev/docs/apps/webhooks/best-practices
Quote: "For redundancy, use reconciliation jobs to periodically fetch data from Shopify so that your app stays consistent with Shopify's data."

### E25 · fact · 2026-12-06
Claim: (doc, Shopify docs, current) Shopify recommends ordering by timestamp, not by arrival.
Source: https://shopify.dev/docs/apps/webhooks/best-practices
Quote: "Shopify recommends using timestamps provided in the header ( X-Shopify-Triggered-At ) or in the payload itself ( updated_at ) to organize webhooks."

### E26 · fact · 2026-12-06
Claim: (spec, Standard Webhooks, main branch) The webhook ID is meant as the idempotency key.
Source: https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md
Quote: "The ID is often used as an idempotency key, which lets a consumer ensure that they only process a specific event once, even if sent multiple times maliciously, in error, or due to networking issues."

### E27 · fact · 2026-12-06
Claim: (spec, Standard Webhooks, main branch) The spec recommends a 15 to 30 second request timeout.
Source: https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md
Quote: "A recommended request timeout value for webhooks is somewhere between 15 and 30s."

### E28 · fact · 2026-12-06
Claim: (spec, Standard Webhooks, main branch) The spec recommends multi-day retries with exponential backoff.
Source: https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md
Quote: "It's recommended to retry delivery following a retry schedule spanning multiple days, with an exponential backoff."

### E29 · fact · 2026-12-06
Claim: (spec, Standard Webhooks, main branch) Consumers must check the timestamp is within a tolerance (no number is given).
Source: https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md
Quote: "Make sure to verify the `webhook-timestamp` header has a timestamp that is within some allowable tolerance of the current timestamp to prevent replay attacks."

### E30 · fact · 2026-12-06
Claim: (doc, PostgreSQL 16 docs) ON CONFLICT DO NOTHING skips the row instead of failing.
Source: https://www.postgresql.org/docs/16/sql-insert.html
Quote: "ON CONFLICT DO NOTHING simply avoids inserting a row as its alternative action."

### E31 · fact · 2026-12-06
Claim: (doc, PostgreSQL 16 docs) Under Read Committed, DO NOTHING can skip a row because of another transaction's outcome that the INSERT snapshot cannot see.
Source: https://www.postgresql.org/docs/16/transaction-iso.html
Quote: "INSERT with an ON CONFLICT DO NOTHING clause may have insertion not proceed for a row due to the outcome of another transaction whose effects are not visible to the INSERT snapshot."

### E32 · fact · 2026-12-06
Claim: (doc, PostgreSQL 16 docs) SKIP LOCKED is documented for queue-like tables with several consumers, not for general use.
Source: https://www.postgresql.org/docs/16/sql-select.html
Quote: "Skipping locked rows provides an inconsistent view of the data, so this is not suitable for general purpose work, but can be used to avoid lock contention with multiple consumers accessing a queue-like table."

### E33 · fact · 2026-12-06
Claim: (doc, Redis docs, latest) By default Redis uses RDB snapshots.
Source: https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/
Quote: "By default Redis saves snapshots of the dataset on disk, in a binary file called dump.rdb ."

### E34 · fact · 2026-12-06
Claim: (doc, Redis docs, latest) RDB snapshots can lose the latest minutes of data after a crash.
Source: https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/
Quote: "However you'll usually create an RDB snapshot every five minutes or more, so in case of Redis stopping working without a correct shutdown for any reason you should be prepared to lose the latest minutes of data."

### E35 · fact · 2026-12-06
Claim: (doc, Redis docs, latest) AOF with everysec can lose about one second of writes.
Source: https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/
Quote: "fsync is performed using a background thread and the main thread will try hard to perform writes when no fsync is in progress, so you can only lose one second worth of writes."

### E36 · fact · 2026-12-06
Claim: (doc, FastAPI docs, current) FastAPI says to use bigger tools like Celery for heavy background work that need not run in the same process.
Source: https://fastapi.tiangolo.com/tutorial/background-tasks/
Quote: "If you need to perform heavy background computation and you don't necessarily need it to be run by the same process (for example, you don't need to share memory, variables, etc), you might benefit from using other bigger tools like Celery ."

### E37 · fact · 2026-12-06
Claim: (doc, Uvicorn docs, current) Uvicorn's graceful-shutdown wait is set in seconds with this option.
Source: https://uvicorn.dev/settings/
Quote: "--timeout-graceful-shutdown <int> - Maximum number of seconds to wait for graceful shutdown."

### E38 · fact · 2026-12-06
Claim: (doc, Uvicorn docs, current) During shutdown Uvicorn lets in-flight responses and tasks finish only within the configured timeout.
Source: https://uvicorn.dev/server-behavior/
Quote: "During a shutdown period Uvicorn will ensure that responses and tasks must still complete within the configured timeout periods."

## L4 recency

### E39 · fact · 2026-12-06
Claim: (doc, Stripe docs, current) Stripe's webhook page now marks the thin payload format as the recommended choice when creating an event destination.
Source: https://docs.stripe.com/webhooks
Quote: "Choose the payload format: Thin (recommended) or Snapshot ."

### E40 · fact · 2026-12-06
Claim: (doc, Stripe docs, current) Stripe advises thin event handlers for new integrations.
Source: https://docs.stripe.com/webhooks
Quote: "For most integrations, use the thin event handler for new integrations."

### E41 · fact · 2026-12-06
Claim: (changelog, Stripe, 2024-09-30) Thin events were introduced in the v2 API; their payloads carry no API-versioned data.
Source: https://docs.stripe.com/changelog/acacia/2024-09-30/api-v2-thin-events
Quote: "Thin events have a more granular permissions model and their payloads contain no API-versioned data."

### E42 · fact · 2026-12-06
Claim: (doc, Stripe docs, current) Stripe says an event payload object may be stale when processed, so fetch the latest object or the full event.
Source: https://docs.stripe.com/events/how-events-work
Quote: "The object in the event payload might be outdated by the time you process the event."

### E43 · fact · 2026-12-06
Claim: (spec, Standard Webhooks, main branch) The spec was revised after earlier drafts: the earlier asymmetric v1a signing was replaced.
Source: https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md
Quote: "Earlier versions of this specification defined `v1a`, which signed the content itself (without an endpoint ID) and required a unique key pair per endpoint."

## Not covered / gaps
- Adyen: retry schedule and how long retries last; the page https://docs.adyen.com/development-resources/webhooks/best-practices returned HTTP 404 to the fetcher, so only the handle-webhook-events page is quoted.
- Shopify: response timeout and retry count/duration (the "retries" word search found no sentence on the best-practices page).
- Redis: the page quotes here do not state that AOF is off by default (only the RDB default in E33, and "fsync every second" as the AOF policy); redis.conf `appendonly no` is not quoted.
- Standard Webhooks: formal status (draft/stable) is not stated in a quote; the page shows a "Version: 1.0.0" line only in a fetch summary, not verified.
- Stripe: no 2024-2026 change to event ordering or retry rules found; the current page still says order is not guaranteed (E3).
- Uvicorn: https://www.uvicorn.org/settings/ failed with an SSL error; https://uvicorn.dev/ pages were used. The default value of the graceful-shutdown timeout was not found.
- Postgres: the sql-insert page itself has no concurrency sentence for DO NOTHING; E31 comes from the transaction-isolation chapter.
