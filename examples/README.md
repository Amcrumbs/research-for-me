# Examples

These files are the skill's real output from the evaluation runs on 2026-12-06 (research-for-me v0.4 and v0.5). The test prompts were in Chinese, so the output was translated into English. Evidence quotes were left exactly as written and re-checked after translation with `kb.py check`. Apart from the translation and the test projects' names, nothing was edited.

| Path | What it is |
|---|---|
| [`handoff/webhook-design.md`](handoff/webhook-design.md) | The design handed to the developer (v0.5). It won its blind review against a plain agent. |
| [`kb/`](kb/) | A knowledge base as the skill leaves it: `INDEX.md`, `method-notes.md`, two topic entries and the raw research runs behind them. |

Both projects are fictional test fixtures: AcmeShop (a FastAPI payment service) and AcmeRedact (an offline PDF-redaction CLI).

## Read these as examples, not advice

- **Snapshot.** Entries are `draft`, dated 2026-12-06, and have review dates. Libraries and provider docs change after that.
- **They contain mistakes, on purpose.** We publish what the skill produced, including what blind reviewers caught:
  - The webhook hand-off cites [E11] for an Adyen 10-second limit, but E11 only covers GitHub.
  - Adyen says to use the *latest* duplicate's details, while the design keeps the first one.
  - The PDF entry overstates "rasterizing is an effective defense": the cited paper still measures a box-width leak after rasterizing.
  
  [docs/evals/log.md](../docs/evals/log.md) has the full reviews.
- **Not legal, security or compliance advice.**
- **Quotes belong to their authors.** Each quote is a short excerpt with a link to its source, used to support a claim.
