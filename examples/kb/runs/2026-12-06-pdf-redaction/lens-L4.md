# Lens L4 · recency · PyMuPDF redaction changes (1.26 to 2.2)

Run: 2026-12-06-pdf-redaction. Source: PyMuPDF changelog page as fetched 2026-12-06. The extractor kept only the "Fixed ..." lines and lost the version headings, so I cannot say which release each fix belongs to. The brief says PyMuPDF 2.0 came out 2026-10-19 and 2.2 on 2026-11-25; I did not verify those dates.

## Evidence

### E23 · fact · 2026-12-06
Claim: The changelog lists a fix for incomplete redaction of vector graphics (line art); this was a real data-left-behind bug (changelog, release not identified; listed first, so probably among the newest).
Source: https://pymupdf.readthedocs.io/en/latest/changes.html
Quote: "Fixed 4936 : bug: incomplete redaction of vector graphics (line art)"

### E24 · fact · 2026-12-06
Claim: The changelog lists a fix for "apply_redactions() does not work as expected" (changelog, release not identified).
Source: https://pymupdf.readthedocs.io/en/latest/changes.html
Quote: "Fixed 3863 : apply_redactions() does not work as expected"

### E25 · fact · 2026-12-06
Claim: The changelog lists a fix for an "unexpected result" from apply_redactions() (changelog, release not identified; probably around 1.25.x).
Source: https://pymupdf.readthedocs.io/en/latest/changes.html
Quote: "Fixed 4079 : Unexpected result for apply_redactions()"

### E26 · fact · 2026-12-06
Claim: The changelog lists a fix where apply_redactions hid or made transparent part of the page content (changelog, release not identified).
Source: https://pymupdf.readthedocs.io/en/latest/changes.html
Quote: "Fixed 3751 : apply_redactions causes part of the page content to be hidden / transparent"

## What this means for the decision (mine, not source claims)
- Note: Redaction bugs were fixed repeatedly across several releases (four issues above, two about wrong or incomplete removal). Pin the PyMuPDF version and keep a regression test PDF per bug class (line art, images, text).
- Note: The "latest" docs fetched today show defaults images=2, graphics=1, text=0 (see lens-L1 E1). I could not compare them with 1.26, so a default change in 2.x is neither confirmed nor ruled out.
- Note: Output verification (decision 6) must not trust apply_redactions alone, because E23 and E24 show it can leave content behind.

## Not covered (budget of 20 tool calls reached)
- `gh release view -R pymupdf/PyMuPDF 2.0 / 2.1 / 2.2` was not run. New parameters or default changes in 2.x are not checked.
- Which release each fix above belongs to (version headings were not in the extract).
- Recent changes to scrub(), save(), OCR or redaction in Presidio, OCRmyPDF, pikepdf and pypdfium2: not looked at.
