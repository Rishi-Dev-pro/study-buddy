from dataclasses import dataclass
from datetime import datetime, timedelta
import math
from time import monotonic
from uuid import uuid4


@dataclass(frozen=True)
class Session:
    id: str
    mode: str
    started: datetime
    ended: datetime
    duration: int
    task_id: int | None


class Timer:
    def __init__(self, clock=monotonic, wall_clock=lambda: datetime.now().astimezone(), duration=25 * 60):
        self.clock = clock
        self.wall_clock = wall_clock
        self.duration = duration
        self.mode = "focus"
        self.task_id = None
        self.reset()

    def reset(self):
        self.state = "idle"
        self.accumulated = 0.0
        self.anchor = None
        self.started = None
        self.id = None
        self.pending = None

    def start(self):
        if self.state == "finished":
            self.reset()
        if self.state == "idle":
            self.started = self.wall_clock()
            self.id = uuid4().hex
        if self.state in ("idle", "paused"):
            self.anchor = self.clock()
            self.state = "running"

    def elapsed(self):
        if self.anchor is None:
            return self.accumulated
        return self.accumulated + self.clock() - self.anchor

    def pause(self):
        if self.state == "running" and not self.poll():
            self.accumulated = self.elapsed()
            self.anchor = None
            self.state = "paused"

    def poll(self):
        if self.mode == "focus" and self.state == "running" and self.elapsed() >= self.duration:
            return self.finish(self.duration)
        return None

    def stop(self):
        if self.mode == "stopwatch" and self.state in ("running", "paused") and self.elapsed() >= 1:
            return self.finish(int(self.elapsed()))
        return None

    def finish(self, seconds):
        delay = max(0, self.elapsed() - seconds) if self.mode == "focus" else 0
        ended = max(self.started, self.wall_clock() - timedelta(seconds=delay))
        self.pending = Session(self.id, self.mode, self.started, ended, seconds, self.task_id)
        self.accumulated = seconds
        self.anchor = None
        self.state = "pending"
        return self.pending

    def saved(self):
        self.pending = None
        self.state = "finished"

    def display(self):
        elapsed = self.elapsed()
        seconds = math.ceil(max(0, self.duration - elapsed)) if self.mode == "focus" else int(elapsed)
        minutes, seconds = divmod(seconds, 60)
        return f"{minutes:02d}:{seconds:02d}"


def format_duration(seconds):
    minutes, remainder = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return f"{hours}h {minutes}m" if minutes else f"{hours}h"
    if minutes:
        return f"{minutes} min"
    return f"{remainder} sec" if remainder else "0 min"
