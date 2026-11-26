from PySide6.QtCore import Qt
from PySide6.QtWidgets import QComboBox, QFrame, QHBoxLayout, QProgressBar, QVBoxLayout

from dayflow.ui.components import button, label


class FocusPanel(QFrame):
    def __init__(self, window):
        super().__init__()
        self.window = window
        timer = window.timer
        self.setProperty("card", "timer")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)
        layout.addWidget(label("Focus space", "heading"))
        self.mode = QComboBox()
        self.mode.setAccessibleName("Timer mode")
        self.mode.addItem("Focus timer · 25 min", "focus")
        self.mode.addItem("Stopwatch", "stopwatch")
        self.mode.setCurrentIndex(self.mode.findData(timer.mode))
        self.mode.currentIndexChanged.connect(self.change_mode)
        self.task = QComboBox()
        self.task.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.task.setMinimumContentsLength(17)
        self.task.setAccessibleName("Focus session task")
        self.task.addItem("Link a task (optional)", None)
        for task in window.tasks.list():
            if not task["completed_at"] or task["id"] == timer.task_id:
                self.task.addItem(task["title"], task["id"])
        if timer.task_id is not None and self.task.findData(timer.task_id) == -1:
            self.task.addItem("Deleted task", timer.task_id)
        self.task.setCurrentIndex(max(0, self.task.findData(timer.task_id)))
        self.task.currentIndexChanged.connect(self.change_task)
        if window.compact:
            selectors = QHBoxLayout()
            selectors.addWidget(self.mode, 1)
            selectors.addWidget(self.task, 1)
            layout.addLayout(selectors)
        else:
            layout.addWidget(self.mode)
            layout.addWidget(self.task)
        self.clock = label(timer.display(), "clock")
        self.clock.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.clock)
        self.progress = QProgressBar()
        self.progress.setAccessibleName("Focus countdown progress")
        self.progress.setTextVisible(False)
        self.progress.setRange(0, 1000)
        layout.addWidget(self.progress)
        self.message = label("", "meta", True)
        layout.addWidget(self.message)
        row = QHBoxLayout()
        self.primary = button("Start", window.timer_primary, "primary")
        self.stop = button("Record", window.timer_record)
        self.stop.setToolTip("Stop and save this stopwatch session")
        self.reset = button("Reset", window.timer_reset)
        row.addWidget(self.primary, 1)
        row.addWidget(self.stop)
        row.addWidget(self.reset)
        layout.addLayout(row)
        layout.addStretch()
        window.timer_changed.connect(self.render)
        self.render()

    def change_mode(self):
        self.window.timer.reset()
        self.window.timer.mode = self.mode.currentData()
        self.window.timer_changed.emit()

    def change_task(self):
        self.window.timer.task_id = self.task.currentData()

    def render(self):
        timer = self.window.timer
        self.clock.setText(timer.display())
        working = timer.state in ("running", "paused")
        pending = timer.state == "pending"
        countdown = timer.mode == "focus"
        self.mode.setEnabled(not working and not pending)
        self.task.setEnabled(not working and not pending)
        self.primary.setText({"running": "Pause", "paused": "Resume", "pending": "Retry save",
                              "finished": "Start again"}.get(timer.state, "Start"))
        self.stop.setVisible(not countdown)
        self.stop.setEnabled(working and timer.elapsed() >= 1)
        self.reset.setEnabled(timer.state not in ("idle", "pending"))
        self.progress.setVisible(countdown)
        self.progress.setValue(min(1000, int(timer.elapsed() * 1000 / timer.duration)))
        message = {
            "idle": "Set aside time for one thing." if countdown else "Record an open-ended focus session.",
            "running": "Focusing",
            "paused": "Session paused",
            "pending": "Your session is ready to save.",
            "finished": "Session saved. A short break can help." if countdown else "Session saved.",
        }
        self.message.setText(message[timer.state])
