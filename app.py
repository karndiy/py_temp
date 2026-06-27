import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import psutil
import platform
import subprocess
import json
import datetime
import socket

# ─── helpers ──────────────────────────────────────────────────────────────────

def _bar(used, total, width=24):
    if not total:
        return f"[{'?':^{width}}]"
    ratio  = min(used / total, 1.0)
    filled = int(ratio * width)
    return f"[{'█' * filled}{'░' * (width - filled)}]"

def _section(title):
    inner  = 52
    pad    = (inner - len(title) - 2) // 2
    rpad   = inner - len(title) - 2 - pad
    print(f"\n┌{'─' * inner}┐")
    print(f"│{' ' * pad} {title} {' ' * rpad}│")
    print(f"└{'─' * inner}┘")

def _fmt_bytes(n):
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(n) < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} PB"

def _wmi_json(script, timeout=8):
    try:
        r = subprocess.run(
            ["powershell", "-NoProfile", "-Command", script],
            capture_output=True, text=True, timeout=timeout
        )
        raw = r.stdout.strip()
        return json.loads(raw) if raw and raw not in ("null", "{}") else None
    except Exception:
        return None

def _wmi_text(script, timeout=6):
    try:
        r = subprocess.run(
            ["powershell", "-NoProfile", "-Command", script],
            capture_output=True, text=True, timeout=timeout
        )
        return r.stdout.strip() or None
    except Exception:
        return None


# ─── 1. System Overview ────────────────────────────────────────────────────────

def show_system_overview():
    _section("System Overview")
    boot_dt  = datetime.datetime.fromtimestamp(psutil.boot_time())
    uptime_s = int((datetime.datetime.now() - boot_dt).total_seconds())
    d, rem   = divmod(uptime_s, 86400)
    h, rem   = divmod(rem, 3600)
    m        = rem // 60

    try:
        import getpass
        user = getpass.getuser()
    except Exception:
        user = "Unknown"

    print(f"  Hostname     : {socket.gethostname()}")
    print(f"  User         : {user}")
    print(f"  OS           : {platform.system()} {platform.release()}")
    print(f"  Build        : {platform.version()}")
    print(f"  Architecture : {platform.machine()}  /  Python {platform.python_version()}")
    print(f"  Boot Time    : {boot_dt.strftime('%Y-%m-%d  %H:%M:%S')}")
    print(f"  Uptime       : {d}d {h}h {m}m")


# ─── 2. CPU ───────────────────────────────────────────────────────────────────

def show_cpu():
    _section("CPU")

    if platform.system() == "Windows":
        cpu_name = _wmi_text(
            "(Get-WmiObject Win32_Processor | Select-Object -First 1).Name"
        ) or platform.processor()
    else:
        cpu_name = platform.processor() or "Unknown"

    freq         = psutil.cpu_freq()
    phys_cores   = psutil.cpu_count(logical=False)
    log_threads  = psutil.cpu_count(logical=True)
    usage        = psutil.cpu_percent(interval=1)
    per_core     = psutil.cpu_percent(interval=0, percpu=True)

    print(f"  Model        : {cpu_name.strip()}")
    print(f"  Cores        : {phys_cores} physical  /  {log_threads} logical threads")
    if freq:
        print(f"  Frequency    : {freq.current:,.0f} MHz  (max {freq.max:,.0f} MHz)")
    print(f"  Total Usage  : {usage:.1f}%  {_bar(usage, 100)}")
    print()
    print(f"  Per-Core Usage:")
    cols = 4
    for i, pct in enumerate(per_core):
        end = "\n" if (i + 1) % cols == 0 or i == len(per_core) - 1 else "  "
        print(f"    Core {i:<2}  {pct:>5.1f}%", end=end)
    if len(per_core) % cols != 0:
        print()


# ─── 3. Memory ────────────────────────────────────────────────────────────────

