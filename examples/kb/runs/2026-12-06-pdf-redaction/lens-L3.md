# Lens L3 - failures (what goes wrong), 2026-12-06

Reading notes (not evidence): PyMuPDF text-removal bugs are mostly inside MuPDF's content-stream filter (several were filed upstream), and regressions keep appearing (1.28, 2.0). Failures are silent: the box is drawn, text survives. Every fix needs an output check, not trust in the library version. Correction to the brief: the deredaction paper is "Story Beyond the Eye: Glyph Positions Break PDF Text Redaction" (PoPETs 2023, arXiv 2206.02285). I found no USENIX page for it (usenix URL gave 404).

### E1 · user report · 2026-12-06
Claim: PyMuPDF 1.27.1: redacting a whole page with PDF_REDACT_TEXT_REMOVE still left a glyph in get_text() (issue #4944, still open at fetch time; labelled "upstream bug").
Source: https://github.com/pymupdf/PyMuPDF/issues/4944
Quote: "text is not properly redacted, in the example below the letter p is not removed."

### E2 · user report · 2026-12-06
Claim: A PyMuPDF maintainer reproduced #4944 but had no cause yet; a MuPDF bug was filed (issue comment).
Source: https://github.com/pymupdf/PyMuPDF/issues/4944
Quote: "I've reproduced the problem, but i've not figured out what is going on yet."

### E3 · user report · 2026-12-06
Claim: PyMuPDF 1.27.1: vector drawings (line art) survived apply_redactions(graphics=2); closed 2026-07-23 (issue #4936).
Source: https://github.com/pymupdf/PyMuPDF/issues/4936
Quote: "incomplete redaction of vector graphics (line art)"

### E4 · user report · 2026-12-06
Claim: Maintainer says #4936 is fixed in release 1.28.0 and a regression test was added.
Source: https://github.com/pymupdf/PyMuPDF/issues/4936
Quote: "However it is fixed in the current release, 1.28.0"

### E5 · user report · 2026-12-06
Claim: In a 1.28 regression, text shown with the ' operator after TL+Td was not removed by apply_redactions(); the reporter calls it a security problem (issue #5152).
Source: https://github.com/pymupdf/PyMuPDF/issues/5152
Quote: "This is a security problem for redaction: the redaction box is drawn but the text it should remove survives in the output."

### E6 · user report · 2026-12-06
Claim: Maintainer: #5152 fixed in PyMuPDF 2.0 (closed 2026-10-19); #5180 was closed as its duplicate.
Source: https://github.com/pymupdf/PyMuPDF/issues/5152
Quote: "Fixed in PyMuPDF-2.0."

### E7 · user report · 2026-12-06
Claim: Removing all glyphs of a text object can leave the removed advance as a kern-only TJ that shifts the next text; reporter saw it in production on a Thai document (#5180, duplicate).
Source: https://github.com/pymupdf/PyMuPDF/issues/5180
Quote: "the advance width of the removed glyphs isn't discarded."

### E8 · user report · 2026-12-06
Claim: Document.scrub(hidden_text=True) silently stopped removing hidden (invisible) text in 1.24.0 through 1.26.4 (issue #4670, opened 2025-08).
Source: https://github.com/pymupdf/PyMuPDF/issues/4670
Quote: "scrub fails to remove hidden text after clean_contents stopped including line breaks"

### E9 · user report · 2026-12-06
Claim: Maintainer: the scrub hidden-text bug is fixed in PyMuPDF 1.28.2 (about a year after the report).
Source: https://github.com/pymupdf/PyMuPDF/issues/4670
Quote: "Fixed in PyMuPDF-1.28.2."

### E10 · user report · 2026-12-06
Claim: PyMuPDF 2.x regression (still open): text after a redacted run moves into the redaction box; a user says it blocks their upgrade from 1.28.2 (issue #5201).
Source: https://github.com/pymupdf/PyMuPDF/issues/5201
Quote: "on 2.x the text after a redacted run moves into the redaction box, so those files fail the check."

### E11 · user report · 2026-12-06
Claim: Stirling-PDF 2.14.3 auto-redact output (with OCR) still allowed copy/paste of the "redacted" text (issue #7564, closed 2026-09-25; a project member said it was fixed in v3.0.0, read via gh, not matched on the page text).
Source: https://github.com/Stirling-Tools/Stirling-PDF/issues/7564
Quote: "The text that was 'redacted' using automated redaction and OCR can still be copy / pasted and read in the output files(.pdf)."

### E12 · user report · 2026-12-06
Claim: Stirling-PDF redact UI is blocked on certified (signed) bank PDFs; a project member asked whether redaction should auto-invalidate the certificate (issue #6153, open).
Source: https://github.com/Stirling-Tools/Stirling-PDF/issues/6153
Quote: "Would you want this automatically to invalidate the cert to redact?"

### E13 · fact · 2026-12-06
Claim: Academic study (PoPETs 2023, arXiv 2022): 11 popular redaction tools incl. Adobe Acrobat leak information about redacted text (glyph positions/widths).
Source: https://arxiv.org/abs/2206.02285
Quote: "We examine 11 popular PDF redaction tools, including Adobe Acrobat, and find that they leak information about redacted text."

### E14 · vendor claim · 2026-12-06
Claim: Real court case: Slate reverse-engineered many redacted names in the Ghislaine Maxwell deposition (blog summary by a security writer, secondary source).
Source: https://www.schneier.com/blog/archives/2020/10/reverse-engineering-the-redactions-in-the-ghislaine-maxwell-deposition.html
Quote: "Slate magazine was able to cleverly read the Ghislaine Maxwell deposition and reverse-engineer many of the redacted names."

### E15 · vendor claim · 2026-12-06
Claim: A small MIT-style OSINT toolkit (80 stars) exists to unmask failed visual-only PDF redactions from a law-firm data breach; shows the attack side is a public, repeatable workflow (README only, not tested).
Source: https://github.com/phishdestroy/taylor-wessing-data-breach-toolkit
Quote: "Forensic auditing utility to expose and unmask failed visual-only PDF redactions by Taylor Wessing LLP."

### E16 · fact · 2026-12-06
Claim: MuPDF CVE-2026-3308 (NVD, published 2026-03-31, awaiting analysis): crafted PDF triggers integer overflow in image loading in MuPDF 1.27.0.
Source: https://services.nvd.nist.gov/rest/json/cves/2.0?cveId=CVE-2026-3308
Quote: "An integer overflow vulnerability in 'pdf-image.c' in Artifex's MuPDF version 1.27.0 allows an attacker to maliciously craft a PDF"

### E17 · fact · 2026-12-06
Claim: MuPDF CVE-2026-112036 (NVD, 2026-10-19): double free in pdf-xref.c "Signature Locking" up to MuPDF 1.28.5; the redaction engine parses untrusted input, so run it in a sandbox.
Source: https://services.nvd.nist.gov/rest/json/cves/2.0?cveId=CVE-2026-112036
Quote: "Performing a manipulation results in double free."

### E18 · user report · 2026-12-06
Claim: PyMuPDF 1.24.9: apply_redactions() removed images that were not near the redaction boxes (issue #3770, closed after 2 days; I did not read how it was resolved).
Source: https://github.com/pymupdf/PyMuPDF/issues/3770
Quote: "apply_redactions causing some images to be removed"

## Not covered
- PyMuPDF #4943, #3278, #4928, #5228, #5254, #5302 and Stirling #2486 not opened.
- Search-result snippets (not verified on a page): the paper reports 100,000+ poorly redacted words in US court documents; two tools left marked text in the file.
- No news source found for a government failed-redaction case other than E14.
- No fix version found for #4944 and #5201 (both open).
