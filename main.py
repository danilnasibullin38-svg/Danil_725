import sys
from PyQt6 import uic
from PyQt6.QtWidgets import QApplication, QMainWindow

app = QApplication(sys.argv)

# === QSS стилизация ===
app.setStyleSheet("""
    QMainWindow {
        background-color: #2b2b2b;
    }
    QGroupBox {
        background-color: #3c3c3c;
        border: 2px solid #555;
        border-radius: 6px;
        margin-top: 12px;
        padding: 10px;
        color: white;
        font-size: 13px;
    }
    QGroupBox::title {
        subcontrol-origin: margin;
        left: 10px;
        padding: 0 5px;
        color: #4CAF50;
    }
    QLabel {
        color: white;
        font-size: 13px;
    }
    QProgressBar {
        border: 2px solid #555;
        border-radius: 4px;
        background-color: #1e1e1e;
        color: white;
        text-align: center;
    }
    QProgressBar::chunk {
        background-color: #4CAF50;
        border-radius: 2px;
    }
    QPushButton {
        background-color: #4CAF50;
        color: white;
        border: none;
        padding: 8px 16px;
        border-radius: 4px;
        font-size: 13px;
    }
    QPushButton:hover {
        background-color: #45a049;
    }
    QPushButton:pressed {
        background-color: #3d8b40;
    }
    QRadioButton {
        color: white;
        spacing: 8px;
    }
    QTextEdit {
        background-color: #1e1e1e;
        color: #00ff00;
        border: 2px solid #555;
        border-radius: 4px;
        font-family: 'Consolas', monospace;
    }
""")

window = QMainWindow()
uic.loadUi("design.ui", window)
window.show()
sys.exit(app.exec())