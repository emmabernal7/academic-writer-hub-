---
name: pdfcraft
description: >-
  Read, inspect, render, extract text, OCR, annotate, redact, organize, combine,
  split, fill forms, encrypt, audit, and edit PDF files using the local portable
  PdfCraft installation (`pdfcraft-cli.exe` / `pdfcraft.exe`) and its `pdfcraft`
  MCP server. Use whenever the user asks to work with existing PDF files, run OCR
  on scanned PDFs, audit faux redactions, merge/split/rotate/extract PDF pages,
  fill PDF forms, add comments/highlights, or open a PDF in PdfCraft.
---

# PdfCraft (Local Portable Installation & MCP)

Local installation directory:
`<PDFCRAFT_DIR>`

- **CLI & MCP binary:** `<PDFCRAFT_DIR>\pdfcraft-cli.exe`
- **Desktop GUI binary:** `<PDFCRAFT_DIR>\pdfcraft.exe`
- **Built-in OCR models:** `<PDFCRAFT_DIR>\models\` (`text-detection.onnx`, `text-recognition.onnx`)

## 1. Preferred Mode: `pdfcraft` MCP Server

When the `pdfcraft` MCP server is connected (configured globally with `mcp --compact`), prefer calling its MCP tools for interactive multi-step inspection and editing:

1. **Open a document first:** call `doc_open` with `path` (and optional `password`) to obtain a numeric `doc` id. Page numbers are **1-based**.
2. **Inspect & read:**
   - `doc_info` / `doc_inspect` — metadata, page sizes/labels, bookmarks, annotations, form fields, links, layers, attachments, fonts, security, repair notes.
   - `render_preview` / `page_render` — render a page to PNG (bounded preview or custom DPI up to 600).
   - Use `tool_search` (by `query`, `category`, or exact `name`) to discover any additional tool (`text`, `page`, `form`, `comment`, `redact`, `ocr`, `bookmark`, `layer`, `security`, etc.) and run it with `tool_call`.
3. **Undo & atomic saving:**
   - Edits stay in memory and are undoable with `edit_undo` until `doc_save` is called.
   - `doc_save` in place writes an **incremental update** (preserving original bytes and valid signatures); saving to a new `path` (or `full: true`) performs a full atomic rewrite.
   - Always close documents with `doc_close` when finished.

## 2. Direct CLI Mode (`pdfcraft-cli.exe`)

Use `pdfcraft-cli.exe` via PowerShell for quick one-shot tasks, batch pipelines, redaction audits, or when the MCP server has not been refreshed yet:

```powershell
$pdfcraft = "<PDFCRAFT_DIR>\pdfcraft-cli.exe"

# Inspect structure & metadata as JSON (includes PDF/A, PDF/UA)
& $pdfcraft info "file.pdf"

# Extract text in reading order (optional --page N)
& $pdfcraft text "file.pdf" --page 1

# Render a page to PNG/JPG/TIF/PAM
& $pdfcraft render "file.pdf" --page 1 --dpi 150 --out "page1.png"

# Page operations (options execute in order)
& $pdfcraft edit "in.pdf" --out "out.pdf" --rotate 1,2:90 --delete 5 --move 4:1 --title "Updated"

# Combine, extract, split
& $pdfcraft combine "a.pdf" "b.pdf" --out "combined.pdf"
& $pdfcraft extract "in.pdf" --pages 1,3,5-8 --out "subset.pdf"
& $pdfcraft split   "in.pdf" --every 10 --out-dir "parts"

# Audit for faux/insecure redactions (exits non-zero if found)
& $pdfcraft audit "file.pdf"

# Batch OCR / convert / optimize
& $pdfcraft batch "folder" --steps ocr,optimize --out-dir "out" --language es --dpi 300

# Discover or run any headless automation tool / JSON script
& $pdfcraft tools
& $pdfcraft run text_find doc=1 query=invoice
& $pdfcraft run --script steps.json --report
```

## 3. Desktop GUI & Live UI Automation (`pdfcraft.exe`)

- Open a PDF in the desktop viewer:
  ```powershell
  Start-Process "<PDFCRAFT_DIR>\pdfcraft.exe" -ArgumentList '"C:\path\to\file.pdf"'
  ```
- Optional `--two-paged` flag opens in noncontinuous two-page view.
- For automated GUI inspection/control, launch with `--control "$env:USERPROFILE\.pdfcraft-control.json"` and drive it with `pdfcraft-cli.exe ui --control "$env:USERPROFILE\.pdfcraft-control.json" <method>`.

## 4. Verification

After editing, combining, splitting, or redacting a PDF:
1. Run `info` (or `doc_info`) to confirm page count and metadata.
2. For redactions, run `audit` to verify no underlying text remains behind redaction boxes.
3. Render affected pages (`render` / `render_preview`) when visual layout accuracy matters.
