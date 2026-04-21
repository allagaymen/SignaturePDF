"""
ui/placement_dialog.py
Dialogue : choisir sur quelles pages appliquer une signature
déjà positionnée manuellement sur la page courante.
"""
from __future__ import annotations
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QRadioButton, QButtonGroup, QLineEdit,
    QPushButton, QGroupBox, QSpinBox, QFormLayout,
    QDialogButtonBox, QFrame,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class ApplyToPagesDialog(QDialog):
    """
    Demande sur quelles pages répliquer la signature
    (en conservant exactement la position et la taille définies manuellement).
    """

    def __init__(self, page_count: int, current_page: int, parent=None):
        super().__init__(parent)
        self.page_count   = page_count
        self.current_page = current_page
        self.setWindowTitle("Appliquer sur plusieurs pages")
        self.setMinimumWidth(400)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        info = QLabel(
            "La signature a été positionnée manuellement sur la page actuelle.\n"
            "Sélectionnez les pages sur lesquelles l'appliquer avec la même position."
        )
        info.setWordWrap(True)
        info.setStyleSheet("color: #a6adc8; font-size: 12px;")
        layout.addWidget(info)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("background-color: #313244; max-height:1px;")
        layout.addWidget(sep)

        grp = QGroupBox("Appliquer sur")
        grp_layout = QVBoxLayout(grp)
        grp_layout.setSpacing(8)

        self._rb_group = QButtonGroup(self)
        self._rb_all  = QRadioButton("Toutes les pages")
        self._rb_last = QRadioButton("Dernière page uniquement")
        self._rb_cur  = QRadioButton(f"Page courante seulement (page {self.current_page + 1})")
        self._rb_spec = QRadioButton("Pages spécifiques :")
        self._rb_all.setChecked(True)

        self._rb_group.addButton(self._rb_all,  0)
        self._rb_group.addButton(self._rb_last, 1)
        self._rb_group.addButton(self._rb_cur,  2)
        self._rb_group.addButton(self._rb_spec, 3)

        self._pages_edit = QLineEdit()
        self._pages_edit.setPlaceholderText("ex : 1,3,5-7")
        self._pages_edit.setEnabled(False)
        self._rb_spec.toggled.connect(self._pages_edit.setEnabled)

        spec_row = QHBoxLayout()
        spec_row.addWidget(self._rb_spec)
        spec_row.addWidget(self._pages_edit)

        grp_layout.addWidget(self._rb_all)
        grp_layout.addWidget(self._rb_last)
        grp_layout.addWidget(self._rb_cur)
        grp_layout.addLayout(spec_row)
        layout.addWidget(grp)

        btns = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok |
            QDialogButtonBox.StandardButton.Cancel
        )
        btns.button(QDialogButtonBox.StandardButton.Ok).setText("Appliquer")
        btns.button(QDialogButtonBox.StandardButton.Cancel).setText("Annuler")
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

    def get_pages(self) -> list[int] | None:
        if self.exec() != QDialog.DialogCode.Accepted:
            return None
        mode = self._rb_group.checkedId()
        if mode == 0:
            return list(range(self.page_count))
        elif mode == 1:
            return [self.page_count - 1]
        elif mode == 2:
            return [self.current_page]
        else:
            pages = self._parse_pages(self._pages_edit.text())
            return pages if pages else None

    def _parse_pages(self, text: str) -> list[int]:
        pages = set()
        for part in text.split(","):
            part = part.strip()
            if "-" in part:
                a, _, b = part.partition("-")
                try:
                    for n in range(int(a), int(b) + 1):
                        pages.add(n - 1)
                except ValueError:
                    pass
            else:
                try:
                    pages.add(int(part) - 1)
                except ValueError:
                    pass
        return sorted(p for p in pages if 0 <= p < self.page_count)
