#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Teste rápido do JARVIS 3D AI - Verifica se backend e modelos estão OK
"""
import sys
import os
import json
import requests
import time

# Configurações
BACKEND_URL = "http://localhost:8765"
MODEL_ID = "v8-engine"

def test_backend_health():
    """Testa se o backend está respondendo"""
    print("🔍 Testando saúde do backend...")
    try:
        resp = requests.get(f"{BACKEND_URL}/api/health", timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            print(f"   ✅ Backend OK: {data}")
            return True
        else:
            print(f"   ❌ Backend retornou {resp.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Backend não acessível: {e}")
        return False

def test_models_list():
    """Testa listagem de modelos"""
    print("🔍 Testando listagem de modelos...")
    try:
        resp = requests.get(f"{BACKEND_URL}/api/models", timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            models = data.get("models", [])
            print(f"   ✅ Modelos encontrados: {len(models)}")
            for m in models:
                print(f"      - {m.get('id')}: {m.get('name')}")
            return True
        else:
            print(f"   ❌ Erro ao listar modelos: {resp.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Erro: {e}")
        return False

def test_model_metadata(model_id):
    """Testa carregamento de metadados do modelo"""
    print(f"🔍 Testando metadados do modelo {model_id}...")
    try:
        resp = requests.get(f"{BACKEND_URL}/api/models/{model_id}", timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            parts = data.get("parts", [])
            animations = data.get("animations", [])
            view_modes = data.get("viewModes", [])
            print(f"   ✅ Modelo carregado: {data.get('name')}")
            print(f"      Partes: {len(parts)}")
            print(f"      Animações: {len(animations)}")
            print(f"      View Modes: {len(view_modes)}")
            for p in parts[:5]:
                print(f"      - {p.get('id')}: {p.get('name')}")
            if len(parts) > 5:
                print(f"      ... e mais {len(parts)-5} partes")
            return True
        else:
            print(f"   ❌ Erro ao carregar modelo: {resp.status_code} - {resp.text}")
            return False
    except Exception as e:
        print(f"   ❌ Erro: {e}")
        return False

def test_parts_list(model_id):
    """Testa listagem de partes"""
    print(f"🔍 Testando partes do modelo {model_id}...")
    try:
        resp = requests.get(f"{BACKEND_URL}/api/models/{model_id}/parts", timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            parts = data.get("parts", [])
            print(f"   ✅ Partes: {len(parts)}")
            return True
        else:
            print(f"   ❌ Erro: {resp.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Erro: {e}")
        return False

def test_ai_query(model_id):
    """Testa query de IA"""
    print(f"🔍 Testando query de IA...")
    try:
        payload = {
            "question": "Como funciona o pistão?",
            "modelId": model_id,
            "partId": "piston-1"
        }
        resp = requests.post(f"{BACKEND_URL}/api/models/{model_id}/query", json=payload, timeout=15)
        if resp.status_code == 200:
            data = resp.json()
            answer = data.get("answer", "")
            print(f"   ✅ IA respondeu ({len(answer)} chars)")
            print(f"      Resposta: {answer[:200]}...")
            return True
        else:
            print(f"   ❌ Erro na IA: {resp.status_code} - {resp.text}")
            return False
    except Exception as e:
        print(f"   ❌ Erro: {e}")
        return False

def test_websocket():
    """Testa conexão WebSocket"""
    print("🔍 Testando WebSocket...")
    try:
        import websocket
        ws_url = f"ws://localhost:8765/ws/ai-chat?modelId={MODEL_ID}"

        result = {"connected": False, "messages": []}

        def on_open(ws):
            result["connected"] = True
            print("   ✅ WebSocket conectado")
            # Enviar query de teste
            ws.send(json.dumps({
                "type": "query",
                "id": "test-1",
                "question": "Teste de conexão"
            }))

        def on_message(ws, message):
            data = json.loads(message)
            result["messages"].append(data)
            if data.get("type") == "done":
                ws.close()

        def on_error(ws, error):
            print(f"   ❌ WebSocket erro: {error}")

        def on_close(ws, code, reason):
            pass

        ws = websocket.WebSocketApp(ws_url, on_open=on_open, on_message=on_message, on_error=on_error, on_close=on_close)
        import threading
        t = threading.Thread(target=ws.run_forever, daemon=True)
        t.start()
        t.join(timeout=10)

        if result["connected"] and result["messages"]:
            print(f"   ✅ WebSocket funcionando ({len(result['messages'])} mensagens)")
            return True
        else:
            print("   ❌ WebSocket não recebeu resposta")
            return False

    except ImportError:
        print("   ⚠️  websocket-client não instalado (pip install websocket-client)")
        return True  # Não é erro crítico
    except Exception as e:
        print(f"   ❌ Erro: {e}")
        return False

def check_frontend_build():
    """Verifica se o build do frontend existe"""
    print("🔍 Verificando build do frontend...")
    frontend_path = r"F:\jarvis\gui\jarvis_3d_frontend\index.html"
    if os.path.exists(frontend_path):
        print(f"   ✅ Frontend encontrado: {frontend_path}")
        return True
    else:
        print(f"   ❌ Frontend NÃO encontrado em: {frontend_path}")
        print("      Execute: build_and_deploy.bat")
        return False

def check_python_files():
    """Verifica se arquivos Python foram atualizados"""
    print("🔍 Verificando arquivos Python...")
    files = [
        (r"F:\jarvis\jarvis_core.py", "load_3d_ai"),
        (r"F:\jarvis\gui\main_panel.py", "Jarvis3DAIViewer")
    ]
    all_ok = True
    for path, keyword in files:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            if keyword in content:
                print(f"   ✅ {os.path.basename(path)}: contém '{keyword}'")
            else:
                print(f"   ❌ {os.path.basename(path)}: NÃO contém '{keyword}'")
                all_ok = False
        else:
            print(f"   ❌ {path}: não encontrado")
            all_ok = False
    return all_ok

def main():
    print("╔═══════════════════════════════════════════════════════════════════════════════╗")
    print("║   JARVIS 3D AI - Test Suite                                                   ║")
    print("╚═══════════════════════════════════════════════════════════════════════════════╝")
    print()

    results = []

    # Verificações locais (não precisam do backend rodando)
    results.append(("Frontend Build", check_frontend_build()))
    results.append(("Python Files", check_python_files()))

    print()
    print("--- Testes que exigem backend rodando ---")
    print()

    # Testes que precisam do backend
    if test_backend_health():
        results.append(("Backend Health", True))
        results.append(("Models List", test_models_list()))
        results.append(("Model Metadata", test_model_metadata(MODEL_ID)))
        results.append(("Parts List", test_parts_list(MODEL_ID)))
        results.append(("AI Query", test_ai_query(MODEL_ID)))
        results.append(("WebSocket", test_websocket()))
    else:
        print("⚠️  Backend não está rodando. Pule testes de API.")
        print("   Inicie com: cd jarvis-3d-ai/backend && python main.py")
        results.append(("Backend Health", False))

    print()
    print("╔═══════════════════════════════════════════════════════════════════════════════╗")
    print("║   RESUMO DOS TESTES                                                            ║")
    print("╚═══════════════════════════════════════════════════════════════════════════════╝")
    all_passed = True
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        if not passed:
            all_passed = False
        print(f"   {status}  {name}")

    print()
    if all_passed:
        print("🎉 TODOS OS TESTES PASSARAM! O sistema está pronto.")
    else:
        print("⚠️  ALGUNS TESTES FALHARAM. Verifique os erros acima.")

    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())