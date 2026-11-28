# DayFlow

DayFlow brings tasks, study sessions, daily routines, and tomorrow’s plans into one offline Windows desktop app. It uses Python, PySide6 Qt Widgets, SQLite, pytest, and PyInstaller.

## Run the Windows app

Build DayFlow using the instructions below, or extract a prebuilt DayFlow folder. Double-click `DayFlow.exe` inside that folder. Keep `DayFlow.exe` beside its `_internal` folder. The packaged app runs without Python or internet access. The Qt release targets 64-bit Windows 10 version 1809 and later, including Windows 11. [Qt 6.10 Windows support](https://doc.qt.io/qt-6.10/windows.html)

For a desktop shortcut, right-click `DayFlow.exe`, then choose **Send to → Desktop (create shortcut)**. On Windows 11, choose **Show more options** first if needed. To pin DayFlow to the taskbar, launch it, right-click its taskbar icon, and select **Pin to taskbar**.

## Use DayFlow

- **Today** shows local time on a live analog clock alongside your priorities, completions, focus time, and routine progress. A task scheduled for today or an earlier day appears here. An unscheduled task appears here when it has no deadline or its deadline is today or earlier.
- **Focus space** offers a 25-minute countdown and a stopwatch. Choose an optional task before starting. The countdown saves on completion. Use **Record** to stop and save a stopwatch session. An active timer continues while DayFlow is open, including when minimized or on another page.
- **My Tasks** supports search, category and date filters, completion and reopening, and editing. A title is enough to add a task. A deadline today or tomorrow raises suggested urgency. You can override the suggested priority.
- **Daily Routine** records each day’s checklist independently. Use **Completion history** to review the previous seven days.
- **Tomorrow** shows explicitly scheduled tasks alongside an end-of-day review. Select the unfinished tasks you want to move. A scheduled day tells you when you plan to work on the task, and the deadline records when it’s due. Workload sums estimates for unfinished items. Under two hours is light, two to four hours is balanced, and over four hours is heavy.
- **Insights** summarizes recorded activity over the last seven days. The weekly total starts Monday. Focus sessions count toward the date they end.
- **Settings** lets you combine Light or Dark appearance with Rose / Coral, Sky Blue, Sunshine, Lavender, Mint, or Peach. Both choices apply immediately and are saved locally. Settings also controls the startup page and focus alerts and shows the database path.

Use **Ctrl+N** to add a task and **Ctrl+1** through **Ctrl+6** to switch pages.

## Development setup

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m dayflow
```

Use 64-bit Python 3.10 or later on Windows. Installing dependencies requires internet access or a local wheel cache.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest
```

Tests use temporary SQLite files. On Windows, layout tests use Qt’s native Windows backend.

## Build a Windows executable

From the repository root, run the build script after installing the development dependencies.

```powershell
.\scripts\build.ps1
```

The PyInstaller configuration produces `dist\DayFlow\DayFlow.exe`. Distribute the entire `dist\DayFlow` folder so the executable can load its bundled libraries. Build on Windows for the architecture you intend to distribute.

## Local data

By default, DayFlow stores tasks, schedules, routines, focus sessions, and preferences in `%LOCALAPPDATA%\DayFlow\dayflow.sqlite3`. The executable and database live separately, so replacing the executable folder preserves your data. To back up your data, close all DayFlow windows and copy the SQLite file. For an isolated development run, set `DAYFLOW_DATABASE` to a different SQLite file before launching.
