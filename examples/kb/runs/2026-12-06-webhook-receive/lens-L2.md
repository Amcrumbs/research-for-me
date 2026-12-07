# Lens L2 (real code) and L3 (failure) - webhook receive, no loss, no double processing

## L2 real code

### E1 · code · 2026-12-06
Claim: (code, dj-stripe ★1801, master) WebhookEventTrigger is a per-HTTP-request log row with its own auto-increment id plus valid/processed flags, so it is a request log and not the dedupe key.
Source: https://github.com/dj-stripe/dj-stripe/blob/2c9985f15619223ffd69166b1ad1c1f1e1792642/djstripe/models/webhooks.py#L132-L156
Quote: "id = models.BigAutoField(primary_key=True)"

### E2 · code · 2026-12-06
Claim: (code, dj-stripe ★1801, master) WebhookEventTrigger.from_request stores the raw request, validates the signature and processes the event synchronously inside the HTTP request.
Source: https://github.com/dj-stripe/dj-stripe/blob/2c9985f15619223ffd69166b1ad1c1f1e1792642/djstripe/models/webhooks.py#L247-L256
Quote: "obj.process(save=False, api_key=api_key)"

### E3 · code · 2026-12-06
Claim: (code, dj-stripe ★1801, master) When processing raises, dj-stripe saves the exception and traceback on the trigger row and re-raises, so the request fails and the provider will retry.
Source: https://github.com/dj-stripe/dj-stripe/blob/2c9985f15619223ffd69166b1ad1c1f1e1792642/djstripe/models/webhooks.py#L260-L277
Quote: "# re-raise the exception so Django sees it"

### E4 · code · 2026-12-06
Claim: (code, dj-stripe ★1801, master) The duplicate check is in Event.process: it looks up an Event by the Stripe event id and returns it if it already exists (a check, then create, done in two steps).
Source: https://github.com/dj-stripe/dj-stripe/blob/2c9985f15619223ffd69166b1ad1c1f1e1792642/djstripe/models/core.py#L1623-L1635
Quote: "if qs.exists():"

### E5 · code · 2026-12-06
Claim: (code, dj-stripe ★1801, master) New events are created and handled inside transaction.atomic so that a failure rolls back and the next provider retry can process the event again.
Source: https://github.com/dj-stripe/dj-stripe/blob/2c9985f15619223ffd69166b1ad1c1f1e1792642/djstripe/models/core.py#L1623-L1635
Quote: "# Rollback any DB operations in the case of failure so"

### E6 · code · 2026-12-06
Claim: (code, procrastinate ★1471, main) The job fetch is a single SQL function that picks one todo job and locks it with FOR UPDATE SKIP LOCKED, then sets it to doing.
Source: https://github.com/procrastinate-org/procrastinate/blob/de0a2c0d270a0005d03161094267216fb41600fd/procrastinate/sql/schema.sql#L221-L284
Quote: "FOR UPDATE OF jobs SKIP LOCKED"

### E7 · code · 2026-12-06
Claim: (code, procrastinate ★1471, main) The same fetch SQL skips a job when another job with the same lock is running or is waiting earlier or with higher priority, which serialises jobs per lock key in order.
Source: https://github.com/procrastinate-org/procrastinate/blob/de0a2c0d270a0005d03161094267216fb41600fd/procrastinate/sql/schema.sql#L231-L273
Quote: "reject the job if its lock has earlier or higher priority jobs."

### E8 · code · 2026-12-06
Claim: (code, procrastinate ★1471, main) queueing_lock is enforced by a partial unique index on todo jobs: at most one waiting job per queueing_lock value (the index at line 107; the comment is quoted).
Source: https://github.com/procrastinate-org/procrastinate/blob/de0a2c0d270a0005d03161094267216fb41600fd/procrastinate/sql/schema.sql#L106-L107
Quote: "this prevents from having several jobs with the same queueing lock in the"

### E9 · code · 2026-12-06
Claim: (code, procrastinate ★1471, main) lock is enforced by a partial unique index on doing jobs: at most one running job per lock value (the index at line 109; the comment is quoted).
Source: https://github.com/procrastinate-org/procrastinate/blob/de0a2c0d270a0005d03161094267216fb41600fd/procrastinate/sql/schema.sql#L108-L109
Quote: "this prevents from having several jobs with the same lock in the"

### E10 · code · 2026-12-06
Claim: (code, procrastinate ★1471, main) The schema has a workers table with last_heartbeat and a function that prunes workers whose heartbeat is too old, which is the basis for finding jobs of dead workers.
Source: https://github.com/procrastinate-org/procrastinate/blob/de0a2c0d270a0005d03161094267216fb41600fd/procrastinate/sql/schema.sql#L584-L603
Quote: "CREATE FUNCTION procrastinate_prune_stalled_workers_v1(seconds_since_heartbeat float)"

