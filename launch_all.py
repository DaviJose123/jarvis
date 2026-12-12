#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
JARVIS + 3D AI - Launcher Único
Inicia tudo com um comando: python launch_all.py
Copie este arquivo para F:\jarvis\launch_all.py e execute de lá.
"""
import os
import sys
import subprocess
import threading
import time
import signal
import atexit

# Detecta diretório base (onde o script está rodando)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JARVIS_DIR = BASE_DIR
BACKEND_DIR = os.path.join(BASE_DIR, "jarvis-3d-ai", "backend")
FRONTEND_DIR = os.path.join(BASE_DIR, "gui", "jarvis_3d_frontend")

processes = []

def cleanup():
    """Mata todos os processos ao sair"""
    print("\n🛑 Encerrando processos...")
    for p in processes:
        try:
            if p.poll() is None:
                p.terminate()
                p.wait(timeout=3)
        except Exception:
            try:
                p.kill()
            except Exception:
                pass
    print("✅ Todos os processos encerrados.")

atexit.register(cleanup)

def signal_handler(sig, frame):
    cleanup()
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)


def check_frontend_build():
    """Verifica se o build do frontend existe"""
    index_html = os.path.join(FRONTEND_DIR, "index.html")
    return os.path.exists(index_html)


def start_backend():
    """Inicia o backend FastAPI do 3D AI"""
    print("🚀 Iniciando BACKEND 3D AI (porta 8765)...")

    venv_python = os.path.join(BACKEND_DIR, "venv", "Scripts", "python.exe")
    if not os.path.exists(venv_python):
        print("   📦 Criando venv e instalando dependências (primeira vez)...")
        subprocess.run([sys.executable, "-m", "venv", "venv"], cwd=BACKEND_DIR, check=True)
        subprocess.run([venv_python, "-m", "pip", "install", "-r", "requirements.txt"], cwd=BACKEND_DIR, check=True)

    env = os.environ.copy()
    env["PYTHONUNBUFFERED"] = "1"

    p = subprocess.Popen(
        [venv_python, "main.py"],
        cwd=BACKEND_DIR,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        encoding='utf-8',
        errors='replace'
    )
    processes.append(p)

    def read_output():
        for line in iter(p.stdout.readline, ''):
            if line:
                print(f"[BACKEND] {line.rstrip()}")

    threading.Thread(target=read_output, daemon=True).start()
    return p


def wait_backend_ready(timeout=30):
    """Aguarda backend responder"""
    import requests
    print("⏳ Aguardando backend ficar pronto...")
    start = time.time()
    while time.time() - start < timeout:
        try:
            r = requests.get("http://localhost:8765/api/health", timeout=2)
            if r.status_code == 200:
                print("✅ Backend 3D AI online!")
                return True
        except Exception:
            pass
        time.sleep(1)
    print("⚠️ Backend pode não estar pronto (timeout)")
    return False


def start_jarvis():
    """Inicia o JARVIS principal"""
    print("🤖 Iniciando JARVIS principal...")

    p = subprocess.Popen(
        [sys.executable, "main.py"],
        cwd=JARVIS_DIR,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        encoding='utf-8',
        errors='replace'
    )
    processes.append(p)

    def read_output():
        for line in iter(p.stdout.readline, ''):
            if line:
                print(f"[JARVIS] {line.rstrip()}")

    threading.Thread(target=read_output, daemon=True).start()
    return p


def main():
    print("╔══════════════════════════════════════════════════════════════════╗")
    print("║   JARVIS + 3D AI - LAUNCHER ÚNICO                                ║")
    print("║   Inicia Backend 3D AI + JARVIS PyQt automaticamente             ║")
    print("╚══════════════════════════════════════════════════════════════════╝")
    print()

    if not check_frontend_build():
        print("⚠️  Frontend 3D AI NÃO encontrado em:")
        print(f"    {FRONTEND_DIR}")
        print()
        print("   Execute primeiro: build_and_deploy.bat")
        print("   Ou rode manualmente:")
        print("     cd jarvis-3d-ai\\frontend && npm install && npm run build")
        print("     copy dist\\* gui\\jarvis_3d_frontend\\")
        print()
        resp = input("   Continuar mesmo assim? (s/N): ").strip().lower()
        if resp != 's':
            return 1
    else:
        print("✅ Frontend 3D AI encontrado")

    print()

    backend_proc = start_backend()
    wait_backend_ready()

    print()

    jarvis_proc = start_jarvis()

    print()
    print("╔══════════════════════════════════════════════════════════════════╗")
    print("║   ✅ TUDO INICIADO!                                              ║")
    print("║                                                                  ║")
    print("║   • Backend 3D AI: http://localhost:8765                        ║")
    print("║   • JARVIS PyQt: Janela aberta                                  ║")
    print("║                                                                  ║")
    print("║   No JARVIS, diga: 'Jarvis, abra 3D AI'                        ║")
    print("║   Ou clique no menu 🔮 '3D AI'                                  ║")
    print("║                                                                  ║")
    print("║   Pressione Ctrl+C para encerrar tudo                           ║")
    print("╚══════════════════════════════════════════════════════════════════╝")

    try:
        while True:
            for p in processes:
                if p.poll() is not None:
                    print(f"⚠️ Processo terminou com código {p.returncode}")
            time.sleep(2)
    except KeyboardInterrupt:
        pass
    finally:
        cleanup()

    return 0


if __name__ == "__main__":
    sys.exit(main())