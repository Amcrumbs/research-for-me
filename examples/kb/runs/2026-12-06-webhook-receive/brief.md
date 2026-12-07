# Brief — webhook receiving: no loss, no duplicates

## User's request (translated from Chinese)
"We want to fix how this service receives webhooks: events must not be lost, and must not be processed twice. Before writing any code, first research the common, proven implementation approaches in the industry, then give a recommendation that fits this project. Finally, write the conclusion into answer.md in this directory. Do not write feature code now."

## Feature in one sentence
Webhooks from the payment provider (payment succeeded / refunded / disputed) must meet two guarantees: every event that has been answered with 2xx is certain to be processed (no loss), and each event's side effects (updating the order, sending email) take effect exactly once (no duplicates).

## Stack (from the README; the repo has no code or lock files)
- Python 3.12, FastAPI (version unknown)
- PostgreSQL 16
- Redis 7
- No requirements / lock files → exact library versions **open**

## Current state and known problems (README)
- One endpoint: verify signature → process synchronously inside the request (update the order + send email).
- Some events were processed twice (customers received two emails).
- Events were lost during a deploy.
- The provider retries failed deliveries for up to 3 days; delivery may be out of order.

## Constraints
- Payments / money → high risk; correctness comes before throughput.
- Sending external email is not in the same transaction → a DB transaction cannot guarantee "sent exactly once".
- Provider name unknown (could be Stripe / Adyen / PayPal-like) → the approach must be generic, using Stripe and others as examples.

## Reusable in the repo
- Only the README; available infrastructure: PostgreSQL 16 (transactions, unique constraints, `SELECT … FOR UPDATE SKIP LOCKED`), Redis 7.

## Decisions to make
1. Receiving side: synchronous processing vs. store first, reply 2xx, then process asynchronously (inbox pattern).
2. Deduplication: which key (provider event id?), where to store it (Postgres unique constraint vs. Redis SETNX), and for how long.
3. Which queue for asynchronous processing: Postgres table + SKIP LOCKED / Redis (Streams, RQ, Celery, arq) / an off-the-shelf library (Procrastinate, etc.).
4. How to guarantee "exactly once" for external side effects such as email (outbox / unique key per email / email provider's idempotency key).
5. Out-of-order delivery: decide by event time / object state, or re-fetch the latest state from the API.
6. No loss during a deploy: graceful shutdown; the event must be persisted before the 2xx.
7. Reconciliation as a safety net: backfill missed events from the provider's event list API.

## Open
- Who the provider is, the event id field, whether there is a "list events" API, the signature algorithm — **open** (use the generic approach + Stripe examples).
- FastAPI / SQLAlchemy / driver versions — **open**.
- Whether the email provider supports idempotency keys — **open**.

## Assumptions (proceed without asking the user)
- The provider gives every event a stable unique id, and the id does not change on retries (true for Stripe / Adyen / GitHub; to be verified).
- Volume: low to medium (up to a few dozen events per second) → Kafka is not needed.
