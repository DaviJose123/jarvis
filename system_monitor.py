"""
╔═══════════════════════════════════════════════════════════╗
║   JARVIS SYSTEM MONITOR — DAVI Industries                 ║
║   Versão Otimizada (Baixo consumo de CPU)                ║
╚═══════════════════════════════════════════════════════════╝
"""

import psutil
import platform
import threading
import time
import json
import os

try:
    import GPUtil
    GPU_AVAILABLE = True
except ImportError:
    GPU_AVAILABLE = False

try:
    import wmi
    WMI_AVAILABLE = True
except ImportError:
    WMI_AVAILABLE = False


class SystemMonitor:
    def __init__(self, config_path="config.json"):
        self.config = self._load_config(config_path)
        self.monitoring = False
        self.cached_cpu_temp = None
        self.last_alerts = {}

        # ── Cache de Aplicativos (Evita travar a CPU varrendo processos) ──
        self._cached_apps = {
            "Discord": False,
            "Visual Studio Code": False,
            "Spotify": False,
            "Steam": False,
        }
        self._last_app_check = 0

        # ── Rede: snapshot inicial ──
        _snap = psutil.net_io_counters()
        self._last_sent = _snap.bytes_sent
        self._last_recv = _snap.bytes_recv
        self._last_t = time.monotonic()
        self.download_mbps = 0.0
        self.upload_mbps = 0.0

        self.limits = {
            "cpu_temp": self.config.get("alert_cpu_temp", 85),
            "gpu_temp": self.config.get("alert_gpu_temp", 90),
            "cpu_usage": self.config.get("alert_cpu_usage", 95),
            "ram_usage": self.config.get("alert_ram_usage", 90),
            "disk_usage": 95,
        }

        self.wmi_obj = None
        if WMI_AVAILABLE:
            for ns in ["root\\OpenHardwareMonitor", "root\\LibreHardwareMonitor"]:
                try:
                    self.wmi_obj = wmi.WMI(namespace=ns)
                    break
                except Exception:
                    pass

    def _load_config(self, path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    # ──────────────────────────────────────────────────────
    # REDE — cálculo real de Mbps
    # ──────────────────────────────────────────────────────
    def _update_net(self):
        now = time.monotonic()
        snap = psutil.net_io_counters()
        dt = now - self._last_t

        if dt < 0.5:  # muito rápido → pula
            return

        recv_diff = snap.bytes_recv - self._last_recv
        sent_diff = snap.bytes_sent - self._last_sent

        # bytes → Megabits por segundo
        self.download_mbps = round(max(0.0, (recv_diff * 8) / (dt * 1_048_576)), 1)
        self.upload_mbps = round(max(0.0, (sent_diff * 8) / (dt * 1_048_576)), 1)

        self._last_recv = snap.bytes_recv
        self._last_sent = snap.bytes_sent
        self._last_t = now

    # ──────────────────────────────────────────────────────
    # MONITORAMENTO
    # ──────────────────────────────────────────────────────
    def start_monitoring(self, data_callback=None, alert_callback=None, interval=2.0):
        self.monitoring = True
        self.data_callback = data_callback
        self.alert_callback = alert_callback

        threading.Thread(target=self._temp_worker, daemon=True).start()

        def loop():
            while self.monitoring:
                try:
                    data = self.get_all_data()
                    if self.data_callback:
                        self.data_callback(data)
                    alerts = self.check_alerts(data)
                    if alerts and self.alert_callback:
                        for a in alerts:
                            self.alert_callback(a)
                    time.sleep(interval)
                except Exception:
                    time.sleep(2)

        threading.Thread(target=loop, daemon=True).start()

    def stop_monitoring(self):
        self.monitoring = False

    def _temp_worker(self):
        while self.monitoring:
            temp = None
            if self.wmi_obj:
                try:
                    for s in self.wmi_obj.Sensor():
                        if s.SensorType == "Temperature" and "CPU" in s.Name:
                            temp = round(s.Value, 1)
                            break
                except Exception:
                    pass
            self.cached_cpu_temp = temp
            time.sleep(5)

    # ──────────────────────────────────────────────────────
    # VERIFICAÇÃO DE APPS (OTIMIZADA)
    # ──────────────────────────────────────────────────────
    def _check_apps(self):
        now = time.time()
        # Só varre a lista inteira de processos a cada 10 segundos
        if now - self._last_app_check < 10:
            return self._cached_apps

        self._last_app_check = now
        apps = {
            "Discord": False,
            "Visual Studio Code": False,
            "Spotify": False,
            "Steam": False,
        }
        try:
            for proc in psutil.process_iter(["name"]):
                try:
                    pn = (proc.info["name"] or "").lower()
                    if "discord" in pn:
                        apps["Discord"] = True
                    elif "code" in pn:
                        apps["Visual Studio Code"] = True
                    elif "spotify" in pn:
                        apps["Spotify"] = True
                    elif "steam" in pn:
                        apps["Steam"] = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    pass
        except Exception:
            pass

        self._cached_apps = apps
        return apps

    # ──────────────────────────────────────────────────────
    # DADOS COMPLETOS
    # ──────────────────────────────────────────────────────
    def get_all_data(self):
        self._update_net()

        cpu_usage = psutil.cpu_percent(interval=None)
        freq = None
        try:
            f = psutil.cpu_freq()
            if f:
                freq = {"current": round(f.current)}
        except Exception:
            pass

        gpu_data = {"name": "N/A", "usage_percent": 0, "temperature": None}
        if GPU_AVAILABLE:
            try:
                gpus = GPUtil.getGPUs()
                if gpus:
                    gpu_data = {
                        "name": gpus[0].name,
                        "usage_percent": round(gpus[0].load * 100, 1),
                        "temperature": gpus[0].temperature,
                    }
            except Exception:
                pass

        ram = psutil.virtual_memory()

        ssd_pct = ssd_free = 0
        try:
            u = psutil.disk_usage("C:\\")
            ssd_pct = u.percent
            ssd_free = round(u.free / (1024**3), 1)
        except Exception:
            pass

        return {
            "cpu": {
                "usage_percent": cpu_usage,
                "temperature": self.cached_cpu_temp,
                "frequency": freq,
            },
            "gpu": gpu_data,
            "ram": {
                "percent": ram.percent,
                "used_gb": round(ram.used / (1024**3), 1),
                "total_gb": round(ram.total / (1024**3), 1),
            },
            "ssd": {
                "percent": ssd_pct,
                "free_gb": ssd_free,
            },
            "network": {
                "download_mbps": self.download_mbps,
                "upload_mbps": self.upload_mbps,
            },
            "os_info": f"{platform.system()} {platform.release()}",
            "running_apps": self._check_apps(),
        }

    # ──────────────────────────────────────────────────────
    # ALERTAS
    # ──────────────────────────────────────────────────────
    def check_alerts(self, data):
        alerts = []
        now = time.time()
        cool = 180

        if data["ram"]["percent"] > self.limits["ram_usage"]:
            if now - self.last_alerts.get("ram", 0) > cool:
                alerts.append(
                    {
                        "type": "warning",
                        "message": f"Uso de RAM em {data['ram']['percent']}%",
                    }
                )
                self.last_alerts["ram"] = now
        else:
            self.last_alerts.pop("ram", None)

        if data["cpu"]["usage_percent"] > self.limits["cpu_usage"]:
            if now - self.last_alerts.get("cpu", 0) > cool:
                alerts.append(
                    {
                        "type": "warning",
                        "message": f"Uso da CPU em {data['cpu']['usage_percent']}%",
                    }
                )
                self.last_alerts["cpu"] = now
        else:
            self.last_alerts.pop("cpu", None)

        return alerts