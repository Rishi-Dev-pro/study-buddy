from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QApplication, QComboBox, QFrame, QHBoxLayout, QVBoxLayout

from dayflow.ui.components import button, label, segments
from dayflow.ui.dial import ProgressDial


class FocusPanel(QFrame):
    def __init__(self, window):
        super().__init__()
        self.window = window
        timer = window.timer
        self.setProperty("card", "timer")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 13, 15, 15)
        layout.setSpacing(8)
        header = QHBoxLayout()
        header.addWidget(label("Focus space", "heading"), 1)
        self.mode = segments({"focus": "Focus", "stopwatch": "Stopwatch"}, timer.mode, self.change_mode, "Timer mode")
        header.addWidget(self.mode)
        layout.addLayout(header)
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
        dial_size = 122 if window.compact else 137
        self.dial = ProgressDial(timer.display(), "Remaining", self.fraction, dial_size)
        self.dial.setAccessibleName("Focus timer dial")
        layout.addWidget(self.dial, alignment=Qt.AlignHCenter)
        self.message = label("", "meta", True)
        self.message.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.message)
        layout.addWidget(self.task)
        row = QHBoxLayout()
        self.primary = button("Start", window.timer_primary, "primary")
        self.stop = button("Record", window.timer_record)
        self.stop.setToolTip("Stop and save this stopwatch session")
        self.reset = button("Reset", window.timer_reset)
        row.addWidget(self.primary, 1)
        row.addWidget(self.stop)
        row.addWidget(self.reset)
        layout.addLayout(row)
        self.paint_timer = QTimer(self, interval=50)
        self.paint_timer.timeout.connect(self.dial.update)
        window.timer_changed.connect(self.render)
        self.render()

    def fraction(self):
        timer = self.window.timer
        elapsed = timer.elapsed()
        if timer.mode == "focus":
            return elapsed / timer.duration
        return (elapsed % 60) / 60

    def showEvent(self, event):
        super().showEvent(event)
        self.render()

    def hideEvent(self, event):
        self.paint_timer.stop()
        super().hideEvent(event)

    def change_mode(self, mode):
        if mode == self.window.timer.mode:
            return
        self.window.timer.reset()
        self.window.timer.mode = mode
        self.window.timer_changed.emit()

    def change_task(self):
        self.window.timer.task_id = self.task.currentData()

    def render(self):
        timer = self.window.timer
        self.dial.value.setText(timer.display())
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
        self.dial.caption.setText("Remaining" if countdown else "Elapsed")
        animate = timer.state == "running" and self.isVisible() and QApplication.isEffectEnabled(Qt.UI_General)
        if animate and not self.paint_timer.isActive():
            self.paint_timer.start()
        elif not animate:
            self.paint_timer.stop()
        self.dial.update()
        message = {
            "idle": "Set aside time for one thing." if countdown else "Record an open-ended focus session.",
            "running": "Focusing",
            "paused": "Session paused",
            "pending": "Your session is ready to save.",
            "finished": "Session saved. A short break can help." if countdown else "Session saved.",
        }
        self.message.setText(message[timer.state])
