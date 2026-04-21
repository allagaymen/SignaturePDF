"""
ui/pdf_canvas.py
QGraphicsView subclass that shows a PDF page and handles
interactive signature placement, dragging and resizing.
"""
from __future__ import annotations
import math
from typing import Optional, Callable

from PyQt6.QtWidgets import (
    QGraphicsView, QGraphicsScene, QGraphicsPixmapItem,
    QGraphicsRectItem, QGraphicsItem,
)
from PyQt6.QtGui import (
    QPixmap, QPen, QColor, QCursor, QPainter, QBrush,
)
from PyQt6.QtCore import Qt, QRectF, QPointF, pyqtSignal, QSizeF


HANDLE_SIZE = 10   # px, resize handle square
MIN_SIG_PX  = 20   # minimum rendered signature size


class SignatureItem(QGraphicsPixmapItem):
    """
    A draggable / resizable signature overlay on the canvas.
    """

    def __init__(self, pixmap: QPixmap, placement_id: int,
                 on_changed: Callable, parent=None):
        super().__init__(pixmap, parent)
        self.placement_id = placement_id
        self.on_changed = on_changed

        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
            QGraphicsItem.GraphicsItemFlag.ItemIsSelectable |
            QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges,
        )
        self.setTransformationMode(Qt.TransformationMode.SmoothTransformation)
        self.setCursor(QCursor(Qt.CursorShape.SizeAllCursor))

        # Resize handle (bottom-right corner)
        self._handle = ResizeHandle(self)
        self._update_handle()

        self._border = QGraphicsRectItem(self)
        self._border.setPen(QPen(QColor("#89b4fa"), 1.5, Qt.PenStyle.DashLine))
        self._border.setBrush(QBrush(Qt.BrushStyle.NoBrush))
        self._border.setRect(self.boundingRect())
        self._border.setFlag(QGraphicsItem.GraphicsItemFlag.ItemStacksBehindParent, False)

    # ------------------------------------------------------------------ #

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged:
            self._update_handle()
            self._border.setRect(self.boundingRect())
            self.on_changed(self.placement_id)
        return super().itemChange(change, value)

    def _update_handle(self):
        br = self.boundingRect()
        self._handle.setPos(br.right() - HANDLE_SIZE / 2,
                            br.bottom() - HANDLE_SIZE / 2)

    def resize_to(self, new_w: float, new_h: float):
        """Scale the pixmap to new_w × new_h (scene pixels)."""
        new_w = max(MIN_SIG_PX, new_w)
        new_h = max(MIN_SIG_PX, new_h)
        scaled = self.pixmap().scaled(
            int(new_w), int(new_h),
            Qt.AspectRatioMode.IgnoreAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.setPixmap(scaled)
        self._update_handle()
        self._border.setRect(self.boundingRect())
        self.on_changed(self.placement_id)

    def scene_rect(self) -> QRectF:
        return QRectF(self.pos(), QSizeF(self.pixmap().width(), self.pixmap().height()))


class ResizeHandle(QGraphicsRectItem):
    """Small square at bottom-right of SignatureItem for resizing."""

    def __init__(self, parent: SignatureItem):
        super().__init__(0, 0, HANDLE_SIZE, HANDLE_SIZE, parent)
        self.sig_item = parent
        self.setPen(QPen(QColor("#a6e3a1"), 1))
        self.setBrush(QBrush(QColor("#a6e3a1")))
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, False)
        self.setCursor(QCursor(Qt.CursorShape.SizeFDiagCursor))
        self.setAcceptedMouseButtons(Qt.MouseButton.LeftButton)
        self._dragging = False
        self._start_pos: Optional[QPointF] = None
        self._start_size: Optional[tuple[float, float]] = None

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._dragging = True
            self._start_pos = event.scenePos()
            br = self.sig_item.boundingRect()
            self._start_size = (br.width(), br.height())
        event.accept()

    def mouseMoveEvent(self, event):
        if self._dragging:
            delta = event.scenePos() - self._start_pos
            nw = self._start_size[0] + delta.x()
            nh = self._start_size[1] + delta.y()
            self.sig_item.resize_to(nw, nh)
        event.accept()

    def mouseReleaseEvent(self, event):
        self._dragging = False
        event.accept()


