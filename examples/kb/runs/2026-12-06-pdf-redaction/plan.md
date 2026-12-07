# Plan — PDF redaction

Depth: standard (privacy, high risk). 2 gatherers (sonnet): G1 "docs & changes" (L1+L4), G2 "code & failures" (L2+L3). Main agent runs gh searches for L2/L3 and hands lists over.

## Options
- Reuse in repo: nothing (empty repo).
- Platform built-in: none in Python stdlib; OS tools (macOS Preview redaction) not scriptable → out.
- Maintained library: PyMuPDF `add_redact_annot` + `apply_redactions` (AGPL/commercial); pikepdf/qpdf (MPL/Apache) for sanitising + low-level content edit; pdf-redactor (JoshData, pdfrw); Stirling-PDF (uses PyMuPDF? / rasterize); OCRmyPDF + Tesseract for scans; Presidio (analyzer + image-redactor) for detection; Ghostscript/pdftoppm/pypdfium2 for rasterization.
- Build yourself: parse content streams, remove TJ ops, re-encode images (hypothesis: too risky).
- Hypothesis "rasterize everything then re-OCR" = safest, loses text quality.

## Concern matrix (parts × concerns) — filled after gathering
Parts: detect (digital) · detect (scanned/OCR) · remove page content (text/image/vector) · sanitise doc-level (metadata, annots, forms, OCG, attachments, JS, outlines, struct tree, history) · write output · verify.

| Part | correctness | limits | security / hostile input | hidden network | perf | licence | ops | testing |
|---|---|---|---|---|---|---|---|---|
| detect digital | ? | ? | ? | ? (spaCy model download) | ? | ? | ? | ? |
| detect scanned | ? | ? | ? | ? | ? | ? | tesseract install | ? |
| remove content | ? | ? (partial glyph, images, vectors, fonts) | ? | — | ? | AGPL? | ? | ? |
| sanitise doc | ? | ? | ? | — | — | ? | — | ? |
| write output | ? (incremental save, garbage) | ? | — | — | — | — | — | ? |
| verify | ? | ? | — | — | ? | — | — | ? |

## Search rows (question × lens)
| # | Question | Lens | Queries |
|---|---|---|---|
| Q1 | What does PyMuPDF apply_redactions actually remove; params images/graphics/text; limits | L1 | pymupdf docs Page.apply_redactions, recipes-text redaction, changelog "redact" |
| Q2 | Recent changes in PyMuPDF redaction (1.24–1.26) | L4 | gh release list pymupdf/PyMuPDF; changelog |
| Q3 | Doc-level sanitise: what to strip (metadata, XMP, JS, attachments, annots, forms, OCG, thumbnails) | L1 | PyMuPDF Document.scrub; NSA "Redacting with Confidence"; qpdf/pikepdf docs |
| Q4 | Incremental updates keep old content | L1/L3 | PDF incremental update redaction leak; pymupdf save garbage=4 |
| Q5 | Known redaction failures in the wild | L3 | "failed redaction" PDF court; glyph width deredaction (Bland "Story Beyond the Censor"); Manafort |
| Q6 | PyMuPDF redaction bugs | L3 | gh search issues repo:pymupdf/PyMuPDF redact |
| Q7 | How mature projects redact (Stirling-PDF, pdf-redactor, Presidio image redactor, OCRmyPDF) | L2 | gh search code apply_redactions; repos |
| Q8 | Offline PII detection: Presidio, spaCy models, no network | L1/L3 | presidio docs offline, model download; recall limits |
| Q9 | Scanned PDFs: OCR + pixel removal; OCR misses | L1/L3 | presidio-image-redactor, ocrmypdf docs |
| Q10 | Licences: PyMuPDF AGPL, pikepdf MPL, pypdfium2 | L1 | license pages |
| Q11 | Hostile input: malformed PDFs, decompression bombs, CVEs in MuPDF | L3 | MuPDF CVE, OSV pymupdf |
| Q12 | Verification method: re-extract text, compare | L1/L2 | redaction verification test text extraction |

## Searched without result
- Adobe Acrobat "Sanitize/Remove hidden information" page: HTTP 403 for automated fetch.
- Presidio docs pages /analyzer/languages/ and /analyzer/adding_recognizers/: 404 (docs moved); entity list page had no matching sentence.
- PDF incremental-update leak (spec / PDF Association): not fetched (moot for rasterize approach).
- PyMuPDF handling of structure tree /ActualText, outlines, annotation appearance text: no source found.
- Performance numbers (render + OCR per page, output size): none found → estimate only.
- PDFium CVEs: not searched.
- Presidio GitHub issue search fails (repo search refused by gh).

## Outcome
Concern matrix resolved in KB entry topics/pdf/redaction.md; recommendation = rasterize-and-rebuild + Presidio/Tesseract detection + human review + fail-closed verifier. Final check: 29/29 quotes found online.
