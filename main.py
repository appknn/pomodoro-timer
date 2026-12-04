import sys
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout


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

        self.mode = "work"
        self.completed_sessions = 0
        self.remaining = MODES["work"]["seconds"]

        self.timer = QTimer(self)
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self.tick)

        self.label = QLabel()
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout = QVBoxLayout(self)
        layout.addWidget(self.label)

        self.update_display()
        self.timer.start()  # temporary: auto-start for testing

    def format_time(self):
        minutes, seconds = divmod(self.remaining, 60)
        return f"{minutes:02d}:{seconds:02d}"

    def update_display(self):
        self.label.setText(self.format_time())

    def tick(self):
        self.remaining -= 1
        self.update_display()
        if self.remaining <= 0:
            self.timer.stop()
            QApplication.beep()

    def start(self):
        if not self.timer.isActive():
            self.timer.start()

    def pause(self):
        self.timer.stop()

    def reset(self):
        self.timer.stop()
        self.remaining = MODES[self.mode]["seconds"]
        self.update_display()

    def set_mode(self, mode):
        self.mode = mode
        self.remaining = MODES[mode]["seconds"]
        self.update_display()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = PomodoroWindow()
    window.show()
    sys.exit(app.exec())