class PDFCanvas(QGraphicsView):
    """
    Displays one PDF page and manages SignatureItems on top of it.
    """

    placement_changed = pyqtSignal(int)   # emits placement_id
    placement_added   = pyqtSignal(int)   # emits placement_id after click-to-place
    clicked_coords    = pyqtSignal(float, float)  # PDF-space coords (for status bar)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._scene = QGraphicsScene(self)
        self.setScene(self._scene)
        self.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setDragMode(QGraphicsView.DragMode.NoDrag)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)

        self._page_item: Optional[QGraphicsPixmapItem] = None
        self._sig_items: dict[int, SignatureItem] = {}   # placement_id → item

        # State for click-to-place mode
        self._place_mode = False
        self._place_sig_id: Optional[int] = None
        self._place_callback: Optional[Callable] = None

        # Zoom
        self._zoom_level = 1.0
        self.setMinimumSize(200, 200)

    # ------------------------------------------------------------------ #
    #  Page display                                                         #
    # ------------------------------------------------------------------ #

    def show_page(self, pixmap: QPixmap, page_w_pts: float, page_h_pts: float):
        """Replace the background page pixmap. Keeps existing sig items."""
        self._page_w = page_w_pts
        self._page_h = page_h_pts
        self._pix_w  = pixmap.width()
        self._pix_h  = pixmap.height()

        if self._page_item is None:
            self._page_item = QGraphicsPixmapItem(pixmap)
            self._page_item.setZValue(0)
            self._scene.addItem(self._page_item)
        else:
            self._page_item.setPixmap(pixmap)

        self._scene.setSceneRect(QRectF(0, 0, self._pix_w, self._pix_h))
        self.fitInView(self._scene.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)

    def clear_page(self):
        self._scene.clear()
        self._page_item = None
        self._sig_items.clear()

    # ------------------------------------------------------------------ #
    #  Coordinate mapping                                                   #
    # ------------------------------------------------------------------ #

    def _scene_to_pdf(self, sx: float, sy: float) -> tuple[float, float]:
        px = sx / self._pix_w * self._page_w
        py = sy / self._pix_h * self._page_h
        return px, py

    def _pdf_to_scene(self, px: float, py: float) -> tuple[float, float]:
        sx = px / self._page_w * self._pix_w
        sy = py / self._page_h * self._pix_h
        return sx, sy

    def get_placement_scene_rect(self, placement_id: int) -> Optional[QRectF]:
        item = self._sig_items.get(placement_id)
        return item.scene_rect() if item else None

    def get_placement_pdf_coords(self, placement_id: int) -> Optional[tuple]:
        """Returns (x, y, w, h) in PDF points."""
        item = self._sig_items.get(placement_id)
        if not item:
            return None
        sr = item.scene_rect()
        x, y = self._scene_to_pdf(sr.x(), sr.y())
        w  = sr.width()  / self._pix_w * self._page_w
        h  = sr.height() / self._pix_h * self._page_h
        return x, y, w, h

    # ------------------------------------------------------------------ #
    #  Signature items management                                           #
    # ------------------------------------------------------------------ #

    def add_sig_item(
        self,
        placement_id: int,
        sig_pixmap: QPixmap,
        scene_x: float, scene_y: float,
        scene_w: float, scene_h: float,
    ):
        scaled = sig_pixmap.scaled(
            int(scene_w), int(scene_h),
            Qt.AspectRatioMode.IgnoreAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        item = SignatureItem(scaled, placement_id, self._on_item_changed)
        item.setPos(scene_x, scene_y)
        item.setZValue(10)
        self._scene.addItem(item)
        self._sig_items[placement_id] = item

    def remove_sig_item(self, placement_id: int):
        item = self._sig_items.pop(placement_id, None)
        if item:
            self._scene.removeItem(item)

    def clear_sig_items(self):
        for item in list(self._sig_items.values()):
            self._scene.removeItem(item)
        self._sig_items.clear()

    def _on_item_changed(self, placement_id: int):
        self.placement_changed.emit(placement_id)

    def select_item(self, placement_id: int):
        for pid, item in self._sig_items.items():
            item.setSelected(pid == placement_id)

    def selected_placement_id(self) -> Optional[int]:
        for pid, item in self._sig_items.items():
            if item.isSelected():
                return pid
        return None

    # ------------------------------------------------------------------ #
    #  Click-to-place mode                                                  #
    # ------------------------------------------------------------------ #

    def enter_place_mode(self, sig_id: int, callback: Callable):
        """
        Enter click-to-place mode. The next click on the canvas
        will call callback(scene_x, scene_y) and exit place mode.
        """
        self._place_mode = True
        self._place_sig_id = sig_id
        self._place_callback = callback
        self.setCursor(QCursor(Qt.CursorShape.CrossCursor))

    def exit_place_mode(self):
        self._place_mode = False
        self._place_sig_id = None
        self._place_callback = None
        self.setCursor(QCursor(Qt.CursorShape.ArrowCursor))

    # ------------------------------------------------------------------ #
    #  Mouse / wheel events                                                 #
    # ------------------------------------------------------------------ #

    def mousePressEvent(self, event):
        if self._place_mode and event.button() == Qt.MouseButton.LeftButton:
            scene_pos = self.mapToScene(event.pos())
            if self._place_callback:
                self._place_callback(scene_pos.x(), scene_pos.y())
            self.exit_place_mode()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if hasattr(self, '_page_w') and self._page_item:
            sp = self.mapToScene(event.pos())
            px, py = self._scene_to_pdf(sp.x(), sp.y())
            if 0 <= px <= self._page_w and 0 <= py <= self._page_h:
                self.clicked_coords.emit(px, py)
        super().mouseMoveEvent(event)

    def wheelEvent(self, event):
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            delta = event.angleDelta().y()
            factor = 1.15 if delta > 0 else 1 / 1.15
            self._zoom_level *= factor
            self._zoom_level = max(0.1, min(self._zoom_level, 10.0))
            self.scale(factor, factor)
        else:
            super().wheelEvent(event)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self._page_item:
            self.fitInView(self._scene.sceneRect(),
                           Qt.AspectRatioMode.KeepAspectRatio)

    def zoom_in(self):
        self.scale(1.2, 1.2)

    def zoom_out(self):
        self.scale(1 / 1.2, 1 / 1.2)

    def zoom_fit(self):
        if self._page_item:
            self.fitInView(self._scene.sceneRect(),
                           Qt.AspectRatioMode.KeepAspectRatio)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Delete:
            pid = self.selected_placement_id()
            if pid is not None:
                self.remove_sig_item(pid)
                self.placement_changed.emit(-pid - 1)  # negative = deleted
        else:
            super().keyPressEvent(event)
