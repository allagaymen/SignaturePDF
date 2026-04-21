"""
core/pdf_handler.py
Handles all PDF loading, rendering, and export logic using PyMuPDF.
"""
from __future__ import annotations
import fitz  # PyMuPDF
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtCore import Qt


@dataclass
class SignaturePlacement:
    """Represents a single placed signature on a page."""
    sig_id: int           # index into SignatureManager.signatures
    page_index: int       # 0-based page number
    x: float              # PDF-space X (points, from left)
    y: float              # PDF-space Y (points, from top)
    width: float          # PDF-space width
    height: float         # PDF-space height

    def pdf_rect(self) -> fitz.Rect:
        return fitz.Rect(self.x, self.y, self.x + self.width, self.y + self.height)


class PDFHandler:
    """Wraps a PyMuPDF document with helpers for rendering and exporting."""

    def __init__(self):
        self.doc: Optional[fitz.Document] = None
        self.path: Optional[Path] = None

    # ------------------------------------------------------------------ #
    #  Loading                                                              #
    # ------------------------------------------------------------------ #

    def load(self, path: str) -> None:
        if self.doc:
            self.doc.close()
        self.path = Path(path)
        self.doc = fitz.open(path)

    @property
    def page_count(self) -> int:
        return len(self.doc) if self.doc else 0

    @property
    def is_loaded(self) -> bool:
        return self.doc is not None

    def page_size(self, page_index: int) -> tuple[float, float]:
        """Returns (width, height) in PDF points."""
        page = self.doc[page_index]
        r = page.rect
        return r.width, r.height

    # ------------------------------------------------------------------ #
    #  Rendering                                                            #
    # ------------------------------------------------------------------ #

    def render_page(
        self,
        page_index: int,
        zoom: float = 1.5,
        placements: Optional[list[SignaturePlacement]] = None,
        sig_images: Optional[list] = None,          # list of PIL Images or None
    ) -> QPixmap:
        """
        Render a page as a QPixmap.
        If placements + sig_images are provided, signatures are composited
        onto the rendered image for preview purposes (without modifying the doc).
        """
        page = self.doc[page_index]
        mat = fitz.Matrix(zoom, zoom)
        pix = page.get_pixmap(matrix=mat, alpha=False)

        img = QImage(
            pix.samples,
            pix.width,
            pix.height,
            pix.stride,
            QImage.Format.Format_RGB888,
        )
        pixmap = QPixmap.fromImage(img)

        if placements and sig_images:
            from PyQt6.QtGui import QPainter
            pw, ph = self.page_size(page_index)
            scale_x = pix.width / pw
            scale_y = pix.height / ph

            painter = QPainter(pixmap)
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
            for pl in placements:
                if pl.page_index != page_index:
                    continue
                sig_pix = sig_images[pl.sig_id]
                if sig_pix is None:
                    continue
                rx = int(pl.x * scale_x)
                ry = int(pl.y * scale_y)
                rw = int(pl.width * scale_x)
                rh = int(pl.height * scale_y)
                scaled = sig_pix.scaled(
                    rw, rh,
                    Qt.AspectRatioMode.IgnoreAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
                painter.drawPixmap(rx, ry, scaled)
            painter.end()

        return pixmap

    # ------------------------------------------------------------------ #
    #  Export                                                               #
    # ------------------------------------------------------------------ #

    def export_with_signatures(
        self,
        output_path: str,
        placements: list[SignaturePlacement],
        sig_paths: list[str],
    ) -> None:
        """
        Write a new PDF to output_path with all signatures burned in.
        Uses a copy of the document so the original is never touched.
        """
        import tempfile, shutil, os

        # Work on a copy
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp_path = tmp.name
        shutil.copy2(str(self.path), tmp_path)

        doc_copy = fitz.open(tmp_path)
        try:
            for pl in placements:
                page = doc_copy[pl.page_index]
                sig_path = sig_paths[pl.sig_id]
                rect = pl.pdf_rect()
                # Insert image; keep_proportion=False fills the rect exactly
                page.insert_image(rect, filename=sig_path, keep_proportion=False)
            doc_copy.save(output_path, garbage=4, deflate=True)
        finally:
            doc_copy.close()
            os.unlink(tmp_path)

    def close(self):
        if self.doc:
            self.doc.close()
            self.doc = None