def show_memory():
    _section("Memory")
    ram  = psutil.virtual_memory()
    swap = psutil.swap_memory()

    total_gb = ram.total     / 1024**3
    used_gb  = ram.used      / 1024**3
    avail_gb = ram.available / 1024**3

    print(f"  RAM")
    print(f"    Total      : {total_gb:.2f} GB")
    print(f"    Used       : {used_gb:.2f} GB  ({ram.percent:.1f}%)  {_bar(ram.used, ram.total)}")
    print(f"    Available  : {avail_gb:.2f} GB")
    if hasattr(ram, "cached") and ram.cached:
        print(f"    Cached     : {ram.cached / 1024**3:.2f} GB")

    print()
    print(f"  Swap / Page File")
    if swap.total:
        print(f"    Total      : {swap.total / 1024**3:.2f} GB")
        print(f"    Used       : {swap.used  / 1024**3:.2f} GB  ({swap.percent:.1f}%)  {_bar(swap.used, swap.total)}")
        print(f"    Free       : {swap.free  / 1024**3:.2f} GB")
    else:
        print(f"    No swap / page file configured.")


# ─── 4. Storage ───────────────────────────────────────────────────────────────

def show_storage():
    _section("Storage")
    io_all = psutil.disk_io_counters(perdisk=True)

    for part in psutil.disk_partitions(all=False):
        try:
            usage = psutil.disk_usage(part.mountpoint)
        except (PermissionError, OSError):
            continue

        print(f"\n  {part.device}  →  {part.mountpoint}  [{part.fstype or '?'}]")
        print(f"    Total      : {usage.total / 1024**3:.1f} GB")
        print(f"    Used       : {usage.used  / 1024**3:.1f} GB  ({usage.percent:.1f}%)  {_bar(usage.used, usage.total)}")
        print(f"    Free       : {usage.free  / 1024**3:.1f} GB")

        # match I/O counters — try drive letter, then device path fragments
        dev = part.device.rstrip("\\/")
        io  = io_all.get(dev) or next(
            (v for k, v in io_all.items() if k in dev or dev.endswith(k)), None
        )
        if io:
            print(f"    Read       : {_fmt_bytes(io.read_bytes)}  |  {io.read_count:,} ops")
            print(f"    Written    : {_fmt_bytes(io.write_bytes)}  |  {io.write_count:,} ops")


# ─── 5. GPU ───────────────────────────────────────────────────────────────────

def show_gpu():
    _section("GPU")
    if platform.system() != "Windows":
        print("  GPU via WMI is Windows-only. On Linux use: nvidia-smi  or  lspci -v")
        return

    data = _wmi_json(
        "Get-WmiObject Win32_VideoController | "
        "Select-Object Name, AdapterRAM, CurrentRefreshRate, "
        "CurrentHorizontalResolution, CurrentVerticalResolution | "
        "ConvertTo-Json -Compress"
    )
    if not data:
        print("  No GPU info returned by WMI.")
        return

    gpus = data if isinstance(data, list) else [data]
    for i, gpu in enumerate(gpus):
        name   = gpu.get("Name") or "Unknown"
        vram   = gpu.get("AdapterRAM")
        hz     = gpu.get("CurrentRefreshRate")
        width  = gpu.get("CurrentHorizontalResolution")
        height = gpu.get("CurrentVerticalResolution")

        print(f"\n  [ GPU {i} ]  {name}")
        if vram and 0 < vram < 256 * 1024**3:
            print(f"    VRAM       : {vram / 1024**3:.1f} GB")
        if width and height:
            print(f"    Resolution : {width} × {height}  @  {hz or '?'} Hz")


# ─── 6. Network ───────────────────────────────────────────────────────────────

