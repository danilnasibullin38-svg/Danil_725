import sys
import random
from PyQt6 import uic
from PyQt6.QtWidgets import QApplication, QMainWindow
from PyQt6.QtCore import QTimer
from database import create_tables, get_all_events, add_measurement, add_event, get_status

app = QApplication(sys.argv)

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

fill = 0
blocked = False


def is_auto():
    return window.autoModeRadio.isChecked()


def update():
    global blocked
    window.fillBar.setValue(fill)
    status = get_status(fill)
    window.statusLabel.setText(status)

    if is_auto() and fill >= 90:
        blocked = True
        window.errorLabel.setText("Блокировка: бак заполнен")
        window.errorLabel.setStyleSheet("color: red;")
    else:
        blocked = False
        window.errorLabel.setText("Ошибок нет")
        window.errorLabel.setStyleSheet("color: green;")
    add_measurement(fill, status)


def load_log():
    events = get_all_events()
    window.logTextEdit.clear()
    for row in events:
        window.logTextEdit.append(f"[{row[0]}] {row[1]}: {row[2]}")


def random_fill():
    global fill

    if not is_auto():
        return
    fill = random.randint(0, 100)
    update()
    window.logTextEdit.append(f"Датчик: уровень {fill}%")


def open_lid():
    if blocked:
        window.logTextEdit.append("Крышка заблокирована")
        add_event("Ошибка", "Попытка открыть при полном баке")
    else:
        window.logTextEdit.append("Крышка открыта")
        add_event("Управление", "Крышка открыта")


def close_lid():
    window.logTextEdit.append("Крышка закрыта")
    add_event("Управление", "Крышка закрыта")


def reset():
    global fill
    fill = 0
    update()
    window.logTextEdit.append("Сброс состояния")
    add_event("Система", "Сброс состояния")


def on_mode(state):
    update()
    if state:
        name = "автоматический"
    else:
        name = "ручной"
    window.logTextEdit.append(f"Режим: {name}")
    add_event("Режим", f"Включен {name} режим")


window.openLidBtn.clicked.connect(open_lid)
window.closeLidBtn.clicked.connect(close_lid)
window.resetBtn.clicked.connect(reset)
window.autoModeRadio.toggled.connect(on_mode)

create_tables()
update()
load_log()

timer = QTimer()
timer.timeout.connect(random_fill)
timer.start(3000)

window.show()
sys.exit(app.exec())