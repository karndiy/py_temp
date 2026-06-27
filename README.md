# System Monitor

A command-line system diagnostics tool for Windows (and Linux) that reports everything useful about your machine in one run.

## What it shows

| Section | Details |
|---|---|
| System Overview | Hostname, user, OS build, architecture, boot time, uptime |
| CPU | Model, cores/threads, frequency, total usage, per-core usage |
| Memory | RAM used/available, swap/page file |
| Storage | All drives — size, usage bar, total read/write since boot |
| GPU | Name, VRAM, current resolution and refresh rate |
| Network | All active interfaces — MAC, IPv4, sent/received traffic |
| Temperature | Per-sensor readings with visual bars and status badges (requires Admin on Windows) |
| Battery & Power | Charge %, time remaining, design voltage |
| Top Processes | Top 8 processes by CPU and by RAM |

## Requirements

- Python 3.8+
- Windows 11 / 10 or Linux

## Setup

```bash
# Clone / download the project, then:
python -m venv env
env\Scripts\activate        # Windows
# source env/bin/activate   # Linux / macOS

pip install -r requirements.txt
```

## Usage

```bash
# Normal run
python app.py 2>$null

# Full temperature data (Windows — run terminal as Administrator)
python app.py 2>$null
```

> **Note:** On Windows, temperature sensors require Administrator privileges.
> Right-click your terminal → *Run as Administrator*, then run the script.

## Dependencies

| Package | Version | Purpose |
|---|---|---|
| `psutil` | 7.2.2 | CPU, RAM, disk, network, battery |
| `HardwareMonitor` | 1.2.1 | Hardware temperature sensors on Windows (via LibreHardwareMonitor) |
| `pythonnet` | 3.1.0 | .NET interop layer used by HardwareMonitor |

## Optional: PawnIO driver

HardwareMonitor will warn if PawnIO is not installed. It unlocks additional low-level sensors (ring-0 access). Install it once with:

```powershell
winget install PawnIO
```

## Project structure

```
pytemp/
├── app.py            # Main script
├── requirements.txt  # Pinned dependencies
├── .gitignore
└── README.md
```
