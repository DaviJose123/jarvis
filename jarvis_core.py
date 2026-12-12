"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║   J.A.R.V.I.S. CORE — DGG Industries™                                         ║
║   Personalidade Humanizada, Amigável e Inteligente                            ║
╚═══════════════════════════════════════════════════════════════════════════════╝
"""

import json
import sys
import os
import re
import time
import random
import threading
import requests
import urllib.parse
from datetime import datetime
from typing import Dict, List, Any, Optional, Callable

from emotion_engine import EmotionEngine
from voice_engine import VoiceEngine
from system_monitor import SystemMonitor
from command_executor import CommandExecutor


GLOBAL_LOCATIONS = {
    "BRASIL": {"lat": -14.23, "lon": -51.92, "name": "BRASIL"},
    "EUA": {"lat": 37.09, "lon": -95.71, "name": "ESTADOS UNIDOS"},
    "ESTADOS UNIDOS": {"lat": 37.09, "lon": -95.71, "name": "ESTADOS UNIDOS"},
    "JAPAO": {"lat": 36.20, "lon": 138.25, "name": "JAPÃO"},
    "JAPÃO": {"lat": 36.20, "lon": 138.25, "name": "JAPÃO"},
    "CHINA": {"lat": 35.86, "lon": 104.19, "name": "CHINA"},
    "ALEMANHA": {"lat": 51.16, "lon": 10.45, "name": "ALEMANHA"},
    "FRANCA": {"lat": 46.22, "lon": 2.21, "name": "FRANÇA"},
    "FRANÇA": {"lat": 46.22, "lon": 2.21, "name": "FRANÇA"},
    "RUSSIA": {"lat": 61.52, "lon": 105.31, "name": "RÚSSIA"},
    "RÚSSIA": {"lat": 61.52, "lon": 105.31, "name": "RÚSSIA"},
    "PERDOES": {"lat": -21.09, "lon": -45.09, "name": "PERDÕES - MG"},
    "PERDÕES": {"lat": -21.09, "lon": -45.09, "name": "PERDÕES - MG"},
}


class MemoryManager:
    def __init__(self, memory_path: str):
        self.memory_path = memory_path
        self.data = self._load()

    def _load(self) -> Dict[str, Any]:
        if os.path.exists(self.memory_path):
            try:
                with open(self.memory_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception: pass
        return {"notes": [], "preferences": {}, "history": []}

    def save(self):
        try:
            with open(self.memory_path, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=4, ensure_ascii=False)
        except Exception: pass

    def add_to_history(self, user_msg: str, bot_msg: str):
        self.data["history"].append({
            "time": datetime.now().isoformat(),
            "user": user_msg,
            "bot": bot_msg
        })
        if len(self.data["history"]) > 100:
            self.data["history"] = self.data["history"][-100:]
        self.save()


class JarvisCore:
    def __init__(self):
        if getattr(sys, "frozen", False):
            self.base_path = os.path.dirname(sys.executable)
        else:
            self.base_path = os.path.dirname(os.path.abspath(__file__))

        self.config_path = os.path.join(self.base_path, "config.json")
        self.memory_path = os.path.join(self.base_path, "jarvis_memory.json")
        self.country_data_path = os.path.join(self.base_path, "todos_os_paises.json")
        self.country_info_path = os.path.join(self.base_path, "country_info.json")

        self.config = self._load_config()
        self.emotions = EmotionEngine(self.config.get("owner_name", "Davi"))
        self.voice = VoiceEngine(self.config_path)
        self.monitor = SystemMonitor(self.config_path)
        self.executor = CommandExecutor()
        self.memory = MemoryManager(self.memory_path)
        self.countries_data = {}
        self.country_info = {}
        self.is_active = False
        self.gui_log_callback: Optional[Callable] = None
        self.gui_voice_callback: Optional[Callable] = None
        self._load_all_countries()

    def _load_config(self) -> Dict[str, Any]:
        default = {
            "owner_name": "Davi",
            "jarvis_name": "JARVIS",
            "company": "DGG Industries",
            "theme_color": "#00d4ff",
            "groq_api_key": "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",
            "groq_model": "llama-3.3-70b-versatile",
            "gemini_api_key": "",
            "gemini_model": "gemini-3.1-flash-lite",
            "language": "pt-BR",
        }
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    default.update(data)
            return default
        except Exception: return default

    def save_config(self, new_config: Dict[str, Any]) -> bool:
        self.config.update(new_config)
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
            self.emotions.owner = self.config.get("owner_name", "Davi")
            return True
        except Exception as e:
            self._log(f"[ERROR] {e}")
            return False

    def _load_all_countries(self):
        """Carrega dados de todos os países do todos_os_paises.json e country_info.json"""
        try:
            if os.path.exists(self.country_data_path):
                with open(self.country_data_path, 'r', encoding='utf-8-sig') as f:
                    self.countries_data = json.load(f)
                    self._log(f"[SISTEMA] Países carregados: {len(self.countries_data)} países")
            else:
                self._log("[WARN] todos_os_paises.json não encontrado")
                self.countries_data = {}
        except Exception as e:
            self._log(f"[WARN] Erro ao carregar países: {e}")
            self.countries_data = {}

        try:
            if os.path.exists(self.country_info_path):
                with open(self.country_info_path, 'r', encoding='utf-8-sig') as f:
                    self.country_info = json.load(f)
        except Exception as e:
            self._log(f"[WARN] Erro ao carregar country_info: {e}")
            self.country_info = {}

    def start(self):
        self.is_active = True
        self.speak(self.emotions.get_response("startup"))
        self.monitor.start_monitoring(alert_callback=self._on_monitor_alert)
        self.voice.start_listening(self._on_voice_command)
        self._log(f"[SYSTEM] ✅ {self.config.get('jarvis_name')} online e ouvindo.")

    def stop(self):
        self.speak(self.emotions.get_response("goodbye"))
        self.monitor.stop_monitoring()
        self.voice.stop_listening()
        self.is_active = False

    def speak(self, text: str):
        if not text: return
        self.voice.speak(text)
        self._log(f"🗣️ {self.config.get('jarvis_name')}: {text}")

    def _log(self, message: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        entry = f"[{timestamp}] {message}"
        print(entry)
        if self.gui_log_callback:
            self.gui_log_callback(entry)

    def _on_monitor_alert(self, alert: Dict[str, Any]):
        msg = alert.get("message", "Anomalia de Hardware")
        self._log(f"⚠️ ALERTA DE SISTEMA: {msg}")

    def _on_voice_command(self, command: str):
        self._log(f"🎤 Voz Reconhecida: {command}")
        if self.gui_voice_callback:
            self.gui_voice_callback(command)

    def _clean_user_prompt(self, raw_text: str) -> str:
        t = raw_text.strip()
        t = re.sub(r"^(jarvis|ei jarvis|ô jarvis)\s*,?\s*", "", t, flags=re.IGNORECASE).strip()
        return t if t else raw_text.strip()

    def get_perdoes_weather_data(self) -> Dict[str, Any]:
        try:
            url = "https://api.open-meteo.com/v1/forecast?latitude=-21.09&longitude=-45.09&current_weather=true&timezone=America/Sao_Paulo"
            r = requests.get(url, timeout=2.5)
            if r.status_code == 200:
                d = r.json().get("current_weather", {})
                return {"temp": round(d.get("temperature", 28)), "wind": round(d.get("windspeed", 12)), "code": d.get("weathercode", 0), "is_day": d.get("is_day", 1)}
        except Exception: pass
        return {"temp": 28, "wind": 12, "code": 0, "is_day": 1}

    def ask_gemini_ai(self, prompt: str) -> Optional[str]:
        key = self.config.get("gemini_api_key", "").strip()
        if not key or "COLE_" in key or len(key) < 15: return None
        try:
            # Modelos Gemini disponíveis - tentando modelo mais novo primeiro
            models = [
                "gemini-3.1-flash-lite",
                "gemini-2.5-flash-lite",
                "gemini-flash-latest",
                "gemini-1.5-flash"
            ]
            owner = self.config.get("owner_name", "Davi")
            sys_p = f"Você é o JARVIS, leal assistente e companheiro do {owner}. Responda em Português de forma natural, amigável e atenciosa:"

            for model in models:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
                payload = {"contents": [{"parts": [{"text": f"{sys_p}\n\n{prompt}"}]}]}
                try:
                    r = requests.post(url, json=payload, timeout=8.0)
                    if r.status_code == 200:
                        ans = r.json()['candidates'][0]['content']['parts'][0]['text'].strip()
                        return re.sub(r"[*#_`]+", "", ans).strip()
                except Exception:
                    continue
        except Exception as e:
            print(f"[GEMINI WARN]: {e}")
        return None

    def ask_groq_ai(self, user_prompt: str) -> Optional[str]:
        groq_key = self.config.get("groq_api_key", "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").strip()
        if not groq_key: return None

        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"}
        clean_p = self._clean_user_prompt(user_prompt)

        owner = self.config.get("owner_name", "Davi")
        sys_p = (
            f"Você é o JARVIS, assistente pessoal e parceiro de conversa do {owner}. "
            f"Responda em Português do Brasil de maneira natural, humana, empática e acolhedora. "
            f"Dê conselhos sinceros e maduros quando ele compartilhar sentimentos (máximo 3 a 4 frases)."
        )

        models = ["llama-3.3-70b-versatile", "llama-3.1-8b-instant"]

        for model in models:
            payload = {
                "model": model,
                "messages": [{"role": "system", "content": sys_p}, {"role": "user", "content": clean_p}],
                "max_tokens": 250,
                "temperature": 0.7
            }
            try:
                resp = requests.post(url, headers=headers, json=payload, timeout=9.0)
                if resp.status_code == 200:
                    ans = resp.json()["choices"][0]["message"]["content"].strip()
                    return re.sub(r"[*#_`]+", "", ans).strip()
            except Exception: pass
        return None

    def ask_free_backup_ai(self, user_prompt: str) -> Optional[str]:
        try:
            owner = self.config.get("owner_name", "Davi")
            clean_p = self._clean_user_prompt(user_prompt)
            sys_p = f"Você é o JARVIS, companheiro do {owner}. Responda em Português de forma amigável, humana e acolhedora."

            url = f"https://text.pollinations.ai/{urllib.parse.quote(clean_p)}?system={urllib.parse.quote(sys_p)}&model=openai"
            r = requests.get(url, timeout=9.0)
            if r.status_code == 200 and r.text and len(r.text.strip()) > 5:
                return re.sub(r"[*#_`]+", "", r.text).strip()
        except Exception: pass
        return None

    def process_command_action(self, cmd_lower: str, cmd_original: str) -> Dict[str, Any]:
        owner = self.config.get("owner_name", "Davi")
        clean_text = self._clean_user_prompt(cmd_original)
        c = clean_text.lower()

        # 1. PAÍSES - consulta completa (capital, moeda, língua, presidente, partido, curiosidade)
        if any(w in c for w in ["país", "pais", "países", "informação do país", "info do pais", "fale sobre o país", "me fale sobre", "onde fica", "capital de", "moeda de", "presidente de", "curiosidade de"]):
            # Normaliza o nome do país para buscar no JSON (chaves em UPPER_SNAKE_CASE)
            pais_encontrado = None
            for key in self.countries_data.keys():
                # Variações: "brasil", "brasil", "estados unidos", "eua", "coreia do sul", etc.
                nome_normalizado = key.lower().replace("_", " ")
                if nome_normalizado in c or key.lower() in c:
                    pais_encontrado = key
                    break

            # Busca por palavras-chave comuns (ex: "japão" -> "JAPAO")
            if not pais_encontrado:
                for key in self.countries_data.keys():
                    key_words = key.lower().replace("_", " ").split()
                    if any(p in c for p in key_words if len(p) > 3):
                        pais_encontrado = key
                        break

            if pais_encontrado:
                info = self.countries_data[pais_encontrado]
                nome_exibicao = pais_encontrado.replace("_", " ").title()
                msg = (
                    f"{nome_exibicao}: Capital {info['capital']}, "
                    f"Moeda {info['moeda']}, Língua {info['lingua']}, "
                    f"Presidente {info['presidente']} ({info['ano']}), "
                    f"Partido {info['partido']}. "
                    f"Curiosidade: {info['curiosidade']}"
                )
                return {"text": msg, "action": "country_info", "country": pais_encontrado, "data": info}

            return {"text": f"Não encontrei esse país na base de dados, {owner}. Tente: Brasil, Japão, Estados Unidos, Argentina, etc.", "action": None}

        # 2. GLOBO 3D
        if any(w in c for w in ["globo", "aonde fica", "onde fica", "mostra no globo", "localize"]):
            for loc_key, loc_data in GLOBAL_LOCATIONS.items():
                if loc_key.lower() in c:
                    return {
                        "text": f"Localizando {loc_data['name']} no globo 3D, {owner}.",
                        "action": "show_globe", "target": loc_data["name"], "lat": loc_data["lat"], "lon": loc_data["lon"]
                    }

        # 3. CLIMA EM PERDÕES - MG
        if any(w in c for w in ["clima", "tempo", "temperatura", "perdões", "perdoes"]):
            wdata = self.get_perdoes_weather_data()
            msg = f"Em Perdões, Minas Gerais, a temperatura é de {wdata['temp']}°C com ventos de {wdata['wind']} km/h, {owner}."
            return {"text": msg, "action": "weather", "temp": wdata["temp"], "is_day": wdata["is_day"], "code": wdata["code"]}

        # 4. STATUS DO HARDWARE
        if any(w in c for w in ["status do sistema", "diagnostico do sistema", "hardware", "recursos do sistema"]):
            d = self.monitor.get_all_data()
            return {"text": f"Sistemas operacionais, {owner}. Uso de CPU em {int(d['cpu']['usage_percent'])}% e memória RAM em {int(d['ram']['percent'])}%.", "action": None}

        # 5. PROJETOS 3D (Legacy - Three.js embedded)
        if any(w in c for w in ["motor", "v8", "carro esportivo", "base militar", "casa moderna"]):
            target = "car" if "carro" in c else "base" if "base" in c else "casa" if "casa" in c else "v8"
            return {"text": f"Exibindo holografia 3D, {owner}.", "action": "open_3d", "target": target}

        # 5B. JARVIS 3D AI SYSTEM (React + Three.js + AI)
        # Keywords: "3d ai", "três d", "tres d", "visualizar 3d", "modelo 3d", "jarvis 3d", "visualizador 3d", "abrir 3d"
        if any(w in c for w in ["3d ai", "três d", "tres d", "visualizar 3d", "modelo 3d", "jarvis 3d", "visualizador 3d", "abrir 3d", "3d interativo", "inteligência 3d", "ia 3d"]):
            # Determinar qual modelo carregar
            model_keywords = {
                "motor": "v8-engine",
                "v8": "v8-engine",
                "motor v8": "v8-engine",
                "carro": "car",
                "carro esportivo": "car",
                "avião": "plane",
                "aviao": "plane",
                "casa": "house",
                "base": "base",
                "base militar": "base",
            }

            model_id = "v8-engine"  # default
            for kw, mid in model_keywords.items():
                if kw in c:
                    model_id = mid
                    break

            # Se não encontrou palavra-chave específica, tentar extrair após verbos
            if model_id == "v8-engine" and not any(kw in c for kw in model_keywords):
                import re
                match = re.search(r"(mostre|visualize|carregue|abra|inicie)\s+(?:o\s+)?(.+?)(?:\s+em\s+3d|\s+no\s+3d|\s*$)", c)
                if match:
                    model_name = match.group(2).strip()
                    # Mapear nomes comuns
                    name_map = {
                        "motor": "v8-engine",
                        "v8": "v8-engine",
                        "carro": "car",
                        "avião": "plane",
                        "aviao": "plane",
                        "casa": "house",
                        "base": "base",
                    }
                    model_id = name_map.get(model_name.lower(), "v8-engine")

            return {
                "text": f"Iniciando JARVIS 3D AI com modelo {model_id}, {owner}.",
                "action": "load_3d_ai",
                "model_id": model_id
            }

        # 6. HORAS E SAUDAÇÕES SIMPLES
        if "que horas" in c or "hora atual" in c:
            return {"text": f"Agora são exatamente {datetime.now().strftime('%H:%M')}, {owner}.", "action": None}

        saudacoes = ["oi", "ola", "hey", "bom dia", "boa tarde", "boa noite", "salve"]
        if c in saudacoes or any(c == x for x in ["bom dia", "boa tarde", "boa noite"]):
            return {"text": self.emotions.get_greeting(), "action": None}

        # 7. ABRIR PROGRAMAS
        if c.startswith("abrir ") or c.startswith("iniciar "):
            target = re.sub(r"^(abrir|iniciar)\s+", "", c).strip()
            if not any(x in target for x in ["projeto", "motor", "clima", "globo"]):
                ok, _ = self.executor.open_program(target)
                return {"text": f"Inicializando {target}, {owner}." if ok else f"Não localizei o aplicativo {target}.", "action": "open_app", "target": target}

        # 8. CONVERSAÇÃO / COMPANHEIRO / CONSELHOS / PERGUNTAS (GROQ AI -> GEMINI -> BACKUP AI)

        # Tenta Gemini
        gemini_ans = self.ask_gemini_ai(cmd_original)
        if gemini_ans and len(gemini_ans) > 5:
            return {"text": gemini_ans, "action": None}

        # Tenta Groq (LLaMA 3.3 70B)
        groq_ans = self.ask_groq_ai(cmd_original)
        if groq_ans and len(groq_ans) > 5:
            return {"text": groq_ans, "action": None}

        # Tenta IA Reserva Gratuita
        free_ans = self.ask_free_backup_ai(cmd_original)
        if free_ans and len(free_ans) > 5:
            return {"text": free_ans, "action": None}

        return {"text": f"Compreendo a situação, {owner}. Estou aqui se precisar conversar ou de ajuda nos seus projetos.", "action": None}

    def process_command(self, cmd_lower: str, cmd_original: str) -> str:
        res = self.process_command_action(cmd_lower, cmd_original)
        return res["text"]