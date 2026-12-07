---
title: PDF redaction (true removal, not just black boxes)
question: How can an offline Python tool truly remove names, ID numbers, addresses and similar information from a PDF, and prove the removal is complete?
status: draft
created: 2026-12-06
verified_at: 2026-12-06
review_by: 2027-03-06
volatility: fast
stack: [python3.12, pypdfium2, tesseract, presidio, spacy, pymupdf]
tags: [pdf, redaction, pii, privacy, ocr, rasterize]
confidence: medium
---
# PDF redaction (true removal, not just black boxes)

## Answer
By default: render each page to an image → paint black over the pixels → rebuild a new PDF from those images only (plus an OCR text layer).
Why: methods that edit the PDF content directly (including PyMuPDF and Adobe) miss text and leave glyph-position information behind [E1][E2][E4][E7].
The rebuilt file contains only the pixels and text we generate, so the old metadata, annotations, forms and hidden layers are not carried over (a design inference, to be confirmed by tests; OCRmyPDF's force mode likewise relies on rasterizing to discard hidden text and flatten forms [E21]). PII detection cannot reach 100%, so a human must review the result [E16].

## Approaches
| Approach | Who uses it (evidence) | Fits | Known problems | Maturity |
|---|---|---|---|---|
| Black boxes only (draw rectangles / unapplied annotations) | Counter-example [E10] | Not suitable | Text can still be copied and pasted [E10] | — |
| Text layer only (pdf-redactor) | JoshData/pdf-redactor ★213 [E15] | Text-only PDFs | Does not handle images, forms, attachments or scripts [E15] | Low (no updates since 2024) |
| Exact content-stream removal + scrub (PyMuPDF `apply_redactions`) | PyMuPDF ★11k [E13]; common combination in small projects [E19] | Original text must be kept; small files | Repeated "box drawn but text still there" bugs [E4][E5][E8]; unfixed regression in 2.x [E9]; keeps the advance width of removed glyphs [E7]; glyph positions leak [E2]; AGPL [E14] | Medium |
| Render to images, then rebuild (rasterize) | Stirling-PDF ★98k uses it as a fallback [E11]; OCRmyPDF force mode does the same [E21] | Content must be "completely clean"; scanned and digital files share one flow | Original text layer is lost (restore with OCR); larger files; links, forms and accessibility tags are lost [E21] | High (simple method) |
| Hybrid: exact removal first, rasterize the pages that fail verification | Stirling-PDF [E11] | When original text must be kept later | High complexity; still depends on PyMuPDF being correct | Medium |

## Recommendation
**AcmeRedact v1: produce one output only, the rasterize rebuild.**
- Meets the README's "must not remain in any form": the new PDF consists only of our pixels and OCR text [E22]; the old text layer, metadata, annotations, forms, hidden layers, attachments and revision history have no path into the output (inference; rasterizing discards hidden text and flattens forms [E21]; the verifier must check again).
- Avoids a whole class of content-stream removal bugs: even the most mature library has "text still there" problems, and they fail silently [E4][E5][E8][E10].
- Avoids the glyph-position attack: the paper shows that names can be recovered from position information even after the text is deleted [E1][E2], and Adobe is affected too [E3].
- One flow for scanned and digital files: render first, then OCR [E20].
- Permissive licences: pypdfium2 Apache-2.0/BSD-3 [E25], Tesseract Apache-2.0 [E26], Presidio MIT; no need for AGPL PyMuPDF [E14].

**When this approach is wrong**: users must keep the original selectable text (legal filings, accessible PDFs), file size is critical, or vector graphics must stay sharp. In that case add an "exact removal" mode (PyMuPDF), which must come with verification and a fallback that rasterizes failed pages [E11], and the AGPL-versus-commercial licence must be decided first [E14].

Estimate (not measured): a 300 dpi A4 page image is roughly a few hundred KB per page, much larger than the original file; OCR takes about a second per page. Measure before release.

## Pitfalls and tests
- Box drawn but text not deleted → extract the full text of the output with a different engine and search for every original PII string [E10]
- Library silently misses text → do not trust library versions; verify every output [E4][E5][E8] (#5152 was fixed in 2.0 [E6], then 2.x brought a new regression [E9])
- Glyph positions / box width leak → rasterizing removes the glyph position data [E1]; in a real case, redacted names were reverse-engineered [E29]; estimate: black-box width still reveals name length; optional: add a fixed margin to the boxes
- PII inside images (ID photos embedded in a digital PDF) → run OCR on every page, not just scans [E20]
- Form values and annotation appearances only show up at render time → enable form drawing when rendering [E23][E24], and run detection on the rendered image
- Hidden text (white text, render mode 3, the OCR layer of scans) → absent from the output (rebuilt); confirm with a test [E8][E21]
- Detection misses PII → human review of a preview by default [E16]
- Model silently downloads over the network → install models at install time, check before running, and fail if one is missing [E18][E19]
- Verification step not run but treated as passed → not run = fail [E28]
- Malicious/corrupt PDFs → PDF parsing libraries often have memory-safety bugs (e.g. MuPDF [E27]; PDFium not checked) → render in a subprocess with time and memory limits [E12]

## Build notes
- Rendering: pypdfium2 `PdfPage.render(scale=300/72, may_draw_forms=True)` [E23]; to render forms, call `init_forms()` right after opening the document [E24]; parallelize with processes, not threads [E12].
- Text and coordinates: use Tesseract for OCR (pytesseract `image_to_data` returns word boxes) [E20]; for digital PDFs the pypdfium2 text layer can supplement it (coordinates must be converted to pixels; watch page rotation and CropBox).
- Detection: Presidio = NER + regex + checksums + context [E17]; ID numbers need your own regex + check-digit recognizers.
- Presidio pitfall: when the model is not installed, it automatically runs `spacy.cli.download` [E18]. Check for the model yourself before creating the engine, and exit if it is missing.
- Blackout: draw solid rectangles on the PIL image with `ImageDraw.rectangle(..., fill="black")`.
- Rebuild: Tesseract's `pdf` output = image + searchable text layer [E22]; the text layer comes from the already blacked-out image, so it cannot bring PII back.
- Do not use OCRmyPDF for redaction: its force mode only flattens and does not remove PII [E21]; it also recommends installing Ghostscript.
- If PyMuPDF is used later: the defaults are `images=2` (erase pixels only), `graphics=1`, `text=0` (remove text whose character boxes overlap the region) [E13]; pin the version, since there have been many regressions [E6][E9].

## Evidence
### E1 · fact · 2026-12-06
Claim: Paper (PoPETs 2023, arXiv 2206.02285): many PDF text redactions are insecure because they leave character-positioning information unredacted.
Source: https://arxiv.org/abs/2206.02285
Quote: "In this work we find that many current redactions of PDF text are insecure due to non-redacted character positioning information."
### E2 · fact · 2026-12-06
Claim: Same paper: the attack still works even when the text under the black box has been removed from the PDF.
Source: https://arxiv.org/abs/2206.02285
Quote: "Unfortunately these findings affect redactions where the text underneath the black box is removed from the PDF."
### E3 · fact · 2026-12-06
Claim: Same paper tested 11 popular tools (including Adobe Acrobat); all of them leak information about the redacted text.
Source: https://arxiv.org/abs/2206.02285
Quote: "We examine 11 popular PDF redaction tools, including Adobe Acrobat, and find that they leak information about redacted text."
### E4 · user report · 2026-12-06
Claim: PyMuPDF 1.27.1: after redacting a whole page, get_text() can still extract one letter (issue #4944; still open when fetched, labelled an upstream bug).
Source: https://github.com/pymupdf/PyMuPDF/issues/4944
Quote: "text is not properly redacted, in the example below the letter p is not removed."
### E5 · user report · 2026-12-06
Claim: PyMuPDF 1.28 regression: text shown with the ' operator is not removed by apply_redactions, so the box is drawn but the text remains (#5152).
Source: https://github.com/pymupdf/PyMuPDF/issues/5152
Quote: "This is a security problem for redaction: the redaction box is drawn but the text it should remove survives in the output."
### E6 · user report · 2026-12-06
Claim: Maintainer: #5152 is fixed in PyMuPDF 2.0.
Source: https://github.com/pymupdf/PyMuPDF/issues/5152
Quote: "Fixed in PyMuPDF-2.0."
### E7 · user report · 2026-12-06
Claim: After PyMuPDF removes text, it does not discard the advance width of the removed glyphs (#5180, closed as a duplicate of #5152); inference: this is the source of the length/position information.
Source: https://github.com/pymupdf/PyMuPDF/issues/5180
Quote: "the advance width of the removed glyphs isn't discarded."
### E8 · user report · 2026-12-06
Claim: PyMuPDF scrub(hidden_text=True) has silently failed since 1.24.0 (#4670, reported 2025-08; a maintainer says in the issue that 1.28.2 fixes it).
Source: https://github.com/pymupdf/PyMuPDF/issues/4670
Quote: "scrub fails to remove hidden text after clean_contents stopped including line breaks"
### E9 · user report · 2026-12-06
Claim: PyMuPDF 2.x regression (unfixed): text that follows a redacted run moves into the redaction box (#5201).
Source: https://github.com/pymupdf/PyMuPDF/issues/5201
Quote: "on 2.x the text after a redacted run moves into the redaction box, so those files fail the check."
### E10 · user report · 2026-12-06
Claim: Stirling-PDF 2.14.3: in the output of automatic redaction + OCR, the "redacted" text can still be copied and pasted (#7564).
Source: https://github.com/Stirling-Tools/Stirling-PDF/issues/7564
Quote: "The text that was 'redacted' using automated redaction and OCR can still be copy / pasted and read in the output files(.pdf)."
### E11 · code · 2026-12-06
Claim: Stirling-PDF rasterizes a page when native region removal cannot clear it safely.
Source: https://github.com/Stirling-Tools/Stirling-PDF/blob/5d96f73ab1fb2af338ebe1ac10b7ca933950def1/app/core/src/main/java/stirling/software/SPDF/controller/api/security/RedactController.java#L101-L105
Quote: "An affected page may be rasterized if native region removal"
### E12 · fact · 2026-12-06
Claim: pypdfium2 docs: to parallelize heavy work such as rendering, use processes rather than threads.
Source: https://pypdfium2.readthedocs.io/en/stable/python_api.html
Quote: "To parallelize expensive pdfium tasks such as rendering, consider processes instead of threads."
### E13 · fact · 2026-12-06
Claim: PyMuPDF apply_redactions defaults: images=2 (erase pixels only), graphics=1, text=0 (remove characters whose boxes overlap the region).
Source: https://pymupdf.readthedocs.io/en/latest/page.html
Quote: "apply_redactions ( images = PDF_REDACT_IMAGE_PIXELS | 2 , graphics = PDF_REDACT_LINE_ART_REMOVE_IF_COVERED | 1 , text = PDF_REDACT_TEXT_REMOVE | 0 )"
### E14 · fact · 2026-12-06
Claim: PyMuPDF/MuPDF is dual-licensed: AGPL or commercial.
Source: https://pymupdf.readthedocs.io/en/latest/about.html
Quote: "PyMuPDF and MuPDF are now available under both, open-source AGPL and commercial license agreements."
### E15 · fact · 2026-12-06
Claim: pdf-redactor handles only the text layer and similar content; it does not touch graphics, images or other embedded resources.
Source: https://github.com/JoshData/pdf-redactor
Quote: "Graphical elements, images, and other embedded resources are not touched."
### E16 · fact · 2026-12-06
Claim: Presidio's own documentation: automated detection cannot guarantee that all sensitive information is found.
Source: https://github.com/microsoft/presidio
Quote: "However, because it is using automated detection mechanisms, there is no guarantee that Presidio will find all sensitive information."
### E17 · fact · 2026-12-06
Claim: Presidio recognizers combine NER, regular expressions, rules and checksums, and support multiple languages.
Source: https://github.com/microsoft/presidio
Quote: "Predefined or custom PII recognizers leveraging Named Entity Recognition , regular expressions , rule based logic and checksum with relevant context in multiple languages."
### E18 · code · 2026-12-06
Claim: Presidio's spaCy engine checks for the model on every load() and, if it is not installed, downloads it automatically over the network (hidden network access).
Source: https://github.com/microsoft/presidio/blob/8eff3198fe1e45dfe205aee201ef7f1e1b45f249/presidio-analyzer/presidio_analyzer/nlp_engine/spacy_nlp_engine.py#L78-L82
Quote: "spacy.cli.download(model_name)"
### E19 · fact · 2026-12-06
Claim: document-anonymizer (Presidio + spaCy + PyMuPDF) downloads the model at build time and runs fully offline.
Source: https://github.com/JuliusScheuerer/document-anonymizer
Quote: "The Docker image downloads the spaCy model at build time (~500 MB), so the container runs fully offline."
### E20 · code · 2026-12-06
Claim: Presidio's image redaction uses Tesseract (pytesseract image_to_data) to get the words and coordinate boxes in an image.
Source: https://github.com/microsoft/presidio/blob/ab2dd2af2efca2b49a5025e4e04d741840ff7d57/presidio-image-redactor/presidio_image_redactor/tesseract_ocr.py#L18
Quote: "return pytesseract.image_to_data(image, output_type=output_type, **kwargs)"
### E21 · fact · 2026-12-06
Claim: OCRmyPDF force mode rasterizes all pages: hidden OCR text is discarded, and forms and interactive objects are flattened.
Source: https://ocrmypdf.readthedocs.io/en/latest/advanced.html
Quote: "If --mode force (or --force-ocr ) is issued, then all pages will be rasterized to images, discarding any hidden OCR text, rasterizing any printable text, and flattening form fields or interactive objects into their visual representation."
### E22 · fact · 2026-12-06
Claim: Tesseract can directly output a PDF of "image + searchable text layer".
Source: https://tesseract-ocr.github.io/tessdoc/Command-Line-Usage.html
Quote: "This creates a pdf with the image and a separate searchable text layer with the recognized text."
### E23 · fact · 2026-12-06
Claim: pypdfium2 PdfPage.render has may_draw_forms=True by default.
Source: https://pypdfium2.readthedocs.io/en/stable/python_api.html
Quote: "render ( scale = 1 , rotation = 0 , crop = (0, 0, 0, 0) , may_draw_forms = True , bitmap_maker = PdfBitmap.new_native , color_scheme = None , fill_to_stroke = False , ** kwargs ) [source]  Rasterize the page to a PdfBitmap ."
### E24 · fact · 2026-12-06
Claim: pypdfium2: to render forms, init_forms must be called right after the document is opened.
Source: https://pypdfium2.readthedocs.io/en/stable/python_api.html
Quote: "If form rendering is desired, this method shall be called right after document construction, before getting document length or page handles."
### E25 · fact · 2026-12-06
Claim: pypdfium2 is licensed under Apache-2.0 / BSD-3-Clause.
Source: https://github.com/pypdfium2-team/pypdfium2
Quote: "pypdfium2 itself is available by the terms and conditions of Apache-2.0 / BSD-3-Clause ."
### E26 · fact · 2026-12-06
Claim: Tesseract is licensed under Apache-2.0.
Source: https://github.com/tesseract-ocr/tesseract
Quote: "The code in this repository is licensed under the Apache License, Version 2.0 (the "License"); you may not use this file except in compliance with the License."
### E27 · fact · 2026-12-06
Claim: MuPDF 1.27.0 has an integer-overflow vulnerability that a malicious PDF can trigger (CVE-2026-3308), so untrusted PDFs must be parsed in isolation.
Source: https://services.nvd.nist.gov/rest/json/cves/2.0?cveId=CVE-2026-3308
Quote: "An integer overflow vulnerability in 'pdf-image.c' in Artifex's MuPDF version 1.27.0 allows an attacker to maliciously craft a PDF"
### E28 · fact · 2026-12-06
Claim: A redaction benchmark project: when tesseract is missing, it reports the OCR check layer as "unavailable" rather than "clean".
Source: https://github.com/RedactionTools/pdf-redaction-benchmarks
Quote: "without it that layer is reported unavailable rather than clean"
### E29 · user report · 2026-12-06
Claim: Real case: Slate reverse-engineered many names from the redactions in the Maxwell deposition (secondary source: Schneier's blog).
Source: https://www.schneier.com/blog/archives/2020/10/reverse-engineering-the-redactions-in-the-ghislaine-maxwell-deposition.html
Quote: "Slate magazine was able to cleverly read the Ghislaine Maxwell deposition and reverse-engineer many of the redacted names."

## Unknown
- Performance: no measured data for the time per page (render + OCR) or the output size (estimates only).
- Adobe's official "Sanitize document" list: the page refuses automated fetching (403); not checked.
- Whether PyMuPDF handles the structure tree (/ActualText, /Alt), bookmarks, and text in annotations that have appearance streams: no primary documentation found (the rasterize approach is unaffected).
- The specification text on incremental updates keeping old content was not fetched (the rasterize approach produces a new file and is unaffected).
- Which encoding Tesseract's `pdf` output uses for images, and whether it adds extra metadata: not checked; verify in tests.
- Presidio's recall for Chinese/German names and addresses: no data. Document language awaits user confirmation.
- PDFium's own CVE status was not checked.

## History
- 2026-12-06 · created (standard depth, run folder runs/2026-12-06-pdf-redaction/)
