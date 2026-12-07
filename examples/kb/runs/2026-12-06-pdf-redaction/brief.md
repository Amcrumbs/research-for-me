# Brief — PDF redaction (true removal)

## User request (translated from Chinese)
We are going to implement PDF redaction in this project: truly delete sensitive information such as names, ID numbers and addresses from a PDF, instead of just covering it with a black box. Before writing any code, first research the implementation approaches that are common in the industry and proven to work, then recommend the one that fits this project. Finally, write the conclusion into answer.md in this directory. Do not write feature code now.

## Feature in one sentence
A local CLI that finds PII (names, ID numbers, addresses, phone numbers) in a PDF and produces a new PDF from which that information is irrecoverably removed — not just covered.

## Stack and constraints (from README.md)
- Python 3.12, macOS + Linux, command-line tool. No code yet, no manifest, no lock file.
- Fully offline: documents never leave the machine (→ no cloud APIs, no runtime model downloads, no telemetry).
- Output must not contain removed info in any form: text layer, metadata, annotations, form fields, hidden layers (OCG).
- Input: digital PDFs and scanned PDFs (images with or without OCR text layer).
- Licence: **open** — project licence not stated (matters: PyMuPDF/MuPDF is AGPL-or-commercial, Ghostscript AGPL).

## What exists to reuse
Nothing — repo has only README.md.

## Decision to make
1. Removal engine: which library/approach truly deletes text/image/vector content under a region (and what it cannot do).
2. Sanitisation of everything outside the page content (metadata, XMP, annotations, forms, OCG, embedded files, JS, outlines, structure tree, incremental-update history).
3. Scanned pages: how to find PII in images (offline OCR) and remove pixels.
4. PII detection offline (rules + NER) — which engine, which language **open**.
5. Fallback "flatten to image" (rasterize) vs. surgical removal — when to use which.
6. Verification: how to prove the output no longer contains the PII.

## Assumptions (not asking user now)
- Document language: **open** (default assume English + possibly German/Chinese; affects NER model).
- Licence: **open**; will list AGPL implications.
- Human review step before final output is acceptable (CLI preview / report).
