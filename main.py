import sys
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout


class PomodoroWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Pomodoro Timer")
        self.setFixedSize(460, 600)

        self.remaining = 25 * 60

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
        self.remaining = 25 * 60
        self.update_display()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = PomodoroWindow()
    window.show()
    sys.exit(app.exec())