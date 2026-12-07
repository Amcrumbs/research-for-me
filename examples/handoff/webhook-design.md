# AcmeShop: webhook receiving design (no loss, no duplicates)

_Hand-off produced by research-for-me for a fictional test project, AcmeShop (FastAPI + Postgres + Redis). Evidence [E#] refers to the KB entry [../kb/topics/webhooks/receive-no-loss-no-duplicates.md](../kb/topics/webhooks/receive-no-loss-no-duplicates.md)._

Research date: 2026-12-06. The evidence (verbatim quotes + links) is in the knowledge-base entry [../kb/topics/webhooks/receive-no-loss-no-duplicates.md](../kb/topics/webhooks/receive-no-loss-no-duplicates.md). The [E#] references below are the numbers in that file.

## 1. Recommendation

**Receive the event → verify the signature → write it to Postgres → commit → return 200. The real processing is handed to a background worker.**

- Receiving: store events in an `inbox` table with a unique constraint on the provider's event id, written with `INSERT … ON CONFLICT DO NOTHING`. A duplicate delivery leaves only one row [E1][E15].
- Processing: the worker takes one row with `SELECT … FOR UPDATE SKIP LOCKED`, updates the order and marks the row "done" in the **same transaction**. If the process dies, the transaction rolls back automatically and the row is picked up again later [E16][E17][E18].
- Email: do not send it directly inside the processing transaction. First write a row to `email_outbox` in the same transaction; a sender then sends it. Emails are deduplicated by **business object** (e.g. the refund id), not only by event id [E2].
- Out-of-order delivery: ignore the order in which events arrive. At processing time, re-fetch the provider's **current state** and write that to the order [E3][E4][E10].
- Safety net: run a reconciliation job every hour that uses the provider's "list events" API to backfill missed events into the inbox [E8][E13].

Why this approach:

- The docs of the major providers (Stripe, Adyen, GitHub, Shopify) all say that events may be delivered more than once, that order is not guaranteed, that you should return 2xx quickly, and that you should process asynchronously [E1][E3][E5][E6][E11][E12].
- We already use Postgres. Its unique constraints, row locks and "roll back when the connection drops" behavior give exactly "no loss, no duplicates". No new dependency is needed.

### Why not the other options

| Option | Why not |
|---|---|
| Keep synchronous processing, only add deduplication | Slow processing times out, and the provider resends [E5][E11]. "Check whether it exists, then create it" has a concurrency problem [E25]. Emails can still be duplicated. |
| Redis queue (Celery / RQ / arq) | Redis persists by snapshot by default, so a crash can lose a few minutes of data [E21]. When the visibility timeout expires, the task is executed again [E22]. Writing to the database and writing to Redis are not in one transaction. Redis can stay as a cache, but it should not be on the critical path for "no lost events". |
| FastAPI BackgroundTasks | Tasks run inside the web process. On shutdown it only waits until the timeout [E23], and a force-killed process loses them. |
| Procrastinate (Postgres job library) | Usable, but we have only one kind of job today, so writing our own worker loop is enough. Also, after its worker is force-killed, jobs stay stuck until recovery is configured separately [E26]. Reconsider when there are more kinds of background jobs. |
| Managed gateway (Hookdeck, etc.) | Not evaluated this time (see section 7). |

**When this approach is not suitable:** thousands of events per second, or each event takes a long time to process. Transactions held open that long bloat the table [E20]; at that point switch to "claim + lease" or a dedicated queue.

## 2. Requirement → how it is met → evidence or test

| Requirement | How it is met | Evidence / test |
|---|---|---|
| An event that was answered with 2xx is not lost | Commit first, then return 2xx. On a database error return 503, and the provider retries | [E5][E7]; test T7 |
| No loss during a deploy | If the request is killed, no 2xx was sent, so the provider resends. If the worker is killed, the transaction rolls back and the event is processed again | [E18][E23]; test T5 |
| A duplicate delivery is processed only once | Unique constraint + `ON CONFLICT DO NOTHING` | [E15]; test T1 |
| Two different event ids for the same occurrence still send only one email | Emails are deduplicated by "template + business object id" | [E2]; test T2 |
| Out-of-order delivery still ends in the correct state | Re-fetch the current state and copy it; lock the order row, so only one event per order is processed at a time | [E3][E10]; test T4 |
| No loss even after the provider stops retrying | The reconciliation job backfills | [E8][E13]; test T10 |

## 3. Tables (DDL)

```sql
CREATE TABLE webhook_inbox (
  id              bigserial   PRIMARY KEY,
  provider        text        NOT NULL,          -- 'stripe', etc.; with multiple accounts, can be written as 'stripe:acct_x'
  event_id        text        NOT NULL,          -- the provider's event id (Adyen: eventCode:pspReference) [E12]
  event_type      text        NOT NULL,
  payload         jsonb       NOT NULL,          -- JSON after the signature check passed
  received_at     timestamptz NOT NULL DEFAULT now(),
  status          text        NOT NULL DEFAULT 'pending'
                  CHECK (status IN ('pending', 'done', 'dead')),
  attempts        int         NOT NULL DEFAULT 0,
  next_attempt_at timestamptz NOT NULL DEFAULT now(),
  last_error      text,
  processed_at    timestamptz,
  UNIQUE (provider, event_id)
);
CREATE INDEX webhook_inbox_todo ON webhook_inbox (next_attempt_at) WHERE status = 'pending';

CREATE TABLE email_outbox (
  id              bigserial   PRIMARY KEY,
  dedupe_key      text        NOT NULL UNIQUE,   -- 'template:business object id', e.g. 'refund_succeeded:re_123'
  inbox_id        bigint      NOT NULL REFERENCES webhook_inbox(id),
  template        text        NOT NULL,
  to_address      text        NOT NULL,
  params          jsonb       NOT NULL,
  status          text        NOT NULL DEFAULT 'pending'
                  CHECK (status IN ('pending', 'sent', 'dead')),
  attempts        int         NOT NULL DEFAULT 0,
  next_attempt_at timestamptz NOT NULL DEFAULT now(),
  last_error      text,
  sent_at         timestamptz
);
CREATE INDEX email_outbox_todo ON email_outbox (next_attempt_at) WHERE status = 'pending';
```

**Why `dedupe_key` uses the business object id:**

- It cannot be the event id alone: Stripe sometimes sends two events with different ids for the same occurrence [E2].
- It cannot be `order id + type` either: then the second partial refund on an order would never send its email.
- So use the payment id / refund id / dispute id.

## 4. Flow

**Receiving endpoint**: `POST /webhooks/{provider}`

1. Read the raw body (`await request.body()`) and limit its size to 1 MB at the reverse proxy (an estimate; payment events are usually only a few KB). Over the limit → return 413.
2. Verify the signature against the raw body, with a 5-minute timestamp tolerance (the Stripe library's default) [E9]. Every retry carries a new signature, so a 5-minute tolerance does not affect the 3-day retries [E32]. Bad signature → return 400 and do not store the event.
3. `INSERT … ON CONFLICT (provider, event_id) DO NOTHING`, then commit. Return 200 for duplicate events too.
4. On a database error or timeout (set `statement_timeout = 5s` on the web connection), return 503. **Never return 2xx before the commit.** Also do not return 3xx; a redirect counts as a failure too [E31].
5. Aim to respond within 1 second. The limit for GitHub and Adyen is 10 seconds [E11].

**Processing worker**: a separate process, for example `python -m acmeshop.worker`.

```
loop:
  BEGIN
  SELECT * FROM webhook_inbox
   WHERE status = 'pending' AND next_attempt_at <= now()
   ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED
  nothing fetched → COMMIT, sleep 1 second, continue
  SAVEPOINT s
  try:
      obj = re-fetch the provider's current object (HTTP timeout 10 seconds)
      SELECT … FROM orders WHERE id = … FOR UPDATE      -- one event per order at a time
      update the order status from obj
      INSERT INTO email_outbox … ON CONFLICT (dedupe_key) DO NOTHING
      UPDATE webhook_inbox SET status = 'done', processed_at = now()
  except:
      ROLLBACK TO s
      UPDATE webhook_inbox SET attempts = attempts + 1, last_error = …,
             next_attempt_at = now() + least(30s * 2^attempts, 1h),
             status = CASE WHEN attempts + 1 >= 20 THEN 'dead' ELSE 'pending' END
  COMMIT
```

- **Backoff:** the wait is `min(30 seconds × 2^attempts, 1 hour)`. After 20 failures the row is marked `dead`, about 13 hours from start to finish. Reasoning: temporary failures (a provider API or database blip) clear up within minutes; a real bug needs a human to fix it, so it must raise an alert. After the fix, run `UPDATE … SET status='pending', attempts=0` to requeue.
- **Stuck protection:** set `idle_in_transaction_session_timeout = '60s'` on the worker's database role [E19]. If the worker hangs for more than 60 seconds, the session is terminated, the transaction rolls back, and another worker picks up the row [E18]. 60 seconds is longer than the 10-second HTTP timeout, so normal processing is not killed by mistake.
- **Shutdown:** on SIGTERM, finish the current row, then exit. `kill -9` is also fine, because the transaction rolls back.
- **Providers without a "re-fetch" API:** record the provider object's timestamp or version on the order, and ignore older updates [E30]. Note that for Stripe you should not use the `created` field [E4].

**Email sender**: the same kind of loop as the worker, reading `email_outbox`.

- When calling the email API, use `dedupe_key` as the idempotency key, with a 10-second HTTP timeout. On success, mark the row `sent` in the same transaction.
- Risk: the email is sent but the process crashes before the commit, so the next round sends it again. The outbox pattern itself has this drawback [E27].
  - If the email provider supports idempotency keys (for example Resend: the same key sends only once within 24 hours [E28]), the problem goes away.
  - If it does not, an extra email is sent only when the crash happens at exactly that moment, which is unlikely.

**Reconciliation job**: once an hour (an estimate; provider retries already cover most cases, so reconciliation is only a safety net).

- List the provider's events from the last 3 days and backfill them into the inbox with the same `INSERT … ON CONFLICT DO NOTHING`.
- If new rows were added, log a warning: it means a webhook was lost.
- Stripe's events API can be queried for 30 days [E8]; if the reconciliation job has been down for a long time, a longer time window can be passed manually.

**Cleanup**: every day, delete `done` / `sent` rows older than 90 days. Keep at least 30 days, because the provider can resend events for up to 30 days [E8].

**Uvicorn**: set `--timeout-graceful-shutdown 15` [E23], and make the deploy platform's shutdown wait longer than 15 seconds. This only makes deploys smoother; even if it is set wrong, no event is lost, because the 2xx is sent only after the commit.

## 5. What to build first (PR order)

| PR | Content | Fixes | Tests |
|---|---|---|---|
| 1 | `webhook_inbox` table; endpoint changed to "verify signature → write → 200"; the worker loop calls the **existing** processing code (with a row lock on the order) | Lost events, duplicate event processing | T1 T5 T6 T7 T8 T9 T11 |
| 2 | `email_outbox` table + sender; the processing code no longer sends email directly | Duplicate emails | T2 T3 T12 |
| 3 | Re-fetch the current state before writing the order | Out-of-order delivery | T4 |
| 4 | Reconciliation job, cleanup job, monitoring and alerts | Safety net for when the provider stops retrying | T10 |

## 6. Tests to prepare

| # | Input | Expected |
|---|---|---|
| T1 | The same event delivered **concurrently** twice | Only 1 inbox row, both requests return 200, only 1 email is sent |
| T2 | The same refund, with two different event ids | Only 1 email is sent |
| T3 | Two partial refunds on one order (re_1, re_2) | 2 emails are sent |
| T4 | "Refunded" arrives first, then "payment succeeded" | The final order state is "refunded" |
| T5 | `kill -9` the worker halfway through processing | After restart it is processed exactly once; the order is not left half-updated |
| T6 | The handler hangs (sleep 120 seconds) | After 60 seconds another worker processes the row |
| T7 | Database unavailable on receipt | Return 503, not 2xx |
| T8 | Bad signature / timestamp older than 5 minutes | Return 400, nothing stored |
| T9 | The handler keeps raising errors | After 20 attempts the row becomes `dead` and an alert fires |
| T10 | Delete one delivered event, then run reconciliation | The event is backfilled and processed, and a warning is logged |
| T11 | Body larger than 1 MB | Return 413 |
| T12 | Crash after the email API succeeds but before the commit | With an idempotency key only 1 email is received. If the email provider does not support idempotency keys, this test does not hold and must be written down as a known risk |

**Production monitoring (alerts):**

- The oldest `pending` inbox row is older than 10 minutes. This catches a dead worker, or an event that crashes the worker every time (attempts do not increase on a crash).
- Any `dead` row appears.
- `email_outbox` rows stay `pending` for more than 10 minutes.
- The endpoint's 5xx rate.
- The reconciliation job backfilled events.

## 7. Open risks and questions (need your confirmation)

1. **Which provider is it?** All of the following affect the dedup key and the reconciliation implementation:
   - Which field is the event id?
   - Can the current state of an object be re-fetched?
   - Is there a "list events" API?
2. **Does the email provider support idempotency keys?** Resend is confirmed; Postmark, SendGrid and SES were not found.
3. **How should emails be sent when events arrive out of order?** For example, "refund" has already been processed and then the "payment succeeded" event arrives: should the "payment succeeded" email still be sent? The default suggestion is to send it, because it did happen.
4. **The real reason events are lost today is still unknown**; the repo has no old code. Possible reasons:
   - replying 2xx before processing;
   - still replying 2xx after an error;
   - the endpoint was disabled by the provider.

   Look at the old code and the provider dashboard's delivery log. The new design avoids the first two; the third relies on the reconciliation job.
5. Managed webhook gateways (Hookdeck, Svix) were not evaluated this time. If you do not want to operate the worker yourself, they can be researched later.
6. There are no measured performance numbers. "Low-to-medium volume" is my estimate (up to a few dozen events per second).
