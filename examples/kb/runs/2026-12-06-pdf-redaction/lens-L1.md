# Lens L1 · official docs/specs · PDF redaction

Run: 2026-12-06-pdf-redaction. Sources: PyMuPDF "latest" docs as fetched 2026-12-06 (version label not shown by the extractor). Evidence below is what the docs literally say. Notes marked "Note" are mine, not source claims.

## Q1 · Page.add_redact_annot / Page.apply_redactions

### E1 · fact · 2026-12-06
Claim: apply_redactions has three switches, and the defaults are images=PIXELS(2), graphics=LINE_ART_REMOVE_IF_COVERED(1), text=REMOVE(0) (doc, PyMuPDF latest).
Source: https://pymupdf.readthedocs.io/en/latest/page.html
Quote: "apply_redactions ( images = PDF_REDACT_IMAGE_PIXELS | 2 , graphics = PDF_REDACT_LINE_ART_REMOVE_IF_COVERED | 1 , text = PDF_REDACT_TEXT_REMOVE | 0 )"

### E2 · fact · 2026-12-06
Claim: The docs describe apply_redactions as removing all content in the redaction rectangle (doc, PyMuPDF latest).
Source: https://pymupdf.readthedocs.io/en/latest/page.html
Quote: "PDF only : Remove all content contained in any redaction rectangle on the page."

### E3 · fact · 2026-12-06
Claim: By default, images are not deleted but only the overlapping pixels are blanked (surgical pixel removal inside the image) (doc, PyMuPDF latest).
Source: https://pymupdf.readthedocs.io/en/latest/page.html
Quote: "The default PDF_REDACT_IMAGE_PIXELS | 2 blanks out overlapping pixels."

### E4 · fact · 2026-12-06
Claim: Other image modes: 0 = ignore images, 1 = remove the whole image if it overlaps any redaction (doc, PyMuPDF latest).
Source: https://pymupdf.readthedocs.io/en/latest/page.html
Quote: "PDF_REDACT_IMAGE_NONE | 0 ignores, and PDF_REDACT_IMAGE_REMOVE | 1 completely removes images overlapping any redaction annotation."

### E5 · fact · 2026-12-06
Claim: Mode 3 skips invisible images, so an invisible image under a region can be kept by that mode (doc, PyMuPDF latest).
Source: https://pymupdf.readthedocs.io/en/latest/page.html
Quote: "Option PDF_REDACT_IMAGE_REMOVE_UNLESS_INVISIBLE | 3 only removes images that are actually visible."

### E6 · fact · 2026-12-06
Claim: The default for vector graphics is "remove if covered" (value 1), and the doc sentence says it removes any overlapping vector graphics (doc, PyMuPDF latest).
Source: https://pymupdf.readthedocs.io/en/latest/page.html
Quote: "The default PDF_REDACT_LINE_ART_REMOVE_IF_COVERED | 1 removes any overlapping vector graphics."

### E7 · fact · 2026-12-06
Claim: Default text removal is by character bounding box: any character whose box overlaps the rectangle is removed (doc, PyMuPDF latest).
Source: https://pymupdf.readthedocs.io/en/latest/page.html
Quote: "The default PDF_REDACT_TEXT_REMOVE | 0 removes all characters whose boundary box overlaps any redaction rectangle."

### E8 · fact · 2026-12-06
Claim: A redact annotation only marks an area; it is a marker for content to be removed (doc, PyMuPDF latest).
Source: https://pymupdf.readthedocs.io/en/latest/page.html
Quote: "A redaction annotation identifies an area whose content should be removed from the document."

### E9 · fact · 2026-12-06
Claim: Redaction is a two-step flow: add annotation (visible preview), then apply_redactions does the removal (doc, PyMuPDF latest).
Source: https://pymupdf.readthedocs.io/en/latest/page.html
Quote: "It makes visible what will be removed in the subsequent step, Page.apply_redactions() ."

## Q3 · Document.scrub() and save()

### E10 · fact · 2026-12-06
Claim: scrub() has a redact_images parameter whose default is 0, plus separate switches for links, form fields and reset_responses, all True by default (doc, PyMuPDF latest).
Source: https://pymupdf.readthedocs.io/en/latest/document.html
Quote: "redactions = True , redact_images = 0 , remove_links = True , reset_fields = True , reset_responses = True"

### E11 · fact · 2026-12-06
Claim: scrub() is described as removing "potentially" sensitive data, not a guarantee (doc, PyMuPDF latest).
Source: https://pymupdf.readthedocs.io/en/latest/document.html
Quote: "PDF only: Remove potentially sensitive data from the PDF."

