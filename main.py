import sys
from math import ceil
from time import monotonic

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
TIMER_CHECK_INTERVAL_MS = 100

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

    def set_colors(self, ring_color, text_color):
        self.ring_color = QColor(ring_color)
        self.text_color = QColor(text_color)
        self.update()

    def set_countdown(self, progress, text):
        self.progress = progress
        self.text = text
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
        self.deadline = None

        self.timer = QTimer(self)
        self.timer.setInterval(TIMER_CHECK_INTERVAL_MS)
        self.timer.timeout.connect(self.tick)

        self.tab_buttons = {}
        tab_row = QHBoxLayout()

        for mode, theme in MODES.items():
            button = QPushButton(theme["name"])
            button.setObjectName("tab")
            button.setCheckable(True)
            button.clicked.connect(
                lambda checked, selected_mode=mode: self.switch_mode(selected_mode)
            )
            self.tab_buttons[mode] = button
            tab_row.addWidget(button)

        self.ring = RingTimer()
        self.session_label = QLabel()
        self.session_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.update_session_label()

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

    def apply_theme(self):
        theme = MODES[self.mode]
        self.setStyleSheet(build_style(theme))
        self.ring.set_colors(theme["accent"], theme["fg"])

        for mode, button in self.tab_buttons.items():
            button.setChecked(mode == self.mode)

    def update_display(self):
        displayed_seconds = ceil(self.remaining)
        minutes, seconds = divmod(displayed_seconds, 60)
        progress = 1 - displayed_seconds / MODES[self.mode]["seconds"]
        self.ring.set_countdown(progress, f"{minutes:02d}:{seconds:02d}")

    def update_session_label(self):
        self.session_label.setText(f"Sessions completed: {self.completed_sessions}")

    def tick(self):
        if self.deadline is None:
            return

        previous_displayed_seconds = ceil(self.remaining)
        self.remaining = max(0.0, self.deadline - monotonic())

        if self.remaining == 0:
            self.stop_countdown()
            QApplication.beep()
            self.next_mode(completed=True)
            return

        if ceil(self.remaining) != previous_displayed_seconds:
            self.update_display()

    def start(self):
        if self.deadline is None and self.remaining > 0:
            self.deadline = monotonic() + self.remaining
            self.timer.start()

    def stop_countdown(self):
        self.timer.stop()
        self.deadline = None

    def pause(self):
        # Capture time elapsed since the last timer callback before stopping.
        self.tick()
        self.stop_countdown()

    def reset(self):
        self.stop_countdown()
        self.remaining = MODES[self.mode]["seconds"]
        self.update_display()

    def skip(self):
        self.next_mode(completed=False)

    def set_mode(self, mode):
        self.mode = mode
        self.apply_theme()
        self.reset()

    def switch_mode(self, mode):
        if mode == self.mode:
            # A checkable button toggles itself off when clicked again.
            self.tab_buttons[mode].setChecked(True)
            return

        self.set_mode(mode)

    def next_mode(self, completed):
        if self.mode != "work":
            self.set_mode("work")
            return

        if completed:
            self.completed_sessions += 1
            self.update_session_label()

            if self.completed_sessions % SESSIONS_BEFORE_LONG_BREAK == 0:
                self.set_mode("long_break")
                return

        self.set_mode("short_break")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = PomodoroWindow()
    window.show()
    sys.exit(app.exec())