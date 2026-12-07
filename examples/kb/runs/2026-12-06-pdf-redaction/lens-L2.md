# Lens L2 - real code (how projects do it), 2026-12-06

Reading notes (not evidence): The common pattern is detect (Presidio/spaCy/regex/CoreNLP) then remove with the PDF library's own redaction (PyMuPDF), image side by OCR (Tesseract) then paint a box. The mature tool (Stirling) falls back to rasterising the page when region removal is not safe. Small projects mostly skip document-level sanitising and scanned pages. BitCurator is Java with Stanford CoreNLP (file names in repo tree, not quoted), 17 stars, GPL-3.0, last push 2023-04.

### E1 · code · 2026-12-06
Claim: Stirling-PDF (Java/PDFBox) manual redaction removes content under boxes, and rasterizes the affected page if native removal cannot clear it safely (OpenAPI description, main at sha 5d96f73).
Source: https://github.com/Stirling-Tools/Stirling-PDF/blob/5d96f73ab1fb2af338ebe1ac10b7ca933950def1/app/core/src/main/java/stirling/software/SPDF/controller/api/security/RedactController.java#L101-L105
Quote: "An affected page may be rasterized if native region removal"

### E2 · code · 2026-12-06
Claim: Stirling offers convertPDFToImage=true, which rasterizes every output page via PdfUtils.convertPdfToPdfImage.
Source: https://github.com/Stirling-Tools/Stirling-PDF/blob/5d96f73ab1fb2af338ebe1ac10b7ca933950def1/app/core/src/main/java/stirling/software/SPDF/controller/api/security/RedactController.java#L117-L118
Quote: "PDDocument convertedPdf = PdfUtils.convertPdfToPdfImage(document)"

### E3 · code · 2026-12-06
Claim: Stirling auto-redact verifies native word/regex removal and rejects the request on failure, but other native failures fall back to region removal or rasterization.
Source: https://github.com/Stirling-Tools/Stirling-PDF/blob/5d96f73ab1fb2af338ebe1ac10b7ca933950def1/app/core/src/main/java/stirling/software/SPDF/controller/api/security/RedactController.java#L149-L153
Quote: "in native word/regex removal reject the request. Other native failures"

### E4 · code · 2026-12-06
Claim: In Stirling's unified execute service, text removal can fall back to "overlay-only" mode (cover without removing) and it reloads a clean document for that pass.
Source: https://github.com/Stirling-Tools/Stirling-PDF/blob/5d96f73ab1fb2af338ebe1ac10b7ca933950def1/app/core/src/main/java/stirling/software/SPDF/controller/api/security/RedactExecuteService.java#L263-L266
Quote: "document fell back to overlay-only mode."

### E5 · fact · 2026-12-06
Claim: pdf-redactor (pure Python, pdfrw) only edits the text layer, plain annotations, link URLs, Info dictionary and XMP.
Source: https://github.com/JoshData/pdf-redactor
Quote: "Graphical elements, images, and other embedded resources are not touched."

### E6 · fact · 2026-12-06
Claim: pdf-redactor lists what it does not look at: embedded files, scripts, rich-text annotations, forms, object names, signatures.
Source: https://github.com/JoshData/pdf-redactor
Quote: "embedded files, multimedia, and scripts rich text annotations forms internal object names digital signatures"

### E7 · fact · 2026-12-06
Claim: pdf-redactor puts the sanitising burden on the user (README, last push 2024-06).
Source: https://github.com/JoshData/pdf-redactor
Quote: "it is your responsibility to ensure that the PDFs you use this tool on only use the capabilities of the PDF format that this tool knows how to redact."

### E8 · code · 2026-12-06
Claim: Presidio image-redactor finds text in images with Tesseract via pytesseract image_to_data (word boxes plus text).
Source: https://github.com/microsoft/presidio/blob/ab2dd2af2efca2b49a5025e4e04d741840ff7d57/presidio-image-redactor/presidio_image_redactor/tesseract_ocr.py#L18
Quote: "return pytesseract.image_to_data(image, output_type=output_type, **kwargs)"

