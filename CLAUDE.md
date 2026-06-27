# CLAUDE.md — System Monitor

## What this project is

A single-file Python CLI tool (`app.py`) that prints a full hardware and OS diagnostic report in one run. Designed for Windows 11 but with Linux fallback paths throughout.

## How to run

```powershell
# Activate venv first
env\Scripts\activate

# Normal run (suppresses HardwareMonitor's stderr warnings)
python app.py 2>$null

# Full temperature data — requires elevated terminal
# Right-click terminal → Run as Administrator, then:
python app.py 2>$null
```

## Project structure

```
pytemp/
├── app.py            # Entire project — one file, nine sections
├── requirements.txt  # Pinned deps
├── .gitignore
├── README.md
└── CLAUDE.md
env/                  # venv — never commit this
```

## Environment

- **venv name:** `env` (already created at `d:\py\pytemp\env\`)
- **Python:** 3.12.7
- **Platform:** Windows 11, AMD64

### Installed packages (pinned)

| Package | Version | Role |
|---|---|---|
| `psutil` | 7.2.2 | CPU, RAM, disk, network, battery |
| `HardwareMonitor` | 1.2.1 | Windows temperature via LibreHardwareMonitor |
| `pythonnet` | 3.1.0 | .NET interop for HardwareMonitor |

## Key decisions and context

### Temperature on Windows
`psutil.sensors_temperatures()` returns nothing on Windows — it is Linux-only. The solution is `HardwareMonitor` (pip package), which wraps LibreHardwareMonitorLib via pythonnet. It requires:
1. Admin privileges to read most sensors
2. Optionally: PawnIO driver (`winget install PawnIO`) for ring-0 sensor access

### Visitor pattern was dropped
The initial implementation used `Computer.Accept(_Visitor())` from the LibreHardwareMonitor API. This fails because `.Accept()` requires a .NET `IVisitor` implementation — a plain Python class is rejected. The fix: call `hw.Update()` manually and recurse through `hw.SubHardware` instead. Do not reintroduce the visitor pattern.

### UTF-8 stdout fix
Windows PowerShell defaults to `cp1252`, which can't encode box-drawing characters (`┌─┐│`) or block fill (`█░`). Fixed at the top of `app.py` with:
```python
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
```
Do not remove this line.

### HardwareMonitor stderr noise
When not running as Administrator, the library prints two warnings to stderr:
- `Admin privileges are required...`
- `PawnIO is not installed...`

These are harmless. Suppress with `2>$null` when running. The script handles the no-admin case gracefully and still returns partial data.

## Sections in app.py

| Function | Section |
|---|---|
| `show_system_overview()` | Hostname, OS, uptime |
| `show_cpu()` | Model (WMI), cores, frequency, per-core usage |
| `show_memory()` | RAM + swap |
| `show_storage()` | All drives, I/O stats |
| `show_gpu()` | WMI — name, VRAM, resolution |
| `show_network()` | Interfaces, traffic |
| `show_temperature()` | HardwareMonitor (Windows) / psutil (Linux) |
| `show_power()` | Battery, WMI voltage, Linux sysfs current |
| `show_top_processes()` | Top 8 by CPU and RAM |

## Known machine state (as of 2026-06-27)

- **C: drive critically full** — 99.6% used, only 0.8 GB free
- **RAM at ~88%** — driven by `ServiceShell.exe` (16.8%) and multiple Chrome processes
- **CPU temperature reads 0.0°C** without Admin — not a bug, just no sensor access
- **Battery:** 100%, plugged in, 12.06 V
