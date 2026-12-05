import sys
import random
from PyQt6 import uic
from PyQt6.QtWidgets import QApplication, QMainWindow
from PyQt6.QtCore import QTimer
from database import create_tables, get_all_events, add_measurement, add_event, get_status, get_settings, save_settings

app = QApplication(sys.argv)

app.setStyleSheet("""
    QMainWindow { background-color: #2b2b2b; }
    QGroupBox { background-color: #3c3c3c; border: 2px solid #555; border-radius: 6px; margin-top: 12px; padding: 10px; color: white; font-size: 13px; }
    QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; color: #4CAF50; }
    QLabel { color: white; font-size: 13px; }
    QProgressBar { border: 2px solid #555; border-radius: 4px; background-color: #1e1e1e; color: white; text-align: center; }
    QProgressBar::chunk { background-color: #4CAF50; border-radius: 2px; }
    QPushButton { background-color: #4CAF50; color: white; border: none; padding: 8px 16px; border-radius: 4px; font-size: 13px; }
    QPushButton:hover { background-color: #45a049; }
    QPushButton:pressed { background-color: #3d8b40; }
    QRadioButton { color: white; spacing: 8px; }
    QSpinBox { background-color: #1e1e1e; color: white; border: 2px solid #555; border-radius: 4px; padding: 4px; }
    QTextEdit { background-color: #1e1e1e; color: #00ff00; border: 2px solid #555; border-radius: 4px; font-family: 'Consolas', monospace; }
""")

window = QMainWindow()
uic.loadUi("design.ui", window)

create_tables()

fill = 0
blocked = False
almost, full = get_settings()


def update():
    global blocked
    window.fillBar.setValue(fill)
    status = get_status(fill, almost, full)
    window.statusLabel.setText("Статус: " + status)
    if fill < almost:
        window.statusLabel.setStyleSheet("color: #4CAF50; font-weight: bold;")
    elif fill < full:
        window.statusLabel.setStyleSheet("color: #FFC107; font-weight: bold;")
    else:
        window.statusLabel.setStyleSheet("color: #F44336; font-weight: bold;")
    if window.autoModeRadio.isChecked() and fill >= full:
        blocked = True
        window.errorLabel.setText("Блокировка: бак заполнен")
        window.errorLabel.setStyleSheet("color: red;")
    else:
        blocked = False
        window.errorLabel.setText("Ошибок нет")
        window.errorLabel.setStyleSheet("color: green;")


def load_log():
    events = get_all_events()
    window.logTextEdit.clear()
    for row in reversed(events):
        level = row[3] if row[3] is not None else "-"
        window.logTextEdit.append(f"[{row[0]}] {row[1]}: {row[2]} (уровень: {level}%)")
    window.logTextEdit.verticalScrollBar().setValue(
        window.logTextEdit.verticalScrollBar().maximum())


def add_trash(percent, source):
    global fill
    fill = min(fill + percent, 100)
    status = get_status(fill, almost, full)
    mid = add_measurement(fill, status)
    add_event(source, f"+{percent}%, уровень стал {fill}%", fill, mid)
    update()
    load_log()


def random_fill():
    if not window.autoModeRadio.isChecked():
        return
    add_trash(random.randint(3, 9), "Пополнение")


def open_lid():
    if blocked:
        add_event("Ошибка", "Попытка открыть крышку при полном баке", fill, None)
        load_log()
        return
    add_trash(random.randint(5, 15), "Крышка открыта")


def close_lid():
    add_event("Управление", "Крышка закрыта", fill, None)
    load_log()


def reset():
    global fill
    fill = 0
    mid = add_measurement(fill, get_status(fill, almost, full))
    add_event("Опустошение", "Бак опустошен, уровень 0%", fill, mid)
    update()
    load_log()


def on_mode(state):
    update()
    name = "автоматический" if state else "ручной"
    add_event("Режим", f"Включен {name} режим", fill, None)
    load_log()


def load_settings():
    global almost, full
    almost, full = get_settings()
    window.almostSpin.setValue(almost)
    window.fullSpin.setValue(full)


def save_settings_click():
    global almost, full
    almost = window.almostSpin.value()
    full = window.fullSpin.value()
    save_settings(almost, full)
    add_event("Настройки", f"Новые пороги: {almost}% и {full}%", fill, None)
    update()
    load_log()


window.openLidBtn.clicked.connect(open_lid)
window.closeLidBtn.clicked.connect(close_lid)
window.resetBtn.clicked.connect(reset)
window.autoModeRadio.toggled.connect(on_mode)
window.saveSettingsBtn.clicked.connect(save_settings_click)

load_settings()
update()
load_log()

timer = QTimer()
timer.timeout.connect(random_fill)
timer.start(3000)

window.show()
sys.exit(app.exec())