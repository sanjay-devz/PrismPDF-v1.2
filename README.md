# PrismPDF — Student PDF Studio

A responsive, student-friendly PDF and study document toolkit built around the **PrismPDF** Stitch design system.

## Features

- **Merge PDFs** — Combine lecture slides, notes, and readings via Poppler (`pdfunite`).
- **Edit PDFs** — Inspect real page previews, reorder, rotate, delete pages, and stamp study highlights or margin notes.
- **Compress PDFs** — Shrink large PDFs using Ghostscript (`screen`, `ebook`, `printer` presets) with real before/after size metrics.
- **Images to PDF** — Bundle PNG, JPG, or WEBP scans into A4, Letter, or fit-to-image PDFs via Pillow.
- **PDF to images** — Export PDF pages as PNG or JPG at selectable DPI, with per-page previews and `.zip` download.
- **Word to PDF / Slides to PDF / PDF to Word** — Complete upload, options, and validation workflows wired to backend integration endpoints (`/api/tools/word-to-pdf`, `/api/tools/slides-to-pdf`, `/api/tools/pdf-to-word`). Uses LibreOffice (`soffice`) or `pdf2docx` when installed, and clearly reports the required integration point when unconfigured (plus plain-text `.txt` extraction via `pdftotext`).

## Quick Start

```bash
python3 server.py
```

Open `http://127.0.0.1:8000` in your browser.

## Deploy to Vercel

Import this repository into Vercel and deploy with the default project settings.
The `vercel.json` rewrite sends the frontend and API routes through the Python
function in `api/index.py`.

Vercel functions have temporary local storage, so uploaded and generated files
are not durable and may not be available to a later function invocation. The
serverless request size limit is also lower than the local server's 100 MB
upload limit. PDF features that require system executables such as Poppler,
Ghostscript, or LibreOffice need a runtime that provides those packages; use
the local server or deploy the processing API separately for those workflows.

## Run Tests

```bash
python3 -m unittest -v tests/test_app.py
```
