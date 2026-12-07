# gh search results (2026-12-06, run by main agent)

## Repo stars / last push
- procrastinate-org/procrastinate ★1471, pushed 2026-11-30
- dj-stripe/dj-stripe ★1801, pushed 2026-12-04
- svix/svix-webhooks ★3516, pushed 2026-12-04
- standard-webhooks/standard-webhooks ★1838, pushed 2026-12-04

## gh search code "SKIP LOCKED" "webhook" --language python
Mostly small/young projects (low signal). Possibly useful:
- deltawi/deltallm src/batch/repositories/webhook_outbox_repository.py
- nazarli-shabnam/clevis apps/api/src/services/webhook_requeue_sweep.py
- langchain-ai/open-swe openswe/event_claims.py — https://github.com/langchain-ai/open-swe/blob/79725082863d783e8989a137d9f30a2b5d5c61e6/openswe/event_claims.py

## gh search issues "webhook duplicate" --sort reactions
- argoproj/argo-events#2682 Duplicated Gitlab webhooks when using Eventsource with HA
- n8n-io/n8n#23893 Trigger stripe duplicates webhooks in STRIPE
- sendgrid/docs#2933 Event Webhook duplicates
- directus/directus#13933 Webhooks - Duplicate Request

## fastapi/fastapi issues "background tasks lost shutdown": no results via gh search.
## dj-stripe issues: #429 "_get_or_create_from_stripe_object is not atomic" (race on concurrent webhooks)
