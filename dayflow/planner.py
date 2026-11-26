from dataclasses import dataclass


@dataclass(frozen=True)
class Workload:
    minutes: int
    unestimated: int

    @property
    def label(self):
        if self.minutes == 0 and self.unestimated:
            return "No time estimates yet"
        if self.minutes < 120:
            return "Light day"
        if self.minutes <= 240:
            return "Balanced day"
        return "Heavy day"


def workload(tasks):
    incomplete = [task for task in tasks if not task["completed_at"]]
    return Workload(sum(task["estimate"] or 0 for task in incomplete),
                    sum(task["estimate"] is None for task in incomplete))
