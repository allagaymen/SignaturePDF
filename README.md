# PDF Signer — Desktop Application

A desktop app for placing PNG signatures on PDF pages with full drag-and-drop
positioning, resize support, multi-page placement and lossless PDF export.

---

## Features

| Feature | Details |
|---|---|
| PDF preview | Page-by-page rendering via PyMuPDF at full quality |
| Multiple signatures | Load as many PNG/JPG signatures as you need |
| Click-to-place | Click anywhere on the page to drop a signature |
| Drag & reposition | Move signatures freely after placement |
| Corner resize | Drag the green handle (bottom-right) to resize |
| Multi-page placement | Apply one signature to *all pages*, *last page*, or *specific pages* |
| Undo | Ctrl+Z removes the last placement on the current page |
| Delete key | Select a signature item and press Delete to remove it |
| Zoom | Ctrl+scroll, Ctrl++/- or toolbar buttons; Ctrl+0 to fit |
| Lossless export | New PDF written; original never touched |

---

## Quick Start

### 1 — Install dependencies

```bash
pip install -r requirements.txt
```

> **Python 3.10+ recommended.**  
> On Linux you may also need: `sudo apt install libxcb-cursor0`

### 2 — Run the app

```bash
python main.py
```

---

## Project Structure

```
pdf_signer/
├── main.py                  ← entry point
├── requirements.txt
├── README.md
├── core/
│   ├── __init__.py
│   ├── pdf_handler.py       ← PyMuPDF: rendering + export
│   └── signature_manager.py ← signature image loading
├── ui/
│   ├── __init__.py
│   ├── main_window.py       ← QMainWindow, toolbar, orchestration
│   ├── pdf_canvas.py        ← QGraphicsView: page display + interactive items
│   ├── sidebar.py           ← page thumbnails + signature list
│   └── placement_dialog.py  ← "place on which pages?" dialog
└── assets/                  ← put sample signatures here
```

---

## Workflow

1. **Open PDF** — `Ctrl+O` or toolbar button.
2. **Add Signature** — `Ctrl+I` to load a PNG.  
   The app immediately enters *click-to-place* mode (cursor turns to a crosshair).
3. **Click on the page** to drop the signature.
4. **Drag** the signature to reposition; **drag the green corner handle** to resize.
5. To place on **multiple pages** click *Place on Pages…* in the toolbar.
6. Navigate pages in the left sidebar or use the page list.
7. **Export** — `Ctrl+S`; choose an output path (original is never overwritten).

---

## Keyboard Shortcuts

| Shortcut | Action |
|---|---|
| `Ctrl+O` | Open PDF |
| `Ctrl+I` | Add signature image |
| `Ctrl+S` | Export signed PDF |
| `Ctrl+Z` | Undo last placement (current page) |
| `Ctrl+=` / `Ctrl+-` | Zoom in / out |
| `Ctrl+0` | Fit page to window |
| `Ctrl+Scroll` | Zoom under mouse |
| `Delete` | Delete selected signature item |
| `Esc` | Cancel click-to-place mode |

---

## Dependencies

| Library | Purpose |
|---|---|
| **PyQt6** | GUI framework |
| **PyMuPDF** (`fitz`) | PDF rendering and export |
| **Pillow** | Optional image processing |

---

## Notes

- Signature PNGs with **transparent backgrounds** render correctly on the PDF.
- The export uses `page.insert_image()` from PyMuPDF which preserves the original  
  PDF content and embeds images at the exact coordinates you specified.
- The app renders pages at 1.5× zoom internally for preview quality; exported  
  coordinates are always in PDF *points* (1 pt = 1/72 inch).
