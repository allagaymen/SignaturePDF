"""
ui/main_window.py
Fenêtre principale — interface entièrement en français.
Nouveau flux multi-pages :
  1. Placer la signature manuellement sur la page courante (position + taille libres).
  2. Cliquer « Appliquer sur plusieurs pages » → dialogue de choix de pages.
  3. La position/taille définie manuellement est recopiée sur toutes les pages choisies.
"""
from __future__ import annotations
import os
from pathlib import Path
from typing import Optional

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QToolBar, QStatusBar, QLabel, QFileDialog,
    QMessageBox, QSplitter,
)
from PyQt6.QtGui import QAction, QKeySequence, QPixmap
from PyQt6.QtCore import Qt, QSize

from core import PDFHandler, SignatureManager, SignaturePlacement
from ui.pdf_canvas import PDFCanvas
from ui.sidebar import Sidebar
from ui.placement_dialog import ApplyToPagesDialog


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Signature PDF")
        self.resize(1200, 820)

        self._pdf  = PDFHandler()
        self._sigs = SignatureManager()

        self._placements: dict[int, SignaturePlacement] = {}
        self._next_placement_id = 0
        self._current_page = 0

        self._build_ui()
        self._build_toolbar()
        self._build_status_bar()
        self._connect_signals()
        self._update_actions()

    # ================================================================== #
    #  Construction de l'interface                                          #
    # ================================================================== #

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self._splitter = QSplitter(Qt.Orientation.Horizontal)

        self._sidebar = Sidebar()
        self._splitter.addWidget(self._sidebar)

        self._canvas = PDFCanvas()
        self._splitter.addWidget(self._canvas)

        self._splitter.setStretchFactor(0, 0)
        self._splitter.setStretchFactor(1, 1)
        self._splitter.setSizes([200, 1000])

        root.addWidget(self._splitter)

    def _build_toolbar(self):
        tb = QToolBar("Barre d'outils")
        tb.setMovable(False)
        tb.setIconSize(QSize(18, 18))
        tb.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.addToolBar(tb)

        self._act_open = QAction("📄  Ouvrir PDF", self)
        self._act_open.setShortcut(QKeySequence("Ctrl+O"))
        self._act_open.setToolTip("Ouvrir un fichier PDF (Ctrl+O)")
        self._act_open.triggered.connect(self._on_open_pdf)
        tb.addAction(self._act_open)

        tb.addSeparator()

        self._act_sig = QAction("✍  Ajouter signature", self)
        self._act_sig.setShortcut(QKeySequence("Ctrl+I"))
        self._act_sig.setToolTip("Charger une image de signature (Ctrl+I)")
        self._act_sig.triggered.connect(self._on_add_signature)
        tb.addAction(self._act_sig)

        # Nouveau bouton : appliquer la signature déjà placée sur plusieurs pages
        self._act_multiplace = QAction("📋  Appliquer sur plusieurs pages…", self)
        self._act_multiplace.setToolTip(
            "Répliquer la dernière signature placée sur d'autres pages\n"
            "(positionnez d'abord la signature manuellement sur la page courante)"
        )
        self._act_multiplace.triggered.connect(self._on_multiplace)
        tb.addAction(self._act_multiplace)

        tb.addSeparator()

        self._act_undo = QAction("↩  Annuler", self)
        self._act_undo.setShortcut(QKeySequence("Ctrl+Z"))
        self._act_undo.setToolTip("Annuler le dernier placement (Ctrl+Z)")
        self._act_undo.triggered.connect(self._on_undo)
        tb.addAction(self._act_undo)

        tb.addSeparator()

        self._act_zin = QAction("🔍+", self)
        self._act_zin.setShortcut(QKeySequence("Ctrl+="))
        self._act_zin.setToolTip("Zoom avant (Ctrl++)")
        self._act_zin.triggered.connect(self._canvas.zoom_in)
        tb.addAction(self._act_zin)

        self._act_zout = QAction("🔍−", self)
        self._act_zout.setShortcut(QKeySequence("Ctrl+-"))
        self._act_zout.setToolTip("Zoom arrière (Ctrl+-)")
        self._act_zout.triggered.connect(self._canvas.zoom_out)
        tb.addAction(self._act_zout)

        self._act_zfit = QAction("⊡  Ajuster", self)
        self._act_zfit.setShortcut(QKeySequence("Ctrl+0"))
        self._act_zfit.setToolTip("Ajuster la page à la fenêtre (Ctrl+0)")
        self._act_zfit.triggered.connect(self._canvas.zoom_fit)
        tb.addAction(self._act_zfit)

        tb.addSeparator()

        self._act_export = QAction("💾  Exporter PDF", self)
        self._act_export.setShortcut(QKeySequence("Ctrl+S"))
        self._act_export.setToolTip("Exporter le PDF signé (Ctrl+S)")
        self._act_export.triggered.connect(self._on_export)
        tb.addAction(self._act_export)

    def _build_status_bar(self):
        sb = QStatusBar()
        self.setStatusBar(sb)
        self._lbl_file   = QLabel("Aucun fichier chargé")
        self._lbl_page   = QLabel("")
        self._lbl_coords = QLabel("")
        self._lbl_mode   = QLabel("")
        self._lbl_mode.setStyleSheet("color: #a6e3a1; font-weight: bold;")

        sb.addWidget(self._lbl_file)
        sb.addPermanentWidget(self._lbl_mode)
        sb.addPermanentWidget(self._lbl_coords)
        sb.addPermanentWidget(self._lbl_page)

    # ================================================================== #
    #  Connexion des signaux                                                #
    # ================================================================== #

    def _connect_signals(self):
        self._sidebar.page_selected.connect(self._navigate_to)
        self._sidebar.sig_place_clicked.connect(self._enter_place_mode)
        self._sidebar.sig_remove_clicked.connect(self._remove_signature)
        self._canvas.placement_changed.connect(self._on_placement_changed)
        self._canvas.clicked_coords.connect(self._on_coords)

    # ================================================================== #
    #  Chargement PDF                                                        #
    # ================================================================== #

    def _on_open_pdf(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Ouvrir un PDF", "", "Fichiers PDF (*.pdf)"
        )
        if not path:
            return
        try:
            self._pdf.load(path)
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Impossible d'ouvrir le PDF :\n{e}")
            return

        self._placements.clear()
        self._next_placement_id = 0
        self._canvas.clear_page()
        self._sigs.clear()
        self._sidebar.clear_signatures()

        thumbs = []
        for i in range(self._pdf.page_count):
            pix = self._pdf.render_page(i, zoom=0.5)
            thumbs.append(pix)
        self._sidebar.populate_pages(thumbs)

        self._navigate_to(0)
        self._lbl_file.setText(f"📄  {Path(path).name}")
        self._update_actions()
        self.statusBar().showMessage(
            f"Chargé : {self._pdf.page_count} page(s)", 3000
        )

    # ================================================================== #
    #  Navigation                                                           #
    # ================================================================== #

    def _navigate_to(self, page_index: int):
        if not self._pdf.is_loaded:
            return
        self._current_page = page_index
        self._refresh_canvas()
        self._lbl_page.setText(
            f"Page {page_index + 1} / {self._pdf.page_count}"
        )
        self._sidebar.set_current_page(page_index)

    def _refresh_canvas(self):
        idx = self._current_page
        pw, ph = self._pdf.page_size(idx)
        pix = self._pdf.render_page(idx, zoom=1.5)
        self._canvas.show_page(pix, pw, ph)
        self._canvas.clear_sig_items()
        for pid, pl in self._placements.items():
            if pl.page_index == idx:
                self._add_sig_item_to_canvas(pid, pl)

    def _add_sig_item_to_canvas(self, placement_id: int, pl: SignaturePlacement):
        sig_pix = self._sigs.get_pixmap(pl.sig_id)
        if sig_pix is None:
            return
        pw, ph = self._pdf.page_size(pl.page_index)
        pix_w = getattr(self._canvas, '_pix_w', 800)
        pix_h = getattr(self._canvas, '_pix_h', 1000)
        sx = pl.x      / pw * pix_w
        sy = pl.y      / ph * pix_h
        sw = pl.width  / pw * pix_w
        sh = pl.height / ph * pix_h
        self._canvas.add_sig_item(placement_id, sig_pix, sx, sy, sw, sh)

    # ================================================================== #
    #  Chargement de signature                                              #
    # ================================================================== #

    def _on_add_signature(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Charger une signature", "",
            "Images (*.png *.jpg *.jpeg *.bmp *.webp)"
        )
        if not path:
            return
        try:
            sid = self._sigs.load(path)
        except ValueError as e:
            QMessageBox.warning(self, "Image invalide", str(e))
            return
        sig = self._sigs.signatures[sid]
        self._sidebar.add_signature(sig.pixmap, sig.name, sid)
        self.statusBar().showMessage(
            f"Signature « {sig.name} » chargée", 2000
        )
        self._enter_place_mode(sid)

    def _remove_signature(self, sig_id: int):
        to_del = [pid for pid, pl in self._placements.items()
                  if pl.sig_id == sig_id]
        for pid in to_del:
            self._canvas.remove_sig_item(pid)
            del self._placements[pid]
        self._sigs.remove(sig_id)
        self._sidebar.remove_signature(sig_id)
        self.statusBar().showMessage("Signature supprimée", 2000)

    # ================================================================== #
    #  Placement                                                            #
    # ================================================================== #

    def _enter_place_mode(self, sig_id: int):
        if not self._pdf.is_loaded:
            QMessageBox.information(self, "Aucun PDF",
                                    "Veuillez d'abord ouvrir un PDF.")
            return
        self._lbl_mode.setText(
            "✚ Cliquez sur le PDF pour placer la signature  [Échap pour annuler]"
        )
        self._canvas.enter_place_mode(
            sig_id,
            lambda sx, sy: self._place_sig(sig_id, sx, sy)
        )

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self._canvas.exit_place_mode()
            self._lbl_mode.setText("")
        super().keyPressEvent(event)

    def _place_sig(self, sig_id: int, scene_x: float, scene_y: float):
        """Appelé par le canvas lors du clic de placement."""
        self._lbl_mode.setText("")
        if not hasattr(self._canvas, '_pix_w'):
            return
        pw, ph = self._pdf.page_size(self._current_page)
        pix_w  = self._canvas._pix_w
        pix_h  = self._canvas._pix_h

        sig = self._sigs.signatures[sig_id]
        sig_w_pct = 0.20
        sig_h_pct = sig_w_pct * (sig.native_h / max(sig.native_w, 1))
        pdf_w = pw * sig_w_pct
        pdf_h = ph * sig_h_pct
        pdf_x = scene_x / pix_w * pw
        pdf_y = scene_y / pix_h * ph

        pl = SignaturePlacement(
            sig_id=sig_id,
            page_index=self._current_page,
            x=pdf_x, y=pdf_y,
            width=pdf_w, height=pdf_h,
        )
        pid = self._next_placement_id
        self._next_placement_id += 1
        self._placements[pid] = pl
        self._add_sig_item_to_canvas(pid, pl)

        self.statusBar().showMessage(
            "Signature placée — glissez pour repositionner, "
            "tirez le coin vert pour redimensionner", 4000
        )

    # ================================================================== #
    #  Application sur plusieurs pages                                      #
    # ================================================================== #

    def _on_multiplace(self):
        """
        Flux :
          1. L'utilisateur a déjà placé (et ajusté) une signature sur la page courante.
          2. On récupère la DERNIÈRE signature placée sur cette page comme référence.
          3. On affiche le dialogue de choix de pages.
          4. On clone le placement (même position PDF relative, même taille) sur chaque page choisie.
        """
        if not self._pdf.is_loaded:
            QMessageBox.information(self, "Aucun PDF",
                                    "Veuillez d'abord ouvrir un PDF.")
            return

        # Synchroniser les positions canvas → placements avant tout
        for pid in list(self._placements.keys()):
            coords = self._canvas.get_placement_pdf_coords(pid)
            if coords:
                x, y, w, h = coords
                self._placements[pid].x = x
                self._placements[pid].y = y
                self._placements[pid].width  = w
                self._placements[pid].height = h

        # Trouver les placements sur la page courante
        current_pids = [
            pid for pid, pl in self._placements.items()
            if pl.page_index == self._current_page
        ]
        if not current_pids:
            QMessageBox.information(
                self,
                "Aucune signature sur cette page",
                "Placez d'abord une signature sur la page courante,\n"
                "puis ajustez sa position et sa taille.\n\n"
                "Ensuite cliquez à nouveau sur « Appliquer sur plusieurs pages »."
            )
            return

        # Prendre le dernier placement de la page courante comme référence
        ref_pid = max(current_pids)
        ref_pl  = self._placements[ref_pid]

        # Proportions relatives (% de la page de référence)
        ref_pw, ref_ph = self._pdf.page_size(ref_pl.page_index)
        x_pct = ref_pl.x      / ref_pw
        y_pct = ref_pl.y      / ref_ph
        w_pct = ref_pl.width  / ref_pw
        h_pct = ref_pl.height / ref_ph

        dlg = ApplyToPagesDialog(
            self._pdf.page_count, self._current_page, self
        )
        pages = dlg.get_pages()
        if pages is None:
            return
        if not pages:
            QMessageBox.warning(self, "Aucune page",
                                "Aucune page valide sélectionnée.")
            return

        applied = 0
        for page_idx in pages:
            # Ne pas dupliquer sur la page de référence (déjà placé)
            if page_idx == ref_pl.page_index:
                applied += 1
                continue
            pw, ph = self._pdf.page_size(page_idx)
            pl = SignaturePlacement(
                sig_id=ref_pl.sig_id,
                page_index=page_idx,
                x=x_pct * pw,
                y=y_pct * ph,
                width=w_pct  * pw,
                height=h_pct * ph,
            )
            pid = self._next_placement_id
            self._next_placement_id += 1
            self._placements[pid] = pl
            applied += 1

        self._refresh_canvas()
        self.statusBar().showMessage(
            f"Signature appliquée sur {applied} page(s)", 3000
        )

    # ================================================================== #
    #  Synchronisation canvas ↔ placements                                 #
    # ================================================================== #

    def _on_placement_changed(self, pid_signal: int):
        if pid_signal < 0:
            real_pid = -pid_signal - 1
            self._placements.pop(real_pid, None)
            return
        pid = pid_signal
        if pid not in self._placements:
            return
        coords = self._canvas.get_placement_pdf_coords(pid)
        if coords:
            x, y, w, h = coords
            self._placements[pid].x = x
            self._placements[pid].y = y
            self._placements[pid].width  = w
            self._placements[pid].height = h

    def _on_undo(self):
        current_page_pids = [
            pid for pid, pl in self._placements.items()
            if pl.page_index == self._current_page
        ]
        if not current_page_pids:
            return
        last_pid = max(current_page_pids)
        self._canvas.remove_sig_item(last_pid)
        del self._placements[last_pid]
        self.statusBar().showMessage("Dernier placement annulé", 2000)

    # ================================================================== #
    #  Export                                                               #
    # ================================================================== #

    def _on_export(self):
        if not self._pdf.is_loaded:
            QMessageBox.information(self, "Aucun PDF",
                                    "Veuillez d'abord ouvrir un PDF.")
            return
        if not self._placements:
            QMessageBox.information(self, "Aucune signature",
                                    "Aucune signature n'a encore été placée.")
            return

        # Synchroniser toutes les positions avant export
        for pid in list(self._placements.keys()):
            coords = self._canvas.get_placement_pdf_coords(pid)
            if coords:
                x, y, w, h = coords
                self._placements[pid].x = x
                self._placements[pid].y = y
                self._placements[pid].width  = w
                self._placements[pid].height = h

        stem    = Path(self._pdf.path).stem
        default = str(Path(self._pdf.path).parent / f"{stem}_signé.pdf")
        out_path, _ = QFileDialog.getSaveFileName(
            self, "Enregistrer le PDF signé", default, "Fichiers PDF (*.pdf)"
        )
        if not out_path:
            return

        sig_paths  = [s.path for s in self._sigs.signatures]
        placements = list(self._placements.values())

        try:
            self._pdf.export_with_signatures(out_path, placements, sig_paths)
        except Exception as e:
            QMessageBox.critical(self, "Échec de l'export", str(e))
            return

        QMessageBox.information(
            self, "Export réussi",
            f"PDF signé enregistré ici :\n{out_path}"
        )
        self.statusBar().showMessage(f"Exporté : {out_path}", 5000)

    # ================================================================== #
    #  Divers                                                               #
    # ================================================================== #

    def _on_coords(self, x: float, y: float):
        self._lbl_coords.setText(f"x={x:.1f}  y={y:.1f} pt  ")

    def _update_actions(self):
        loaded = self._pdf.is_loaded
        for act in (self._act_sig, self._act_multiplace, self._act_export,
                    self._act_undo, self._act_zin, self._act_zout, self._act_zfit):
            act.setEnabled(loaded)

    def closeEvent(self, event):
        self._pdf.close()
        super().closeEvent(event)