### E11 · fact · 2026-12-06
Claim: (docs, procrastinate) A procrastinate worker that gets SIGINT or SIGTERM waits for running jobs to finish before it exits (the how-to page on retrying stalled jobs starts with this).
Source: https://procrastinate.readthedocs.io/en/main/howto/production/retry_stalled_jobs.html
Quote: "When a worker gets a SIGINT or SIGTERM signal requesting it to terminate it waits for running jobs to finish before actually exiting."

### E12 · fact · 2026-12-06
Claim: (article, brandur.org, ex-Stripe engineer) A transactionally staged job drain stages jobs in the database and then feeds them to a store like Redis that is better at handing jobs to competing workers.
Source: https://brandur.org/job-drain
Quote: "The transactionally-staged job drain avoids this problem by selecting primed jobs in bulk and feeding them into another store like Redis that’s better-suited for distributing jobs to competing workers."

## L3 failure

### E13 · fact · 2026-12-06
Claim: (docs, Celery) With the Redis broker a task that is not acknowledged within the visibility timeout is redelivered to another worker and executed again.
Source: https://docs.celeryq.dev/en/stable/getting-started/backends-and-brokers/redis.html
Quote: "If a task isn’t acknowledged within the Visibility Timeout the task will be redelivered to another worker and executed."

### E14 · fact · 2026-12-06
Claim: (docs, microservices.io transactional outbox) The pattern's own drawback list says the message relay may publish a message more than once.
Source: https://microservices.io/patterns/data/transactional-outbox.html
Quote: "The Message relay might publish a message more than once."

### E15 · fact · 2026-12-06
Claim: (docs, microservices.io transactional outbox) The page says consumers usually need to be idempotent anyway, so duplicate publishing is typically not a problem.
Source: https://microservices.io/patterns/data/transactional-outbox.html
Quote: "Fortunately, since message Consumers usually need to be idempotent (because a message broker can deliver messages more than once) this is typically not a problem."

### E16 · user report · 2026-12-06
Claim: (issue, dj-stripe, closed, label "race condition", milestone 1.1.0) A user reported in 2017 that the get-or-create step for incoming Stripe objects is not atomic.
Source: https://github.com/dj-stripe/dj-stripe/issues/429
Quote: "_get_or_create_from_stripe_object is not atomic"

### E17 · vendor claim · 2026-12-06
Claim: (docs, Resend) Resend supports idempotency keys on Send Email and Send Email Batch, so an e-mail send can be deduped on the provider side.
Source: https://resend.com/docs/dashboard/emails/idempotency-keys
Quote: "Idempotency keys are currently supported on the following endpoints"

### E18 · user report · 2026-12-06
Claim: (article, brandur.org) In an experiment on a Postgres job queue table (que_jobs), automated VACUUM could not remove dead rows, which is the bloat risk of queue tables.
Source: https://brandur.org/postgres-queues
Quote: "Automated Postgres VACUUM processes are supposed to clean these up, but by running a manual VACUUM, we can see that they can’t be removed:"

## Not covered (budget hit; several tool calls were lost to command-approval errors)
- Row 3: brandur "Implementing Stripe-like Idempotency Keys in Postgres" not opened. Only "job-drain" was (E12); its "enqueue in the same transaction" sentence was not captured, only the Redis drain sentence.
- Row 4: Celery `acks_late` semantics (tasks page), tasks lost on worker kill without acks_late, and a celery/celery GitHub issue about duplicate runs with Redis. Only the visibility-timeout doc (E13) was opened.
- Row 2: procrastinate "stalled jobs may run twice" warning and the retry_stalled_jobs code example. A search snippet said it exists, but the page body was not read past the first sentence (E11). Note: schema has heartbeat columns (E10); the search summary said the older docs describe no built-in heartbeat, so check which version the docs describe.
- Row 5: SKIP LOCKED pitfalls beyond E18 (long-running transaction holding the vacuum horizon, need for a partial index): only seen in search snippets (Microsoft techcommunity, PlanetScale, encore.dev), not opened.
- Row 7: n8n issue #23893 "Trigger stripe duplicates webhooks"; any post-mortem of duplicate payment e-mails or webhook loss during deploy.
- Row 8: Postmark and SendGrid idempotency support (not found in search); Resend retention window; other providers (Brevo, Nylas, Telnyx, PostHog, Bird) appeared in a search but were not opened.
