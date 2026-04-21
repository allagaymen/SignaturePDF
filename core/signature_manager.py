"""
core/signature_manager.py
Manages loaded signature images and their metadata.
"""
from __future__ import annotations
from pathlib import Path
from dataclasses import dataclass
from typing import Optional

from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt


@dataclass
class Signature:
    path: str
    name: str
    pixmap: QPixmap          # full-res pixmap (for display)
    native_w: int
    native_h: int


class SignatureManager:
    """Holds a list of loaded signature images."""

    SUPPORTED = ("*.png", "*.jpg", "*.jpeg", "*.bmp", "*.webp")

    def __init__(self):
        self.signatures: list[Signature] = []

    def load(self, path: str) -> int:
        """Load a signature PNG/JPG; returns its index."""
        p = Path(path)
        pix = QPixmap(path)
        if pix.isNull():
            raise ValueError(f"Cannot load image: {path}")
        sig = Signature(
            path=path,
            name=p.stem,
            pixmap=pix,
            native_w=pix.width(),
            native_h=pix.height(),
        )
        self.signatures.append(sig)
        return len(self.signatures) - 1

    def remove(self, index: int) -> None:
        if 0 <= index < len(self.signatures):
            self.signatures.pop(index)

    def get_pixmap(self, index: int) -> Optional[QPixmap]:
        if 0 <= index < len(self.signatures):
            return self.signatures[index].pixmap
        return None

    def thumbnail(self, index: int, size: int = 80) -> QPixmap:
        pix = self.signatures[index].pixmap
        return pix.scaled(
            size, size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

    def count(self) -> int:
        return len(self.signatures)

    def __len__(self):
        return self.count()

    def clear(self):
        self.signatures.clear()
