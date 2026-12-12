"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║   J.A.R.V.I.S. VOICE ENGINE — DGG Industries™                                 ║
║   Captura via Microfone Padrão do Windows + Fila de Fala (SAPI5/ElevenLabs)   ║
╚═══════════════════════════════════════════════════════════════════════════════╝
"""

import os
import sys
import time
import json
import queue
import tempfile
import threading
import subprocess
import requests
import speech_recognition as sr

try:
    import pythoncom
    import win32com.client
    WIN32_SAPI_AVAILABLE = True
except ImportError:
    WIN32_SAPI_AVAILABLE = False

try:
    import pyttsx3
    PYTTSX3_AVAILABLE = True
except ImportError:
    PYTTSX3_AVAILABLE = False


class VoiceEngine:
    def __init__(self, config_path="config.json"):
        self.config_path = config_path
        self.config = self._load_config(config_path)
        
        self.api_key = self.config.get("elevenlabs_api_key", "")
        self.voice_id = self.config.get("elevenlabs_voice_id", "9lztKCLa2foaoDsph8xO")
        self.model_id = self.config.get("elevenlabs_model", "eleven_flash_v2_5")
        
        self.is_speaking = False
        self.is_listening = False
        self.callback_on_status = None
        self.callback_on_command = None

        self.speech_queue = queue.Queue()
        self.tts_thread = threading.Thread(target=self._tts_worker, daemon=True)
        self.tts_thread.start()

        # Configuração do Reconhecedor de Voz
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = 300
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.dynamic_energy_adjustment_damping = 0.15
        self.recognizer.dynamic_energy_ratio = 1.5
        self.recognizer.pause_threshold = 1.2  # Permite pausas naturais ao falar frases longas

    def _load_config(self, config_path):
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {}

    def reload_config(self):
        self.config = self._load_config(self.config_path)
        self.api_key = self.config.get("elevenlabs_api_key", "")
        self.voice_id = self.config.get("elevenlabs_voice_id", "9lztKCLa2foaoDsph8xO")
        self.model_id = self.config.get("elevenlabs_model", "eleven_flash_v2_5")

    def _safe_status(self, status, detail=""):
        if self.callback_on_status:
            try:
                self.callback_on_status(status, detail)
            except Exception:
                pass

    def _speak_windows_native(self, text: str):
        clean_text = text.replace('"', '').replace("'", "").replace('\n', ' ')
        if WIN32_SAPI_AVAILABLE:
            try:
                pythoncom.CoInitialize()
                speaker = win32com.client.Dispatch("SAPI.SpVoice")
                speaker.Rate = 1
                speaker.Speak(clean_text)
                return True
            except Exception:
                pass

        if PYTTSX3_AVAILABLE:
            try:
                eng = pyttsx3.init('sapi5')
                eng.setProperty('rate', 180)
                eng.say(clean_text)
                eng.runAndWait()
                return True
            except Exception:
                pass

        try:
            ps_cmd = f"Add-Type –AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; $s.Rate = 1; $s.Speak('{clean_text}')"
            subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, timeout=10)
            return True
        except Exception:
            pass

        return False

    def _tts_worker(self):
        while True:
            text = self.speech_queue.get()
            if text is None:
                break
            if text.strip():
                self.is_speaking = True
                self._safe_status("speaking", text)
                print(f"🗣️ [JARVIS FALANDO]: '{text}'")

                spoken_ok = False
                self.reload_config()

                if self.api_key and "sk_" in self.api_key:
                    try:
                        url = f"https://api.elevenlabs.io/v1/text-to-speech/{self.voice_id}"
                        headers = {"xi-api-key": self.api_key, "Content-Type": "application/json", "Accept": "audio/mpeg"}
                        payload = {"text": text, "model_id": self.model_id, "voice_settings": {"stability": 0.45, "similarity_boost": 0.85}}
                        resp = requests.post(url, headers=headers, json=payload, timeout=5.0)
                        if resp.status_code == 200 and resp.content:
                            import pygame
                            if not pygame.mixer.get_init():
                                pygame.mixer.init()
                            out_path = os.path.join(tempfile.gettempdir(), f"eleven_{int(time.time()*1000)}.mp3")
                            with open(out_path, 'wb') as f:
                                f.write(resp.content)
                            
                            pygame.mixer.music.load(out_path)
                            pygame.mixer.music.play()
                            while pygame.mixer.music.get_busy() and self.is_speaking:
                                time.sleep(0.05)
                            pygame.mixer.music.unload()
                            try:
                                os.remove(out_path)
                            except Exception:
                                pass
                            spoken_ok = True
                    except Exception:
                        pass

                if not spoken_ok:
                    self._speak_windows_native(text)

                self.is_speaking = False
                self._safe_status("idle", "")
            self.speech_queue.task_done()

    def speak(self, text: str):
        if text and str(text).strip():
            self.speech_queue.put(str(text))

    def stop_speaking(self):
        self.is_speaking = False

    def start_listening(self, callback):
        self.callback_on_command = callback
        self.is_listening = True
        threading.Thread(target=self._listen_loop, daemon=True).start()
        print("[VOICE] 🎤 Microfone padrão do Windows ativado.")

    def stop_listening(self):
        self.is_listening = False

    def _listen_loop(self):
        """Escuta contínua utilizando o microfone padrão do sistema operacional."""
        while self.is_listening:
            try:
                with sr.Microphone() as source:
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.4)
                    self._safe_status("listening", "Ouvindo...")
                    # Permite até 15 segundos de frase contínua
                    audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=15)
                    
                    self._safe_status("processing", "Processando...")
                    text = self.recognizer.recognize_google(audio, language="pt-BR")
                    
                    if text and text.strip() and self.callback_on_command:
                        print(f"\n🎤 [MICROFONE PADRÃO CAPTOU]: {text}\n")
                        self.callback_on_command(text)
            except sr.WaitTimeoutError:
                pass
            except sr.UnknownValueError:
                pass
            except Exception as e:
                print(f"[MIC ERROR]: {e}")
                time.sleep(0.5)
            finally:
                self._safe_status("idle", "")