def show_network():
    _section("Network")
    addrs  = psutil.net_if_addrs()
    stats  = psutil.net_if_stats()
    io_net = psutil.net_io_counters(pernic=True)

    for iface, addr_list in addrs.items():
        st = stats.get(iface)
        if st and not st.isup:
            continue

        ipv4 = next((a.address for a in addr_list if a.family == 2),   None)
        mac  = next((a.address for a in addr_list if a.family == psutil.AF_LINK), None)
        io   = io_net.get(iface)
        spd  = f"{st.speed} Mbps" if st and st.speed else "?"

        print(f"\n  [ {iface} ]  speed: {spd}")
        if mac:
            print(f"    MAC        : {mac}")
        if ipv4:
            print(f"    IPv4       : {ipv4}")
        if io:
            print(f"    Sent       : {_fmt_bytes(io.bytes_sent)}  ({io.packets_sent:,} pkts)")
            print(f"    Received   : {_fmt_bytes(io.bytes_recv)}  ({io.packets_recv:,} pkts)")
            errs = io.errin + io.errout + io.dropin + io.dropout
            if errs:
                print(f"    Errors/Drop: {errs}")


# ─── 7. Temperature ───────────────────────────────────────────────────────────

def show_temperature():
    _section("Temperature Sensors")

    def _tbar(cur, high, crit, w=20):
        lim = crit or high
        if not lim:
            return " " * (w + 2)
        filled = int(min(cur / lim, 1.0) * w)
        return f"[{'█'*filled}{'░'*(w-filled)}]"

    def _tstatus(cur, high, crit):
        if crit is not None and cur >= crit:        return "!! CRITICAL"
        if high is not None and cur >= high:        return "!  HIGH    "
        if high is not None and cur >= high * 0.8:  return "~  WARM    "
        return "   OK      "

    def _print_rows(rows):
        print(f"  {'Sensor':<22} {'Temp':>7}   {'Bar':<24}  Status       High    Crit")
        print(f"  {'─'*22} {'─'*7}   {'─'*24}  {'─'*11}  {'─'*6}  {'─'*6}")
        for label, cur, high, crit in rows:
            high_s = f"{high:.0f}°C" if high is not None else "   N/A"
            crit_s = f"{crit:.0f}°C" if crit is not None else "   N/A"
            print(
                f"  {label[:22]:<22} {cur:>6.1f}°C  "
                f"{_tbar(cur, high, crit)}  "
                f"{_tstatus(cur, high, crit)}  "
                f"{high_s:>6}  {crit_s:>6}"
            )

    # ── Windows: HardwareMonitor (LibreHardwareMonitor Python wrapper) ─────────
    if platform.system() == "Windows":
        try:
            from HardwareMonitor.Hardware import Computer

            c = Computer()
            c.IsCpuEnabled         = True
            c.IsGpuEnabled         = True
            c.IsMotherboardEnabled = True
            c.IsStorageEnabled     = True
            c.Open()

            def _collect(hw, parent=""):
                hw.Update()
                name = f"{parent} / {hw.Name}" if parent else str(hw.Name)
                rows = [
                    (str(s.Name), float(s.Value), None, None)
                    for s in hw.Sensors
                    if str(s.SensorType) == "Temperature" and s.Value is not None
                ]
                out = [(name, rows)] if rows else []
                for sh in hw.SubHardware:
                    out += _collect(sh, name)
                return out

            groups = []
            for hw in c.Hardware:
                groups += _collect(hw)
            c.Close()

            if not groups:
                print("  No temperature data returned.")
                print("  Tip: Run this script as Administrator for full sensor access.")
                return

            for group_name, rows in groups:
                print(f"\n  [ {group_name} ]")
                _print_rows(rows)
            return

        except ImportError:
            print("  HardwareMonitor library not installed.")
            print()
            print("  Install:   pip install HardwareMonitor")
            print("  Then re-run this script as Administrator.")
            return
        except Exception as e:
            print(f"  HardwareMonitor error: {e}")
            print("  Tip: Run this script as Administrator.")
            return

    # ── Linux / macOS: psutil ──────────────────────────────────────────────────
    try:
        temps = psutil.sensors_temperatures()
        if not temps:
            print("  No temperature sensors detected via psutil.")
            return
        for name, entries in temps.items():
            print(f"\n  [ {name} ]")
            _print_rows([(e.label or "Main", e.current, e.high, e.critical) for e in entries])
    except AttributeError:
        print("  Temperature reading not supported on this OS via psutil.")


# ─── 8. Battery & Power ───────────────────────────────────────────────────────