### E12 · fact · 2026-12-06
Claim: scrub(hidden_text=True) removes OCRed text and invisible text, so on a scanned PDF it would also delete an OCR text layer (doc, PyMuPDF latest).
Source: https://pymupdf.readthedocs.io/en/latest/document.html
Quote: "Remove OCRed text and invisible text"

### E13 · fact · 2026-12-06
Claim: scrub(metadata=True) removes the standard (Info) metadata (doc, PyMuPDF latest).
Source: https://pymupdf.readthedocs.io/en/latest/document.html
Quote: "Remove PDF standard metadata."

### E14 · fact · 2026-12-06
Claim: scrub(xml_metadata=True) removes the XMP/XML metadata (doc, PyMuPDF latest).
Source: https://pymupdf.readthedocs.io/en/latest/document.html
Quote: "Remove XML metadata."

### E15 · fact · 2026-12-06
Claim: scrub(attached_files=True) clears content of FileAttachment annotations (doc, PyMuPDF latest).
Source: https://pymupdf.readthedocs.io/en/latest/document.html
Quote: "annotations and remove the file content."

### E16 · fact · 2026-12-06
Claim: scrub(embedded_files=True) removes embedded files (doc, PyMuPDF latest).
Source: https://pymupdf.readthedocs.io/en/latest/document.html
Quote: "Remove embedded files."

### E17 · fact · 2026-12-06
Claim: scrub(javascript=True) removes JavaScript sources (doc, PyMuPDF latest).
Source: https://pymupdf.readthedocs.io/en/latest/document.html
Quote: "Remove JavaScript sources."

### E18 · fact · 2026-12-06
Claim: save(garbage=3) removes duplicate objects; higher garbage levels do more clean-up (doc, PyMuPDF latest).
Source: https://pymupdf.readthedocs.io/en/latest/document.html
Quote: "Garbage option 3 of Document.save() will get rid of any duplicates."

### E19 · fact · 2026-12-06
Claim: Incremental save exists as a supported mode of save() (doc, PyMuPDF latest). The doc extract did not say what it keeps.
Source: https://pymupdf.readthedocs.io/en/latest/document.html
Quote: "changes become permanent only via save() (incremental save supported)."

### E20 · fact · 2026-12-06
Claim: The docs tie physical deletion of orphaned data (here after baking annotations) to garbage collection at save time (doc, PyMuPDF latest).
Source: https://pymupdf.readthedocs.io/en/latest/document.html
Quote: "will be lost and be removed on next garbage collection."

## Q10 · Licence

### E21 · fact · 2026-12-06
Claim: PyMuPDF and MuPDF are dual-licensed: open-source AGPL or a commercial licence (doc, PyMuPDF latest).
Source: https://pymupdf.readthedocs.io/en/latest/about.html
Quote: "PyMuPDF and MuPDF are now available under both, open-source AGPL and commercial license agreements."

### E22 · fact · 2026-12-06
Claim: If AGPL terms cannot be met, the vendor (Artifex) points to a commercial licence (doc, PyMuPDF latest).
Source: https://pymupdf.readthedocs.io/en/latest/about.html
Quote: "If you determine you cannot meet the requirements of the AGPL , please contact Artifex for more information regarding a commercial license."

## Notes for the decision (mine, not source claims)
- Note: E6 is internally unclear. The constant name says "if covered" (fully covered?), the sentence says "any overlapping". Together with the line-art bug in lens-L4 (E23), test vector removal with a real PDF before trusting it.
- Note: E7 means a bbox-overlap rule. Neighbouring characters can be removed too (over-redaction), and text hidden outside the rectangle but with a larger glyph box is a test case.
- Note: E12 and E3 interact. scrub(hidden_text) deletes OCR text, so run it before adding your own text layer or expect to re-OCR.
- Note: E19 and E20 do not prove that incremental save keeps old data. A save without incremental plus garbage>=3 is the safer default; confirm with a test (not verified here).

## Not covered (budget of 20 tool calls reached)
- Q1: limits of apply_redactions ("what it cannot do"): no sentence found. Not verified: text inside Form XObjects, Type3 fonts, annotation/field content, OCG layers, and what PDF_REDACT_LINE_ART_NONE / TEXT_NONE are.
- Q3: what scrub() really does for redact_images, reset_fields, remove_links, clean_pages, thumbnails; incremental save keeping old objects (not confirmed).
- Q3b Adobe Sanitize/Remove Hidden Information item list: not fetched.
- Q4 PDF incremental updates (PDF Association / spec): not fetched.
- Q8 Presidio (offline, spaCy model install, entity types, accuracy disclaimer): the home page had no sentence with "guarantee"; nothing else fetched.
- Q9 OCRmyPDF (--skip-text / --redo-ocr / --force-ocr, licence): not fetched.
- Q10 pikepdf (MPL-2.0) and pypdfium2 licences: not fetched.
