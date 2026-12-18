# Keep the KB alive: outcomes, refresh, method notes

Three loops keep the knowledge useful: real outcomes test it, refreshes keep it current, and method notes improve how research is done.

## 1. Record an outcome (after the feature is built or tested)
1. Find the entry (`kb.py search --kb-only`). Append one line to `## Used in`:
   `- <date> · <project> · chose <approach> · result: worked | failed because … | tests: …`
2. Update the status:
   - `draft → used` after the first recorded use;
   - `used → trusted` after a second successful use, or one use whose pitfall tests passed;
   - something went wrong because the entry was wrong or incomplete → `stale`, explain in `## History`, and correct it (refresh below). A failure caused by something else is only noted.
3. If a pitfall bit you, add it to `## Pitfalls and tests` with the test that catches it. A lesson that keeps returning should become a test or a lint rule in the project, not just text.

## 2. Refresh
**When**: `kb.py stale` lists the entry (past `review_by` or marked stale); the project upgrades a main dependency by a major version; a new source or an outcome contradicts the entry; the user asks.

**How** (delta only — do not redo the whole research):
1. Read the entry and its `verified_at`.
2. L4 recency: release notes, changelogs and deprecations of the libraries in `stack` since `verified_at`.
3. L3 failure: new issues, advisories and postmortems since `verified_at` for the recommended approach.
4. Re-run `kb.py check` and re-open any source that moved or changed.
5. Decide and write one line in `## History`:
   - **still valid** → set `verified_at` to today and a new `review_by`;
   - **updated** → edit the affected parts, new dates;
   - **replaced** → new recommendation; keep the old one in the table with why it lost;
   - **retired** → `status: retired`, say what replaces it.
6. `kb.py index`.

Rules: age alone is not staleness — an old entry whose sources still hold stays valid. "Could not verify" is not "false" — mark it *unverified* instead of deleting it. A contradiction is more urgent than age. Never silently rewrite: every change gets a `## History` line.

**Scheduled refresh** (optional): run `kb.py stale` and refresh the first few entries, e.g. weekly from a scheduled agent or by hand.

## 3. Contradictions between entries
When two entries disagree (or a new run disagrees with an old entry), do not pick one silently. Check both sides' evidence, write the result in both entries' `## History`, and set the loser to `stale` or `retired`.

## 4. Method notes (how research itself improves)
`$KB/method-notes.md` has two parts:
- **Recent notes**: after each run, at most 3 dated lines — what found the decisive evidence, what was missed at first and how it was found, one query or channel tip.
- **Rules**: a note confirmed twice moves here as a short rule. Step 0 of every research run reads the rules.
Keep the file under ~60 lines: merge duplicates, delete notes that never helped. (Later, a test set will decide which rules are good enough to move into the skill itself.)
