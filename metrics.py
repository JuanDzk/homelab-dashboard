"""
Homelab Dashboard — Recolección de métricas
Obtiene métricas del servidor ubuntu-kun via SSH.
"""

import re
from ssh_client import run_command


def get_memory() -> dict:
    """RAM total, usada y porcentaje."""
    out = run_command("free -b | grep Mem")
    parts = out.split()
    total = int(parts[1])
    used  = int(parts[2])
    pct   = round(used / total * 100, 1)
    return {
        "total_gb": round(total / 1024**3, 1),
        "used_gb":  round(used  / 1024**3, 1),
        "percent":  pct,
    }


def get_cpu() -> dict:
    """Uso de CPU promedio (1 segundo de muestreo)."""
    out = run_command(
        "top -bn1 | grep 'Cpu(s)' | awk '{print $2}'"
    )
    try:
        percent = float(out.replace(",", "."))
    except ValueError:
        percent = 0.0
    return {"percent": round(percent, 1)}


def get_temperature() -> dict:
    """Temperatura de la CPU en grados Celsius."""
    out = run_command(
        "cat /sys/class/hwmon/hwmon0/temp1_input 2>/dev/null || echo '0'"
    )
    try:
        temp = round(int(out) / 1000, 1)
    except ValueError:
        temp = 0.0
    return {"celsius": temp}


def get_disks() -> list[dict]:
    """Estado de los discos principales."""
    out = run_command("df -B1 /dev/sda2 /mnt/bodega 2>/dev/null | tail -n +2")
    disks = []
    labels = {"/": "Sistema (sda2)", "/mnt/bodega": "Bodega (sdb1)"}
    for line in out.splitlines():
        parts = line.split()
        if len(parts) < 6:
            continue
        mount   = parts[5]
        total   = int(parts[1])
        used    = int(parts[2])
        percent = round(used / total * 100, 1)
        disks.append({
            "mount":    mount,
            "label":    labels.get(mount, mount),
            "total_gb": round(total / 1024**3, 1),
            "used_gb":  round(used  / 1024**3, 1),
            "percent":  percent,
        })
    return disks


def get_containers() -> list[dict]:
    """Estado de los contenedores Docker."""
    out = run_command(
        "sudo docker ps -a --format '{{.Names}}|{{.Status}}|{{.Image}}' 2>/dev/null"
    )
    containers = []
    for line in out.splitlines():
        if not line.strip():
            continue
        parts = line.split("|")
        if len(parts) < 3:
            continue
        name, status, image = parts[0], parts[1], parts[2]
        running = status.lower().startswith("up")
        containers.append({
            "name":    name,
            "image":   image,
            "status":  status,
            "running": running,
        })
    return containers


def get_uptime() -> str:
    """Uptime del servidor en formato legible."""
    out = run_command("uptime -p")
    return out.replace("up ", "")


def collect_all() -> dict:
    """Recolecta todas las métricas en un solo dict."""
    try:
        return {
            "memory":     get_memory(),
            "cpu":        get_cpu(),
            "temperature":get_temperature(),
            "disks":      get_disks(),
            "containers": get_containers(),
            "uptime":     get_uptime(),
            "host":       "ubuntu-kun",
            "ok":         True,
        }
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
