import sys

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


SESSIONS_BEFORE_LONG_BREAK = 4

MODES = {
    "work": {"name": "Focus", "seconds": 25 * 60},
    "short_break": {"name": "Short Break", "seconds": 5 * 60},
    "long_break": {"name": "Long Break", "seconds": 15 * 60},
}


class PomodoroWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Pomodoro Timer")
        self.setFixedSize(460, 600)

        self.completed_sessions = 0

        self.timer = QTimer(self)
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self.tick)

        self.tab_buttons = {}
        tab_row = QHBoxLayout()

        for key, mode in MODES.items():
            button = QPushButton(mode["name"])
            button.setCheckable(True)
            button.clicked.connect(lambda checked, m=key: self.switch_mode(m))
            self.tab_buttons[key] = button
            tab_row.addWidget(button)

        self.label = QLabel()
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.session_label = QLabel()
        self.session_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.start_button = QPushButton("Start")
        self.pause_button = QPushButton("Pause")
        self.reset_button = QPushButton("Reset")
        self.skip_button = QPushButton("Skip")

        self.start_button.clicked.connect(self.start)
        self.pause_button.clicked.connect(self.pause)
        self.reset_button.clicked.connect(self.reset)
        self.skip_button.clicked.connect(self.skip)

        button_row = QHBoxLayout()
        button_row.addWidget(self.start_button)
        button_row.addWidget(self.pause_button)
        button_row.addWidget(self.reset_button)
        button_row.addWidget(self.skip_button)

        layout = QVBoxLayout(self)
        layout.addLayout(tab_row)
        layout.addWidget(self.label, 1)
        layout.addWidget(self.session_label)
        layout.addLayout(button_row)

        self.set_mode("work")

    def format_time(self):
        minutes, seconds = divmod(self.remaining, 60)
        return f"{minutes:02d}:{seconds:02d}"

    def update_display(self):
        self.label.setText(self.format_time())
        self.session_label.setText(
            f"Sessions completed: {self.completed_sessions}"
        )

    def tick(self):
        self.remaining -= 1

        if self.remaining <= 0:
            self.timer.stop()
            QApplication.beep()
            self.next_mode(counted=True)
            return

        self.update_display()

    def start(self):
        if self.remaining > 0 and not self.timer.isActive():
            self.timer.start()

    def pause(self):
        self.timer.stop()

    def reset(self):
        self.timer.stop()
        self.remaining = MODES[self.mode]["seconds"]
        self.update_display()

    def skip(self):
        self.timer.stop()
        self.next_mode(counted=False)

    def set_mode(self, mode):
        self.mode = mode
        self.remaining = MODES[mode]["seconds"]

        for key, button in self.tab_buttons.items():
            button.setChecked(key == self.mode)

        self.update_display()

    def switch_mode(self, mode):
        self.timer.stop()
        self.set_mode(mode)

    def next_mode(self, counted):
        if self.mode != "work":
            self.set_mode("work")
            return

        if counted:
            self.completed_sessions += 1
            if self.completed_sessions % SESSIONS_BEFORE_LONG_BREAK == 0:
                self.set_mode("long_break")
                return

        self.set_mode("short_break")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = PomodoroWindow()
    window.show()
    sys.exit(app.exec())