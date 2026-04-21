"""
PDF Signature Desktop App
Entry point
"""
import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon
from ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Signature PDF")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("PDFSigner")

    # Apply a clean stylesheet
    app.setStyleSheet("""
        QMainWindow {
            background-color: #1e1e2e;
        }
        QWidget {
            background-color: #1e1e2e;
            color: #cdd6f4;
            font-family: 'Segoe UI', Arial, sans-serif;
            font-size: 13px;
        }
        QToolBar {
            background-color: #181825;
            border-bottom: 1px solid #313244;
            padding: 4px 8px;
            spacing: 6px;
        }
        QToolButton {
            background-color: #313244;
            color: #cdd6f4;
            border: 1px solid #45475a;
            border-radius: 6px;
            padding: 6px 14px;
            font-size: 13px;
        }
        QToolButton:hover {
            background-color: #45475a;
            border-color: #89b4fa;
        }
        QToolButton:pressed {
            background-color: #89b4fa;
            color: #1e1e2e;
        }
        QToolButton:disabled {
            color: #585b70;
            background-color: #27293a;
        }
        QPushButton {
            background-color: #313244;
            color: #cdd6f4;
            border: 1px solid #45475a;
            border-radius: 6px;
            padding: 6px 14px;
        }
        QPushButton:hover {
            background-color: #45475a;
            border-color: #89b4fa;
        }
        QPushButton:pressed {
            background-color: #89b4fa;
            color: #1e1e2e;
        }
        QPushButton#exportBtn {
            background-color: #a6e3a1;
            color: #1e1e2e;
            font-weight: bold;
            border-color: #a6e3a1;
        }
        QPushButton#exportBtn:hover {
            background-color: #94d29e;
        }
        QPushButton#deleteBtn {
            background-color: #f38ba8;
            color: #1e1e2e;
            border-color: #f38ba8;
        }
        QPushButton#deleteBtn:hover {
            background-color: #e07a96;
        }
        QGraphicsView {
            background-color: #11111b;
            border: 1px solid #313244;
            border-radius: 4px;
        }
        QListWidget {
            background-color: #181825;
            border: 1px solid #313244;
            border-radius: 6px;
            padding: 4px;
            outline: none;
        }
        QListWidget::item {
            padding: 6px 8px;
            border-radius: 4px;
            margin: 1px 0;
        }
        QListWidget::item:selected {
            background-color: #89b4fa;
            color: #1e1e2e;
        }
        QListWidget::item:hover {
            background-color: #313244;
        }
        QLabel {
            color: #cdd6f4;
        }
        QLabel#sectionLabel {
            color: #89b4fa;
            font-weight: bold;
            font-size: 11px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        QSpinBox, QComboBox {
            background-color: #313244;
            color: #cdd6f4;
            border: 1px solid #45475a;
            border-radius: 4px;
            padding: 4px 8px;
        }
        QSpinBox:focus, QComboBox:focus {
            border-color: #89b4fa;
        }
        QScrollBar:vertical {
            background-color: #181825;
            width: 8px;
            border-radius: 4px;
        }
        QScrollBar::handle:vertical {
            background-color: #45475a;
            border-radius: 4px;
            min-height: 20px;
        }
        QScrollBar::handle:vertical:hover {
            background-color: #585b70;
        }
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
            height: 0;
        }
        QScrollBar:horizontal {
            background-color: #181825;
            height: 8px;
            border-radius: 4px;
        }
        QScrollBar::handle:horizontal {
            background-color: #45475a;
            border-radius: 4px;
            min-width: 20px;
        }
        QScrollBar::handle:horizontal:hover {
            background-color: #585b70;
        }
        QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
            width: 0;
        }
        QSplitter::handle {
            background-color: #313244;
        }
        QStatusBar {
            background-color: #181825;
            border-top: 1px solid #313244;
            color: #a6adc8;
            font-size: 12px;
        }
        QDialog {
            background-color: #1e1e2e;
        }
        QCheckBox {
            color: #cdd6f4;
            spacing: 6px;
        }
        QCheckBox::indicator {
            width: 16px;
            height: 16px;
            border: 1px solid #45475a;
            border-radius: 3px;
            background-color: #313244;
        }
        QCheckBox::indicator:checked {
            background-color: #89b4fa;
            border-color: #89b4fa;
        }
        QGroupBox {
            border: 1px solid #313244;
            border-radius: 6px;
            margin-top: 8px;
            padding-top: 8px;
            font-weight: bold;
            color: #a6adc8;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 4px;
        }
        QLineEdit {
            background-color: #313244;
            color: #cdd6f4;
            border: 1px solid #45475a;
            border-radius: 4px;
            padding: 4px 8px;
        }
        QLineEdit:focus {
            border-color: #89b4fa;
        }
    """)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
