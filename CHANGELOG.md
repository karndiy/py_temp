# Changelog

All notable changes to this project are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

---

## [1.0.0] — 2026-06-27

### Added
- `CLAUDE.md` — project context file for Claude Code sessions
- `CHANGELOG.md` — this file
- `README.md` — setup, usage, and dependency documentation
- `.gitignore` — excludes `env/`, `__pycache__/`, build artifacts, OS/IDE noise
- `requirements.txt` — pinned dependencies (`HardwareMonitor==1.2.1`, `psutil==7.2.2`, `pythonnet==3.1.0`)
- venv at `env/` using Python 3.12.7

### Fixed
- UTF-8 encoding error on Windows PowerShell (`cp1252` could not render box-drawing and block characters)
  — resolved with `sys.stdout.reconfigure(encoding="utf-8")` at startup

---

## [0.4.0] — 2026-06-27

### Changed
- `show_temperature()` on Windows now uses `HardwareMonitor` (LibreHardwareMonitor Python wrapper)
  instead of `psutil`, which returns no data on Windows
- Sensor tree is traversed recursively through `hw.SubHardware` for full coverage (CPU, GPU, motherboard, storage)

### Fixed
- Removed `.Accept(_Visitor())` call — `.Accept()` requires a .NET `IVisitor` implementation;
  a plain Python class is rejected at runtime. Replaced with manual `hw.Update()` + recursion.

### Notes
- Requires Administrator privileges for real sensor readings
- PawnIO driver optional (`winget install PawnIO`) for extended low-level sensor access

---

## [0.3.0] — 2026-06-27

### Added
- `show_system_overview()` — hostname, user, OS build, architecture, Python version, boot time, uptime
- `show_cpu()` — model name via WMI, physical/logical cores, frequency, total + per-core usage bars
- `show_memory()` — RAM and swap/page file with usage bars and GB breakdown
- `show_storage()` — all mounted drives with usage bars and cumulative read/write I/O stats
- `show_gpu()` — GPU name, VRAM, resolution, refresh rate via WMI
- `show_network()` — all active interfaces, MAC, IPv4, sent/received traffic and packet counts
- `show_power()` — battery charge bar, time remaining, design voltage via WMI; Linux sysfs current (mA/V/W)
- `show_top_processes()` — top 8 processes by CPU and by RAM
- `_section()`, `_bar()`, `_fmt_bytes()`, `_wmi_json()`, `_wmi_text()` shared helpers

### Changed
- Replaced all flat `print()` output with structured box-drawing table layout
- Battery time remaining now guards against `POWER_TIME_UNLIMITED` / `POWER_TIME_UNKNOWN` sentinel values

### Removed
- `check_system_temperature()`, `check_electric_current()`, `check_notebook_status()` — replaced by the nine dedicated section functions above

---

## [0.2.0] — 2026-06-27

### Added
- `check_electric_current()` — Windows: WMI battery voltage and status; Linux: sysfs voltage, current (mA), power draw (W)
- ASCII progress bars and status badges (`OK` / `WARM` / `HIGH` / `CRITICAL`) in temperature display

### Changed
- `check_system_temperature()` reformatted as a table with sensor name, temp, bar, status, high, and critical columns

### Fixed
- `None°C` printed for sensors with no high/critical threshold — now shows `N/A`
- Battery time remaining: `divmod` variable naming was misleading (`mins, secs` should have been `total_mins, secs`) — output was correct but code was confusing

---

## [0.1.0] — 2026-06-27

### Added
- `check_system_temperature()` — reads sensors via `psutil.sensors_temperatures()`
- `check_notebook_status()` — OS name, CPU usage (1-second interval), RAM usage in GB, battery level and time remaining
