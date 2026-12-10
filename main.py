import sys

from PyQt6.QtCore import QRectF, Qt, QTimer
from PyQt6.QtGui import QColor, QFont, QPainter, QPen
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
    "work": {
        "name": "Focus",
        "seconds": 25 * 60,
        "bg": "#d8f3dc",
        "fg": "#1b4332",
        "accent": "#40916c",
        "on_accent": "#ffffff",
        "soft": "rgba(0, 0, 0, 8%)",
    },
    "short_break": {
        "name": "Short Break",
        "seconds": 5 * 60,
        "bg": "#ffd6d6",
        "fg": "#7a1f1f",
        "accent": "#e05a5a",
        "on_accent": "#ffffff",
        "soft": "rgba(0, 0, 0, 8%)",
    },
    "long_break": {
        "name": "Long Break",
        "seconds": 15 * 60,
        "bg": "#14213d",
        "fg": "#e5e9f5",
        "accent": "#6ea8fe",
        "on_accent": "#14213d",
        "soft": "rgba(255, 255, 255, 12%)",
    },
}


def build_style(theme):
    return f"""
        #window {{
            background-color: {theme['bg']};
        }}
        QLabel {{
            color: {theme['fg']};
            font-size: 15px;
        }}
        QPushButton {{
            background-color: transparent;
            color: {theme['fg']};
            border: none;
            border-radius: 16px;
            padding: 10px 18px;
            font-size: 15px;
            font-weight: 600;
        }}
        QPushButton:hover {{
            background-color: {theme['soft']};
        }}
        QPushButton#tab:checked, QPushButton#primary {{
            background-color: {theme['accent']};
            color: {theme['on_accent']};
        }}
    """


class RingTimer(QWidget):
    """Draw a circular progress indicator around the countdown."""

    def __init__(self):
        super().__init__()
        self.setMinimumSize(280, 280)
        self.progress = 0.0
        self.text = ""
        self.ring_color = QColor("#000000")
        self.text_color = QColor("#000000")

    def set_state(self, progress, text, ring_color, text_color):
        self.progress = progress
        self.text = text
        self.ring_color = QColor(ring_color)
        self.text_color = QColor(text_color)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        thickness = 16
        side = min(self.width(), self.height()) - thickness
        x = (self.width() - side) / 2
        y = (self.height() - side) / 2
        rect = QRectF(x, y, side, side)

        track_color = QColor(self.text_color)
        track_color.setAlpha(40)
        painter.setPen(QPen(track_color, thickness))
        painter.drawEllipse(rect)

        arc_pen = QPen(self.ring_color, thickness)
        arc_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(arc_pen)

        # Qt measures arc angles in sixteenths of a degree.
        # Start at 12 o'clock and draw clockwise.
        span = int(-self.progress * 360 * 16)
        painter.drawArc(rect, 90 * 16, span)

        font = QFont(self.font())
        font.setPointSize(48)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(self.text_color)
        painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self.text)


class PomodoroWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("window")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setWindowTitle("Pomodoro Timer")
        self.setFixedSize(460, 600)

        self.completed_sessions = 0

        self.timer = QTimer(self)
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self.tick)

        self.tab_buttons = {}
        tab_row = QHBoxLayout()

        for key, theme in MODES.items():
            button = QPushButton(theme["name"])
            button.setObjectName("tab")
            button.setCheckable(True)
            button.clicked.connect(lambda checked, m=key: self.switch_mode(m))
            self.tab_buttons[key] = button
            tab_row.addWidget(button)

        self.ring = RingTimer()
        self.session_label = QLabel()
        self.session_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.start_button = QPushButton("Start")
        self.start_button.setObjectName("primary")
        self.pause_button = QPushButton("Pause")
        self.reset_button = QPushButton("Reset")
        self.skip_button = QPushButton("Skip")

        self.start_button.clicked.connect(self.start)
        self.pause_button.clicked.connect(self.pause)
        self.reset_button.clicked.connect(self.reset)
        self.skip_button.clicked.connect(self.skip)

        button_row = QHBoxLayout()
        for button in (
            self.start_button,
            self.pause_button,
            self.reset_button,
            self.skip_button,
        ):
            button_row.addWidget(button)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(20)
        layout.addLayout(tab_row)
        layout.addWidget(self.ring, 1)
        layout.addWidget(self.session_label)
        layout.addLayout(button_row)

        self.set_mode("work")

    def format_time(self):
        minutes, seconds = divmod(self.remaining, 60)
        return f"{minutes:02d}:{seconds:02d}"

    def apply_theme(self):
        self.setStyleSheet(build_style(MODES[self.mode]))
        for key, button in self.tab_buttons.items():
            button.setChecked(key == self.mode)

    def update_display(self):
        theme = MODES[self.mode]
        progress = 1 - self.remaining / theme["seconds"]
        self.ring.set_state(
            progress, self.format_time(), theme["accent"], theme["fg"]
        )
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
        self.apply_theme()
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