def show_power():
    _section("Battery & Power")

    if hasattr(psutil, "sensors_battery"):
        bat = psutil.sensors_battery()
        if bat:
            plugged = "Plugged In" if bat.power_plugged else "On Battery"
            print(f"  Charge       : {bat.percent:.0f}%  {_bar(bat.percent, 100)}  ({plugged})")
            unknown = {psutil.POWER_TIME_UNLIMITED, psutil.POWER_TIME_UNKNOWN, -1}
            if not bat.power_plugged and int(bat.secsleft) not in unknown:
                hrs, rem = divmod(int(bat.secsleft), 3600)
                mins     = rem // 60
                print(f"  Time Left    : {hrs}h {mins:02d}m")
        else:
            print("  Battery      : No battery detected (desktop PC?).")

    if platform.system() == "Windows":
        status_map = {
            1: "Discharging", 2: "AC / Plugged In", 3: "Fully Charged",
            4: "Low",         5: "Critical",        6: "Charging",
            7: "Charging – High", 8: "Charging – Low", 11: "Partially Charged",
        }
        data = _wmi_json(
            "$b = Get-WmiObject Win32_Battery | "
            "Select-Object EstimatedChargeRemaining, BatteryStatus, DesignVoltage; "
            "if ($b) { $b | ConvertTo-Json -Compress } else { 'null' }"
        )
        if data and isinstance(data, dict):
            vmv = data.get("DesignVoltage")
            sc  = data.get("BatteryStatus")
            if vmv:
                print(f"  Design Volt  : {vmv / 1000:.2f} V")
            if sc:
                print(f"  WMI Status   : {status_map.get(sc, f'Code {sc}')}")

        print()
        print("  Live current (mA) is not exposed by Windows without hardware drivers.")
        print("  Recommended tools: HWiNFO64 · AIDA64 · manufacturer power utility")

    elif platform.system() == "Linux":
        import os as _os
        psu = "/sys/class/power_supply"
        if _os.path.exists(psu):
            for s in sorted(_os.listdir(psu)):
                path = f"{psu}/{s}"
                def _r(f):
                    try:
                        return open(f"{path}/{f}").read().strip()
                    except OSError:
                        return None
                v, c, p = _r("voltage_now"), _r("current_now"), _r("power_now")
                print(f"\n  [ {s} ]")
                if v: print(f"    Voltage    : {int(v)/1_000_000:.3f} V")
                if c:
                    ma = int(c) / 1_000
                    print(f"    Current    : {ma:,.1f} mA  ({ma/1000:.3f} A)")
                if p: print(f"    Power Draw : {int(p)/1_000_000:.2f} W")


# ─── 9. Top Processes ─────────────────────────────────────────────────────────

def show_top_processes(n=8):
    _section("Top Processes")
    procs = []
    for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent", "status"]):
        try:
            procs.append(p.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

    hdr = f"  {'PID':>6}  {'Process Name':<30}  {'CPU%':>6}  {'RAM%':>6}  Status"
    div = f"  {'─'*6}  {'─'*30}  {'─'*6}  {'─'*6}  {'─'*12}"

    def _row(p):
        return (f"  {p['pid']:>6}  {(p['name'] or '')[:30]:<30}  "
                f"{p['cpu_percent'] or 0:>6.1f}  {p['memory_percent'] or 0:>6.1f}  "
                f"{p['status'] or ''}")

    print(f"\n  By CPU  (top {n})")
    print(hdr); print(div)
    for p in sorted(procs, key=lambda x: x["cpu_percent"] or 0, reverse=True)[:n]:
        print(_row(p))

    print(f"\n  By RAM  (top {n})")
    print(hdr); print(div)
    for p in sorted(procs, key=lambda x: x["memory_percent"] or 0, reverse=True)[:n]:
        print(_row(p))


# ─── main ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    show_system_overview()
    show_cpu()
    show_memory()
    show_storage()
    show_gpu()
    show_network()
    show_temperature()
    show_power()
    show_top_processes()
