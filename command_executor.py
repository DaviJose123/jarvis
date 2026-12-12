"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║   J.A.R.V.I.S. COMMAND EXECUTOR — DGG Industries™                             ║
║   Módulo de Automação Profunda, Gerenciamento de OS e Controle de Hardware    ║
╚═══════════════════════════════════════════════════════════════════════════════╝
"""

import os
import sys
import time
import json
import shutil
import re
import glob
import subprocess
import webbrowser
import zipfile
import threading
from datetime import datetime
from pathlib import Path
from typing import Tuple, List, Dict, Any, Optional

import pyautogui

# Configurações de segurança do PyAutoGUI para evitar travamentos em bordas
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.1

# Tentativa de importação de bibliotecas nativas do Windows para áudio
try:
    from ctypes import cast, POINTER
    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    PYCAW_AVAILABLE = True
except ImportError:
    PYCAW_AVAILABLE = False

# Tentativa de importação para gerenciamento de janelas
try:
    import pygetwindow as gw
    WINDOW_MANAGER_AVAILABLE = True
except ImportError:
    WINDOW_MANAGER_AVAILABLE = False


class WindowManager:
    """Classe responsável por manipular janelas ativas no sistema operacional."""

    @staticmethod
    def get_all_windows() -> List[str]:
        """Retorna uma lista de títulos de todas as janelas abertas."""
        if not WINDOW_MANAGER_AVAILABLE:
            return ["Gerenciamento de janelas indisponível (pygetwindow não instalado)"]
        try:
            return [w.title for w in gw.getAllWindows() if w.title]
        except Exception:
            return []

    @staticmethod
    def focus_window(title_keyword: str) -> Tuple[bool, str]:
        """Traz uma janela para o primeiro plano baseada em uma palavra-chave."""
        if not WINDOW_MANAGER_AVAILABLE:
            return False, "Módulo de janelas não disponível."
        
        keyword = title_keyword.lower()
        try:
            for w in gw.getAllWindows():
                if keyword in w.title.lower():
                    w.activate()
                    return True, f"Janela '{w.title}' trazida para o foco."
            return False, f"Nenhuma janela encontrada com '{title_keyword}'."
        except Exception as e:
            return False, f"Erro ao focar janela: {e}"

    @staticmethod
    def minimize_all() -> Tuple[bool, str]:
        """Minimiza todas as janelas (Mostra a Área de Trabalho)."""
        try:
            pyautogui.hotkey('win', 'd')
            return True, "Minimizando todas as janelas."
        except Exception as e:
            return False, f"Erro ao minimizar: {e}"


class FileManager:
    """Classe responsável por operações complexas no sistema de arquivos."""

    def __init__(self, base_dir: str = None):
        self.base_dir = base_dir or os.path.expanduser("~")

    def create_file(self, filename: str, content: str = "") -> Tuple[bool, str]:
        """Cria um arquivo de texto no diretório base."""
        path = os.path.join(self.base_dir, filename)
        try:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True, f"Arquivo '{filename}' criado com sucesso."
        except Exception as e:
            return False, f"Erro ao criar arquivo: {e}"

    def read_file(self, filename: str) -> Tuple[bool, str]:
        """Lê o conteúdo de um arquivo de texto."""
        path = os.path.join(self.base_dir, filename)
        try:
            if not os.path.exists(path):
                return False, "Arquivo não encontrado."
            with open(path, 'r', encoding='utf-8') as f:
                return True, f.read()
        except Exception as e:
            return False, f"Erro ao ler arquivo: {e}"

    def list_directory(self, target_dir: str = None) -> Tuple[bool, List[str]]:
        """Lista arquivos e pastas em um diretório."""
        dir_path = target_dir or self.base_dir
        try:
            items = os.listdir(dir_path)
            return True, items
        except Exception as e:
            return False, [f"Erro ao listar diretório: {e}"]

    def zip_directory(self, folder_name: str) -> Tuple[bool, str]:
        """Compacta uma pasta em um arquivo .zip."""
        folder_path = os.path.join(self.base_dir, folder_name)
        zip_path = os.path.join(self.base_dir, f"{folder_name}_backup")
        try:
            shutil.make_archive(zip_path, 'zip', folder_path)
            return True, f"Pasta '{folder_name}' compactada com sucesso."
        except Exception as e:
            return False, f"Erro ao compactar: {e}"


class SystemDiagnostics:
    """Classe para obter informações detalhadas do hardware e SO."""

    @staticmethod
    def get_battery_status() -> Dict[str, Any]:
        """Retorna o status da bateria (se aplicável)."""
        try:
            import psutil
            battery = psutil.sensors_battery()
            if battery:
                return {
                    "percent": battery.percent,
                    "plugged_in": battery.power_plugged,
                    "secs_left": battery.secsleft
                }
            return {"percent": 100, "plugged_in": True}
        except Exception:
            return {"percent": 0, "plugged_in": False}

    @staticmethod
    def get_disk_usage(drive: str = "C:\\") -> Dict[str, Any]:
        """Retorna o uso de disco."""
        try:
            import psutil
            usage = psutil.disk_usage(drive)
            return {
                "total_gb": round(usage.total / (1024**3), 2),
                "used_gb": round(usage.used / (1024**3), 2),
                "free_gb": round(usage.free / (1024**3), 2),
                "percent": usage.percent
            }
        except Exception:
            return {"total_gb": 0, "used_gb": 0, "free_gb": 0, "percent": 0}

    @staticmethod
    def get_installed_software() -> List[str]:
        """Lista softwares instalados via registro do Windows."""
        software_list = []
        try:
            import winreg
            uninstall_key = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, uninstall_key)
            for i in range(0, winreg.QueryInfoKey(key)[0]):
                subkey_name = winreg.EnumKey(key, i)
                subkey = winreg.OpenKey(key, subkey_name)
                try:
                    name = winreg.QueryValueEx(subkey, "DisplayName")[0]
                    if name:
                        software_list.append(name)
                except Exception:
                    pass
        except Exception:
            pass
        return software_list


class CommandExecutor:
    """
    Executor central de comandos do JARVIS.
    Orquestra as subclasses de automação e fornece métodos diretos de OS.
    """

    def __init__(self):
        self.user = os.environ.get("USERNAME", os.environ.get("USER", "Davi"))
        self.window_manager = WindowManager()
        self.file_manager = FileManager(os.path.join(os.path.expanduser("~"), "Desktop"))
        self.diagnostics = SystemDiagnostics()
        
        self.aliases = {
            "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            "google chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            "firefox": r"C:\Program Files\Mozilla Firefox\firefox.exe",
            "edge": "msedge.exe",
            "bloco de notas": "notepad.exe",
            "notepad": "notepad.exe",
            "calculadora": "calc.exe",
            "explorador": "explorer.exe",
            "gerenciador de tarefas": "taskmgr.exe",
            "cmd": "cmd.exe",
            "terminal": "cmd.exe",
            "powershell": "powershell.exe",
            "paint": "mspaint.exe",
            "vscode": "code",
            "code": "code",
            "visual studio code": "code",
            "discord": "discord",
            "spotify": "spotify",
            "steam": "steam",
            "painel de controle": "control.exe",
        }

        self.websites = {
            "youtube": "https://www.youtube.com",
            "google": "https://www.google.com",
            "github": "https://www.github.com",
            "gmail": "https://mail.google.com",
            "whatsapp": "https://web.whatsapp.com",
            "chatgpt": "https://chat.openai.com",
            "netflix": "https://www.netflix.com",
            "twitch": "https://www.twitch.tv",
            "spotify web": "https://open.spotify.com",
            "tradutor": "https://translate.google.com",
            "maps": "https://maps.google.com",
        }

    # ─────────────────────────────────────────────────────────────────
    # GERENCIAMENTO DE APLICATIVOS E PROCESSOS
    # ─────────────────────────────────────────────────────────────────
    def open_program(self, program_name: str) -> Tuple[bool, str]:
        """Abre um programa pelo alias, comando direto ou pesquisa de protocolo."""
        p_clean = program_name.lower().strip()

        if p_clean in self.aliases:
            target = self.aliases[p_clean]
            try:
                subprocess.Popen(target, shell=True)
                return True, f"Inicializando {program_name}."
            except Exception as e:
                return False, f"Falha ao executar alias: {e}"

        try:
            os.system(f'start "" "{p_clean}"')
            return True, f"Executando {program_name} via protocolo do sistema."
        except Exception as e:
            return False, f"Não foi possível localizar ou abrir {program_name}: {e}"

    def close_program(self, program_name: str) -> Tuple[bool, str]:
        """Encerra forçadamente um processo pelo nome do executável."""
        p_clean = program_name.lower().strip().replace(".exe", "")
        try:
            res = os.system(f"taskkill /f /im {p_clean}.exe >nul 2>&1")
            if res == 0:
                return True, f"Processo {p_clean} encerrado com sucesso."
            return False, f"O processo {p_clean} não parecia estar em execução."
        except Exception as e:
            return False, f"Erro ao fechar {program_name}: {e}"

    # ─────────────────────────────────────────────────────────────────
    # NAVEGAÇÃO E BUSCAS NA WEB
    # ─────────────────────────────────────────────────────────────────
    def open_website(self, site_or_url: str) -> Tuple[bool, str]:
        """Abre uma URL direta ou um portal da lista de atalhos."""
        target = site_or_url.lower().strip()
        url = self.websites.get(target, target)

        if not url.startswith(("http://", "https://")):
            url = f"https://{url}"

        try:
            webbrowser.open(url)
            return True, f"Navegando para {site_or_url}."
        except Exception as e:
            return False, f"Falha ao abrir navegador: {e}"

    def search_google(self, query: str) -> Tuple[bool, str]:
        """Realiza uma pesquisa rápida no Google."""
        try:
            encoded_query = webbrowser.quote(query)
            url = f"https://www.google.com/search?q={encoded_query}"
            webbrowser.open(url)
            return True, f"Pesquisando '{query}' no Google."
        except Exception as e:
            return False, f"Erro na busca: {e}"

    def search_youtube(self, query: str) -> Tuple[bool, str]:
        """Abre os resultados de busca diretamente no YouTube."""
        try:
            encoded_query = webbrowser.quote(query)
            url = f"https://www.youtube.com/results?search_query={encoded_query}"
            webbrowser.open(url)
            return True, f"Buscando '{query}' no YouTube."
        except Exception as e:
            return False, f"Erro na busca do YouTube: {e}"

    # ─────────────────────────────────────────────────────────────────
    # CONTROLE DE MÍDIA E ÁUDIO
    # ─────────────────────────────────────────────────────────────────
    def set_volume(self, level: int) -> Tuple[bool, str]:
        """Ajusta o volume do Master Audio do Windows (0 a 100)."""
        level = max(0, min(100, level))
        if PYCAW_AVAILABLE:
            try:
                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                volume = cast(interface, POINTER(IAudioEndpointVolume))
                volume.SetMasterVolumeLevelScalar(level / 100.0, None)
                return True, f"Volume mestre ajustado para {level}%."
            except Exception as e:
                return False, f"Erro no controle PyCAW: {e}"
        else:
            try:
                steps = int(level / 2)
                pyautogui.press("volumemute")
                pyautogui.press("volumeup", presses=steps)
                return True, f"Volume aproximado para {level}%."
            except Exception as e:
                return False, f"Erro ao simular teclas de volume: {e}"

    def media_play_pause(self) -> Tuple[bool, str]:
        """Alterna a reprodução de mídia global."""
        try:
            pyautogui.press("playpause")
            return True, "Comando de Mídia: Play/Pause enviado."
        except Exception as e:
            return False, str(e)

    def media_next(self) -> Tuple[bool, str]:
        """Avança para a próxima faixa de áudio/vídeo."""
        try:
            pyautogui.press("nexttrack")
            return True, "Avançando faixa."
        except Exception as e:
            return False, str(e)

    def media_previous(self) -> Tuple[bool, str]:
        """Retorna para a faixa de áudio/vídeo anterior."""
        try:
            pyautogui.press("prevtrack")
            return True, "Retornando faixa."
        except Exception as e:
            return False, str(e)

    # ─────────────────────────────────────────────────────────────────
    # FERRAMENTAS DO SISTEMA E ENERGIA
    # ────────────────────────────────────────────────────────────────
    def take_screenshot(self, custom_path: str = None) -> Tuple[bool, str]:
        """Captura a tela atual e salva na Área de Trabalho ou diretório customizado."""
        try:
            if not custom_path:
                desktop = os.path.join(os.path.expanduser("~"), "Desktop")
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                custom_path = os.path.join(desktop, f"JARVIS_Capture_{timestamp}.png")

            pyautogui.screenshot().save(custom_path)
            return True, custom_path
        except Exception as e:
            return False, f"Erro ao capturar imagem da tela: {e}"

    def shutdown_pc(self, time_seconds: int = 60) -> Tuple[bool, str]:
        """Agenda o desligamento seguro do computador."""
        try:
            os.system(f"shutdown /s /t {time_seconds}")
            return True, f"Desligamento do sistema agendado para {time_seconds} segundos."
        except Exception as e:
            return False, f"Falha ao agendar desligamento: {e}"

    def restart_pc(self, time_seconds: int = 60) -> Tuple[bool, str]:
        """Agenda a reinicialização do sistema."""
        try:
            os.system(f"shutdown /r /t {time_seconds}")
            return True, f"Reinicialização agendada para {time_seconds} segundos."
        except Exception as e:
            return False, f"Falha ao agendar reinicialização: {e}"

    def cancel_shutdown(self) -> Tuple[bool, str]:
        """Cancela ordens pendentes de desligamento ou reinício."""
        try:
            os.system("shutdown /a >nul 2>&1")
            return True, "Ordens de desligamento devidamente canceladas."
        except Exception as e:
            return False, f"Nenhuma ordem pendente encontrada ou erro: {e}"

    def lock_pc(self) -> Tuple[bool, str]:
        """Bloqueia a sessão do usuário no Windows imediatamente."""
        try:
            os.system("rundll32.exe user32.dll,LockWorkStation")
            return True, "Estação de trabalho bloqueada com sucesso."
        except Exception as e:
            return False, f"Erro ao bloquear estação: {e}"

    # ─────────────────────────────────────────────────────────────────
    # MÉTODOS DE DIAGNÓSTICO E ARQUIVOS (WRAPPERS)
    # ─────────────────────────────────────────────────────────────────
    def get_system_status(self) -> Dict[str, Any]:
        """Retorna um dicionário completo com o status do sistema."""
        return {
            "battery": self.diagnostics.get_battery_status(),
            "disk_c": self.diagnostics.get_disk_usage("C:\\"),
            "open_windows": len(self.window_manager.get_all_windows())
        }

    def create_note(self, filename: str, content: str) -> Tuple[bool, str]:
        """Wrapper para criar arquivos de nota rápida."""
        return self.file_manager.create_file(filename, content)