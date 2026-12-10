# Pomodoro Timer

A desktop Pomodoro timer built with Python and PyQt6.

![Pomodoro Timer in Focus mode](docs/pomodoro-timer.png.png)

## Features

- 25-minute Focus sessions, 5-minute Short Breaks, and 15-minute Long Breaks.
- Automatic mode selection when a countdown ends, with a long break after every four completed Focus sessions.
- Start, Pause, Reset, and Skip controls. Skipping a Focus session leaves the completed-session count unchanged.
- A circular progress indicator drawn with Qt's `QPainter`, mode-specific colors, and a sound when the countdown ends.

## Run locally

From the project folder in Git Bash on Windows:

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
python main.py
```

Select a mode and press **Start**. When the countdown ends, the timer selects the next mode and waits for you to press **Start** again.
