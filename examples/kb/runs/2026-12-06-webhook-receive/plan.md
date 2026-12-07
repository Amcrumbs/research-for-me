# Plan — webhook receiving: no loss, no duplicates

## Options (all four classes required)
| # | Class | Option | Assumption (to verify) |
|---|---|---|---|
| O1 | reuse repo | Keep synchronous processing; only add a unique constraint on event_id for deduplication | If the request is killed during a deploy, it can die midway, either before or after the 2xx; emails can still be duplicated |
| O2 | platform built-in | Postgres "inbox" table: verify signature → INSERT … ON CONFLICT (event_id) DO NOTHING → commit → reply 2xx; the worker takes rows with FOR UPDATE SKIP LOCKED | Industry mainstream (the Stripe / Adyen / GitHub docs all recommend "store first, process later, fast 2xx") |
| O3 | library/service | (a) Procrastinate (Postgres queue library) (b) Celery/RQ/arq on Redis (c) managed webhook gateway (Hookdeck/Svix ingest) | Redis default persistence is weak → lost tasks; Celery+Redis visibility timeout → duplicate execution |
| O4 | build | Self-built inbox table + worker loop + an idempotency key for every side effect (email outbox) | Same as O2; the cost is operating the worker |
| — | counter-example | FastAPI BackgroundTasks | In-process, not durable → lost on restart |

## Concern matrix (component × concern)
Components: P1 receive + verify signature → P2 persist + deduplicate → P3 reply 2xx → P4 take task / process → P5 side effects (update order, send email) → P6 out-of-order delivery → P7 reconciliation backfill → P8 deploy / shutdown

| Component | correctness | limits | security / hostile input | hidden network | perf | licence | ops | testing |
|---|---|---|---|---|---|---|---|---|
| P1 signature check | verify on the raw body | timestamp tolerance | replay attacks, oversized body | — | — | — | key rotation | bad / expired signature |
| P2 deduplication | unique constraint vs. Redis SETNX | how long to keep dedup records (≥ the 3-day retry window) | forged event_id (write only after signature verification) | — | single-row insert | — | table growth, cleanup | concurrent same id |
| P3 2xx | reply only after commit | provider timeout (Stripe? GitHub 10s) | — | — | — | — | — | slow DB |
| P4 worker | SKIP LOCKED / lease / re-pick after crash | at-least-once | poison message | — | throughput | library licence | monitor backlog | kill -9 midway |
| P5 side effects | order update in the same transaction as the "processed" mark; email outbox + unique key | email provider idempotency key? | — | email API | — | — | — | duplicate delivery → 1 email |
| P6 out-of-order | by object state / timestamp; or re-fetch from the API | does the provider guarantee order | — | re-fetch API | — | — | — | refunded before succeeded |
| P7 reconciliation | backfill from the event list API | list retention (Stripe 30 days?) | — | yes | — | — | scheduled job | simulate a lost event |
| P8 shutdown | graceful shutdown | uvicorn timeout | — | — | — | — | deploy process | events arriving during a deploy |

Each cell is finally marked covered [E#] or unknown (see the entry's Unknown section).

## Search rows (question × lens)
| Q | Lens | Queries / pages |
|---|---|---|
| Provider official advice: duplicates, out-of-order, fast 2xx, asynchronous queue | L1 | docs.stripe.com/webhooks (handle duplicate events, event ordering, quickly return 2xx, asynchronous queue); Adyen webhooks best practices; GitHub "best practices for using webhooks" (10s, X-GitHub-Delivery); Shopify "ignore duplicate webhooks" (X-Shopify-Event-Id); standardwebhooks.com spec (webhook-id) |
| Postgres deduplication + queue primitives | L1 | postgresql.org/docs/16 sql-insert ON CONFLICT; sql-select SKIP LOCKED |
| Durability of Redis as a queue / dedup store | L1 | redis.io persistence (RDB default, AOF everysec) |
| FastAPI BackgroundTasks limits; uvicorn graceful shutdown | L1 | fastapi.tiangolo.com/tutorial/background-tasks; uvicorn settings timeout-graceful-shutdown |
| Recent changes | L4 | Stripe thin events / event destinations (2024–2025); Standard Webhooks; procrastinate releases; Stripe events list retention |
| How mature projects do it | L2 | dj-stripe djstripe/models/webhooks.py (WebhookEventTrigger, Event.id unique); saleor stripe webhooks; procrastinate SQL (SKIP LOCKED, queueing_lock); brandur.org (transactionally staged job drains, idempotency keys in Postgres) |
| Failure cases | L3 | Celery Redis visibility_timeout duplicate execution; "webhook duplicate emails"; dual-write / outbox pitfalls; "SKIP LOCKED queue pitfalls" (long transactions, bloat); dj-stripe#429 concurrency race; n8n#23893 |

## Results log
- gh search results: gh-results.md (code search mostly returned small projects, low signal; used dj-stripe / procrastinate instead; saleor not looked at).
- lens-L1.md: 43 entries, check 43/43 found (the checker only reads up to the first `##`, so a copy with `###` headings was checked).
- lens-L2.md: 18 entries, check 18/18 found (same).

## Gap-filling round (main agent, 2026-12-06)
The riskiest part = what happens to the row locks and transactions when the worker crashes or hangs in the recommended design, plus external side effects such as email. Added:
- PG 16 docs: locks are held until the end of the transaction; normal and abnormal connection termination both roll back; idle_in_transaction_session_timeout.
- PlanetScale: long transactions pin the MVCC horizon → queue table bloat.
- Procrastinate: after a worker is force-killed, stalled jobs "remain in the queue forever" unless handled separately.
- Resend: idempotency keys are kept for 24 hours.
- Stripe limits re-checked (web-fetch): **"two separate Event objects are generated"** → deduplicating by event id alone is not enough; redirects count as failures. The page does not say after how many days an endpoint is automatically disabled.

## Searched but not found
- Adyen retry duration (the best-practices page returned 404); Shopify timeout / retry count.
- Original text for "Redis AOF is off by default" (only the RDB default was quoted).
- Uvicorn graceful shutdown default.
- Idempotency key support in Postmark / SendGrid / SES.
- Public post-mortems of webhooks lost during a deploy.
- Managed webhook gateways (Hookdeck, Svix ingest) were not evaluated.
- The 2ndQuadrant/EDB SKIP LOCKED article returned 404.

## Concern matrix conclusion
covered: P1 [E9], P2 [E1,E2,E12,E14,E15], P3 [E5,E11], P4 [E16-E20,E26], P5 [E27,E28], P6 [E3,E4,E10,E30], P7 [E8,E13], P8 [E18,E23].
unknown: default request body size limit; email provider idempotency keys (except Resend); provider rules for automatically disabling endpoints; performance numbers (not measured).
