import sys
from PyQt6.QtWidgets import QApplication, QMainWindow
from PyQt6 import uic

app = QApplication(sys.argv)
window = QMainWindow()
uic.loadUi("design.ui", window)
window.show()
sys.exit(app.exec())