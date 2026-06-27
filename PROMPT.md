# Prompt Template — System Monitor Tool

Use this as a reference prompt when starting a new system monitoring project.

---

## Starter prompt

> Build a Python CLI system monitoring tool as a single file `app.py`.
> Target platform: Windows 11 with Linux fallback paths throughout.
>
> Include these 9 sections in order:
> 1. System Overview — hostname, user, OS build, architecture, Python version, boot time, uptime
> 2. CPU — model (WMI on Windows), cores/threads, frequency, total usage bar, per-core table
> 3. Memory — RAM and swap/page file with usage bars
> 4. Storage — all drives, filesystem, usage bar, cumulative I/O read/write
> 5. GPU — name, VRAM, resolution, refresh rate (WMI)
> 6. Network — all active interfaces, MAC, IPv4, sent/received traffic
> 7. Temperature — use `HardwareMonitor` library on Windows (NOT psutil), psutil fallback on Linux
> 8. Battery & Power — charge bar, time remaining, design voltage via WMI; Linux: sysfs mA/V/W
> 9. Top Processes — top 8 by CPU and top 8 by RAM
>
> Display: box-drawing section headers, █░ usage bars, temperature status badges (OK/WARM/HIGH/CRITICAL).
>
> Also create: `requirements.txt`, `.gitignore`, `README.md`, `CLAUDE.md`, `CHANGELOG.md`.
> Set up a venv named `env`.

---

## Key rules to include in the prompt if needed

| Situation | What to say |
|---|---|
| Temperature not working on Windows | "Use `HardwareMonitor` (pip), call `hw.Update()` manually — do NOT use `Computer.Accept()` or IVisitor" |
| Box characters not rendering | "Add `sys.stdout.reconfigure(encoding='utf-8')` at the very top" |
| Battery time showing garbage | "Guard `secsleft` against `POWER_TIME_UNLIMITED`, `POWER_TIME_UNKNOWN`, and `-1`" |
| CPU percentage all zeros | "Call `cpu_percent(interval=1)` for total; per-core needs two calls or interval" |
| GPU VRAM wrong on some cards | "Check `AdapterRAM > 0 and < 256 * 1024**3` before displaying" |

---

## Lessons from first build (this project)

- `psutil.sensors_temperatures()` is **Linux-only** — returns empty dict on Windows
- `HardwareMonitor` requires **Administrator** to read most sensors on Windows
- **PawnIO** (`winget install PawnIO`) unlocks ring-0 sensors — optional but recommended
- Run with `2>$null` to suppress HardwareMonitor's stderr noise
- `ServiceShell.exe` is a common heavy RAM consumer on Windows
- C: drive can silently fill up — always include a storage section with free space

---

## Global skill

This prompt is also saved as a Claude Code slash command:
`C:\Users\esm-s\.claude\commands\sysmon.md`

Invoke with `/sysmon` in any Claude Code session to rebuild this type of tool from scratch.
