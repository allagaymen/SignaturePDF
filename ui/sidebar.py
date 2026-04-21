"""
ui/sidebar.py
Panneau gauche : miniatures de pages + liste de signatures.
"""
from __future__ import annotations
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QListWidget, QListWidgetItem, QPushButton,
    QSizePolicy, QFrame,
)
from PyQt6.QtGui import QPixmap, QIcon, QFont
from PyQt6.QtCore import Qt, pyqtSignal, QSize


THUMB_W   = 150   # largeur miniature affichée
THUMB_H   = 200   # hauteur miniature affichée
ITEM_W    = 170   # largeur de l'élément liste
ITEM_H    = 230   # hauteur de l'élément liste (miniature + numéro)
SIDEBAR_W = 200   # largeur totale du panneau


class PageThumbItem(QListWidgetItem):
    def __init__(self, pixmap: QPixmap, page_num: int):
        super().__init__()
        self.page_index = page_num - 1
        scaled = pixmap.scaled(
            THUMB_W, THUMB_H,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.setIcon(QIcon(scaled))
        self.setText(f"Page {page_num}")
        self.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setSizeHint(QSize(ITEM_W, ITEM_H))


class SigListItem(QListWidgetItem):
    def __init__(self, pixmap: QPixmap, name: str, sig_id: int):
        super().__init__()
        self.sig_id = sig_id
        scaled = pixmap.scaled(
            52, 52,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.setIcon(QIcon(scaled))
        self.setText(name)
        self.setSizeHint(QSize(SIDEBAR_W - 10, 64))


class Sidebar(QWidget):
    page_selected      = pyqtSignal(int)   # index de page
    sig_selected       = pyqtSignal(int)   # id signature
    sig_remove_clicked = pyqtSignal(int)   # id signature
    sig_place_clicked  = pyqtSignal(int)   # id signature — mode placement

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(SIDEBAR_W)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 8, 6, 8)
        layout.setSpacing(8)

        # ---- Section Pages ------------------------------------------- #
        lbl_pages = QLabel("PAGES")
        lbl_pages.setObjectName("sectionLabel")
        layout.addWidget(lbl_pages)

        self.page_list = QListWidget()
        self.page_list.setIconSize(QSize(THUMB_W, THUMB_H))
        self.page_list.setViewMode(QListWidget.ViewMode.ListMode)
        self.page_list.setFlow(QListWidget.Flow.TopToBottom)
        self.page_list.setUniformItemSizes(True)
        self.page_list.setSpacing(4)
        # Numéro de page en gras et plus visible
        font = QFont()
        font.setPointSize(10)
        font.setBold(True)
        self.page_list.setFont(font)
        self.page_list.currentRowChanged.connect(self._on_page_row_changed)
        layout.addWidget(self.page_list, 3)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("background-color: #313244; max-height: 1px;")
        layout.addWidget(sep)

        # ---- Section Signatures -------------------------------------- #
        lbl_sigs = QLabel("SIGNATURES")
        lbl_sigs.setObjectName("sectionLabel")
        layout.addWidget(lbl_sigs)

        self.sig_list = QListWidget()
        self.sig_list.setIconSize(QSize(48, 48))
        sig_font = QFont()
        sig_font.setPointSize(10)
        self.sig_list.setFont(sig_font)
        self.sig_list.currentRowChanged.connect(self._on_sig_row_changed)
        layout.addWidget(self.sig_list, 1)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(4)

        self.btn_place = QPushButton("✚  Placer")
        self.btn_place.setToolTip("Cliquer sur le PDF pour placer la signature sélectionnée")
        self.btn_place.clicked.connect(self._on_place_clicked)

        self.btn_remove_sig = QPushButton("✕")
        self.btn_remove_sig.setObjectName("deleteBtn")
        self.btn_remove_sig.setFixedWidth(34)
        self.btn_remove_sig.setToolTip("Supprimer la signature sélectionnée")
        self.btn_remove_sig.clicked.connect(self._on_remove_sig)

        btn_row.addWidget(self.btn_place)
        btn_row.addWidget(self.btn_remove_sig)
        layout.addLayout(btn_row)

    # ------------------------------------------------------------------ #

    def populate_pages(self, thumbnails: list[QPixmap]):
        self.page_list.clear()
        for i, pix in enumerate(thumbnails):
            item = PageThumbItem(pix, i + 1)
            self.page_list.addItem(item)
        if self.page_list.count():
            self.page_list.setCurrentRow(0)

    def set_current_page(self, index: int):
        self.page_list.setCurrentRow(index)

    def add_signature(self, pixmap: QPixmap, name: str, sig_id: int):
        item = SigListItem(pixmap, name, sig_id)
        self.sig_list.addItem(item)
        self.sig_list.setCurrentItem(item)

    def remove_signature(self, sig_id: int):
        for i in range(self.sig_list.count()):
            item = self.sig_list.item(i)
            if isinstance(item, SigListItem) and item.sig_id == sig_id:
                self.sig_list.takeItem(i)
                return

    def clear_signatures(self):
        self.sig_list.clear()

    def selected_sig_id(self) -> int | None:
        item = self.sig_list.currentItem()
        return item.sig_id if isinstance(item, SigListItem) else None

    # ------------------------------------------------------------------ #

    def _on_page_row_changed(self, row: int):
        if row >= 0:
            self.page_selected.emit(row)

    def _on_sig_row_changed(self, row: int):
        if row >= 0:
            item = self.sig_list.item(row)
            if isinstance(item, SigListItem):
                self.sig_selected.emit(item.sig_id)

    def _on_place_clicked(self):
        sid = self.selected_sig_id()
        if sid is not None:
            self.sig_place_clicked.emit(sid)

    def _on_remove_sig(self):
        sid = self.selected_sig_id()
        if sid is not None:
            self.sig_remove_clicked.emit(sid)