### E9 · code · 2026-12-06
Claim: Presidio fills detected boxes in the pixel image with PIL ImageDraw (real pixel overwrite).
Source: https://github.com/microsoft/presidio/blob/ab2dd2af2efca2b49a5025e4e04d741840ff7d57/presidio-image-redactor/presidio_image_redactor/image_redactor_engine.py#L79
Quote: "draw.rectangle([x0, y0, x1, y1], fill=fill)"

### E10 · fact · 2026-12-06
Claim: Presidio's only PDF material is a sample notebook that highlights PII with annotations (pdfminer.six), not removal; the image-redactor docs say it is beta.
Source: https://github.com/microsoft/presidio/blob/ab2dd2af2efca2b49a5025e4e04d741840ff7d57/docs/samples/python/example_pdf_annotation.ipynb
Quote: "This sample takes a PDF as an input, extracts the text, identifies PII using Presidio and annotates the PII using highlight annotations."

### E11 · fact · 2026-12-06
Claim: BitCurator Redact PDF (NER + regex, now end-of-life) blanks text and draws a black rectangle.
Source: https://github.com/BitCurator/bitcurator-redact-pdf
Quote: "It replaces the text characters with empty space and covers the relevant page area with a black rectangle, after which the original text is not recoverable."

### E12 · fact · 2026-12-06
Claim: BitCurator Redact PDF is end-of-life and no longer maintained (README; 17 stars, last push 2023-04).
Source: https://github.com/BitCurator/bitcurator-redact-pdf
Quote: "This research software has reached end-of-life."

### E13 · fact · 2026-12-06
Claim: document-anonymizer (German, MIT) pairs Presidio and spaCy detection with PyMuPDF content-stream removal.
Source: https://github.com/JuliusScheuerer/document-anonymizer
Quote: "perform physical PDF redaction that removes text from the content stream — not cosmetic overlay."

### E14 · fact · 2026-12-06
Claim: Same project downloads the spaCy model at Docker build time, so runtime is offline (fits the no-runtime-download rule).
Source: https://github.com/JuliusScheuerer/document-anonymizer
Quote: "The Docker image downloads the spaCy model at build time (~500 MB), so the container runs fully offline."

### E15 · fact · 2026-12-06
Claim: pdf-desensitizer (Chinese, MIT, beta) runs PDF redaction on found text boxes, then paints a mosaic; fully local.
Source: https://github.com/MindfulYou/pdf-desensitizer
Quote: "对命中的文字区域执行 PDF redaction，删除原始文字内容后再绘制马赛克"

### E16 · fact · 2026-12-06
Claim: pdf-desensitizer does not handle scanned PDFs itself; user must OCR first.
Source: https://github.com/MindfulYou/pdf-desensitizer
Quote: "For scanned PDFs, run OCR first to create a searchable text layer, then use this tool and review the result manually."

### E17 · fact · 2026-12-06
Claim: pdfredeval (AGPL-3.0, 14 stars, push 2026-09) tests third-party redaction tools as black boxes from output pages only.
Source: https://github.com/RedactionTools/pdf-redaction-benchmarks
Quote: "measured as black boxes"

### E18 · fact · 2026-12-06
Claim: Its OCR leak layer reports "unavailable" if tesseract is missing, never "clean"; design lesson for our verifier: a check that did not run must not pass.
Source: https://github.com/RedactionTools/pdf-redaction-benchmarks
Quote: "without it that layer is reported unavailable rather than clean"

### E19 · fact · 2026-12-06
Claim: Its scoring runs several independent leak layers per item (leak = 0 or 1 each) and reports per-layer leak rates.
Source: https://github.com/RedactionTools/pdf-redaction-benchmarks/blob/main/docs/metrics/redaction.md
Quote: "Each layer `ℓ` is an independent test yielding `leak(i,ℓ) ∈ {0,1}`."

## Not covered
- Did not open PyMuPDF/Stirling removal internals beyond the controller; Stirling TextRedactionService not read.
- Stack of pdf-desensitizer not confirmed from README; BitCurator PDF library not identified.
- Presidio PDF-annotation notebook is the only PDF item in the repo tree (by path listing).
