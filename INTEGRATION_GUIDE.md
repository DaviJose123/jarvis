# Guia de Integração com JARVIS PyQt Existente

Este documento explica como integrar o novo frontend React 3D AI com o JARVIS atual (PyQt + QWebEngineView).

## Opções de Integração

### Opção A: Embed via QWebEngineView (Recomendada para início)
Carrega o build estático do React dentro do PyQt existente.

### Opção B: Janela Separada (Electron/Tauri)
Frontend roda como app desktop independente, comunica via WebSocket.

### Opção C: Serviço Web Completo
Frontend servido via nginx, JARVIS PyQt abre URL no navegador padrão.

---

## Opção A: Embed no PyQt (Implementação)

### 1. Build do Frontend
```bash
cd frontend
npm run build
# Gera pasta dist/ com index.html, assets/
```

### 2. Copiar para Projeto JARVIS
```bash
# No projeto JARVIS principal
mkdir -p jarvis_3d_frontend
cp -r ../jarvis-3d-ai/frontend/dist/* jarvis_3d_frontend/
```

### 3. Modificar `gui/main_panel.py`

Adicione nova aba/modal para o visualizador 3D:

```python
# Em gui/main_panel.py - adicione no topo
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtCore import QUrl, QTimer
import os

class Jarvis3DViewer(QDialog):
    """Visualizador 3D AI integrado ao JARVIS"""
    
    def __init__(self, model_id="v8-engine", theme_color="#00d4ff", parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"🔮 JARVIS 3D AI - Visualizador")
        self.setMinimumSize(1200, 800)
        self.theme = theme_color
        self.model_id = model_id
        
        self._setup_ui()
        self._load_frontend()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Header com controles
        header = QHBoxLayout()
        header.setContentsMargins(12, 8, 12, 8)
        
        title = QLabel(f"◈ 3D AI: {self.model_id.upper()}")
        title.setFont(QFont("Consolas", 14, QFont.Bold))
        title.setStyleSheet(f"color: {self.theme}; letter-spacing: 2px;")
        header.addWidget(title)
        
        header.addStretch()
        
        # Botões de controle rápido
        for txt, callback in [
            ("🏠 Normal", lambda: self._send_cmd("view:normal")),
            ("💥 Explodir", lambda: self._send_cmd("view:exploded")),
            ("☠️ Raio-X", lambda: self._send_cmd("view:xray")),
            ("✕ Fechar", self.close)
        ]:
            btn = QPushButton(txt)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setFixedHeight(30)
            btn.clicked.connect(callback)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: rgba({self.r},{self.g},{self.b},0.1);
                    border: 1px solid {self.theme};
                    color: {self.theme};
                    border-radius: 4px;
                    font-family: Consolas;
                    font-size: 10px;
                }}
                QPushButton:hover {{ background: {self.theme}; color: #000; }}
            """)
            header.addWidget(btn)
        
        layout.addLayout(header)
        
        # WebView para o React app
        self.web = QWebEngineView()
        self.web.setStyleSheet("background: #01040a; border: none;")
        layout.addWidget(self.web, 1)
        
        # Bridge Python ↔ JavaScript
        self.web.page().runJavaScript("""
            // Expor API para Python
            window.pybridge = {
                sendCommand: function(cmd, data) {
                    // Será capturado via QWebChannel ou message handler
                    console.log('PYBRIDGE:', cmd, data);
                }
            };
        """)
    
    def _load_frontend(self):
        # Caminho para o build do React
        base_path = os.path.dirname(os.path.abspath(__file__))
        frontend_path = os.path.join(base_path, "..", "jarvis_3d_frontend", "index.html")
        frontend_path = os.path.normpath(frontend_path)
        
        if os.path.exists(frontend_path):
            # Carregar com parâmetros de query
            url = QUrl.fromLocalFile(frontend_path)
            url.setQuery(f"model={self.model_id}&theme={self.theme.replace('#','')}&embedded=1")
            self.web.setUrl(url)
            print(f"[3D AI] Carregado: {frontend_path}")
        else:
            # Fallback: mensagem de erro
            self.web.setHtml(f"""
                <html><body style='background:#01040a;color:#00d4ff;font-family:Consolas;padding:40px;text-align:center;'>
                    <h1>⚠️ Frontend 3D AI não encontrado</h1>
                    <p>Execute: <code>npm run build</code> em jarvis-3d-ai/frontend</p>
                    <p>Copie pasta <code>dist/</code> para <code>jarvis/jarvis_3d_frontend/</code></p>
                    <p>Caminho esperado: {frontend_path}</p>
                </body></html>
            """)
    
    def _send_cmd(self, command):
        """Envia comando para o React app via JavaScript"""
        js = f"""
            if (window.__JARVIS_3D_API__) {{
                window.__JARVIS_3D_API__.receiveCommand('{command}');
            }}
        """
        self.web.page().runJavaScript(js)
    
    def closeEvent(self, event):
        # Limpar recursos
        self.web.deleteLater()
        super().closeEvent(event)


# Integração no JarvisMainWindow
# Adicione no _build_matrix() ou novo menu item:

def _open_3d_ai_viewer(self, model_id="v8-engine"):
    """Abre visualizador 3D AI"""
    viewer = Jarvis3DViewer(model_id, self.theme, self)
    viewer.exec_()

# No menu de navegação, adicione:
# {"id": "3d_ai", "icon": "🔮", "name": "3D AI"}
# E no _change_menu:
# elif menu_id == "3d_ai":
#     self._open_3d_ai_viewer()
```

### 4. Configurar Comunicação Bidirecional

No React app (`App.tsx`), adicione detecção de embed:

```typescript
// Em src/App.tsx - useEffect no componente raiz
useEffect(() => {
  const isEmbedded = new URLSearchParams(window.location.search).get('embedded') === '1';
  
  if (isEmbedded) {
    // Expor API para Python
    (window as any).__JARVIS_3D_API__ = {
      receiveCommand: (cmd: string) => {
        // Handle comandos do Python
        console.log('[3D AI] Command from Python:', cmd);
        handlePythonCommand(cmd);
      },
      getState: () => {
        // Retornar estado atual para Python
        return {
          modelId: useAppStore.getState().currentModel?.id,
          selectedPart: useAppStore.getState().selectedPart?.id,
          viewMode: useAppStore.getState().viewMode,
        };
      }
    };
    
    // Notificar Python que carregou
    notifyPythonReady();
  }
  
  function handlePythonCommand(cmd: string) {
    const [action, value] = cmd.split(':');
    const store = useAppStore.getState();
    
    switch (action) {
      case 'view':
        store.setViewMode(value as any);
        break;
      case 'load':
        // Carregar modelo via API
        break;
      case 'select':
        // Selecionar peça
        break;
    }
  }
  
  function notifyPythonReady() {
    // Usar postMessage ou custom event
    window.parent?.postMessage({ type: 'jarvis3d_ready' }, '*');
  }
}, []);
```

### 5. No PyQt, capturar mensagens

```python
# Em Jarvis3DViewer.__init__
from PyQt5.QtWebChannel import QWebChannel

def _setup_webchannel(self):
    channel = QWebChannel()
    self.web.page().setWebChannel(channel)
    
    # Registrar objeto Python acessível via JS
    class Bridge(QObject):
        @pyqtSlot(str)
        def receiveFromJS(self, message: str):
            data = json.loads(message)
            self._handle_js_message(data)
    
    self.bridge = Bridge()
    channel.registerObject("pybridge", self.bridge)

def _handle_js_message(self, data):
    """Processa mensagens do React"""
    msg_type = data.get('type')
    if msg_type == 'part_selected':
        part_id = data.get('partId')
        # Atualizar UI do JARVIS, falar nome da peça, etc.
        self.jarvis.speak(f"Peça selecionada: {part_id}")
    elif msg_type == 'ai_response':
        # Resposta da IA veio do frontend
        pass
```

---

## Opção B: Comunicação via WebSocket (Mais Robusta)

### Backend já tem WebSocket em `/ws/ai-chat`
O PyQt pode conectar diretamente:

```python
# Em jarvis_core.py ou novo módulo
import websocket
import threading
import json

class Jarvis3DBridge:
    def __init__(self, jarvis_core):
        self.jarvis = jarvis_core
        self.ws = None
        self.connected = False
    
    def connect(self, model_id, part_id=None):
        url = f"ws://localhost:8765/ws/ai-chat?modelId={model_id}"
        if part_id:
            url += f"&partId={part_id}"
        
        def on_message(ws, message):
            data = json.loads(message)
            self._handle_ws_message(data)
        
        def on_open(ws):
            self.connected = True
            print("[3D Bridge] WebSocket conectado")
        
        def on_error(ws, error):
            print(f"[3D Bridge] Erro: {error}")
        
        def on_close(ws, code, reason):
            self.connected = False
            print(f"[3D Bridge] Desconectado: {code} - {reason}")
        
        self.ws = websocket.WebSocketApp(
            url,
            on_open=on_open,
            on_message=on_message,
            on_error=on_error,
            on_close=on_close
        )
        
        thread = threading.Thread(target=self.ws.run_forever, daemon=True)
        thread.start()
    
    def _handle_ws_message(self, data):
        msg_type = data.get('type')
        if msg_type == 'stream':
            # Streaming de resposta da IA
            chunk = data.get('chunk', '')
            # Acumular e enviar para UI
        elif msg_type == 'done':
            # Resposta completa
            content = data.get('content', '')
            self.jarvis.speak(content)
        elif msg_type == 'annotations':
            # Anotações visuais
            pass
    
    def ask(self, question):
        if self.ws and self.connected:
            msg = {
                "type": "query",
                "id": f"jarvis_{int(time.time())}",
                "question": question
            }
            self.ws.send(json.dumps(msg))
    
    def disconnect(self):
        if self.ws:
            self.ws.close()
```

---

## Opção C: Comando de Voz → Ação 3D

Integração direta no `jarvis_core.py`:

```python
# Em process_command_action, adicione:

# 3D AI COMMANDS
if any(w in c for w in ["3d", "três d", "tres d", "visualizar", "mostre em 3d", "modelo 3d"]):
    # Extrair nome do modelo
    model_keywords = {
        "motor": "v8-engine",
        "v8": "v8-engine",
        "carro": "car",
        "avião": "plane",
        "casa": "house",
    }
    
    model_id = None
    for kw, mid in model_keywords.items():
        if kw in c:
            model_id = mid
            break
    
    if not model_id:
        # Tentar extrair após "mostre" "visualize" etc
        import re
        match = re.search(r"(mostre|visualize|carregue|abra)\s+(?:o\s+)?(.+?)(?:\s+em\s+3d|\s*$)", c)
        if match:
            # Buscar modelo por nome
            model_id = self._find_model_by_name(match.group(2))
    
    if model_id:
        # Sinal para frontend carregar
        self._trigger_3d_load(model_id)
        return {"text": f"Carregando modelo {model_id} no visualizador 3D...", "action": "load_3d", "model": model_id}
    
    return {"text": "Qual modelo você quer visualizar? Tente: motor V8, carro, avião...", "action": None}

def _trigger_3d_load(self, model_id):
    """Envia sinal para frontend via WebSocket ou arquivo"""
    # Opção 1: WebSocket (se bridge ativo)
    if hasattr(self, '_3d_bridge') and self._3d_bridge.connected:
        self._3d_bridge.ws.send(json.dumps({
            "type": "load_model",
            "modelId": model_id
        }))
    
    # Opção 2: Arquivo de sinal (simples, funciona sempre)
    signal_file = os.path.join(self.base_path, "jarvis_3d_signal.json")
    with open(signal_file, 'w') as f:
        json.dump({"action": "load", "modelId": model_id, "timestamp": time.time()}, f)
```

No React, monitorar arquivo ou WebSocket:

```typescript
// Em src/App.tsx
useEffect(() => {
  // Polling simples para arquivo de sinal (fallback)
  const checkSignal = async () => {
    try {
      const res = await fetch('/jarvis_3d_signal.json', { cache: 'no-store' });
      if (res.ok) {
        const data = await res.json();
        if (data.action === 'load' && data.modelId !== currentModel?.id) {
          await loadModel(data.modelId);
        }
      }
    } catch {}
  };
  
  const interval = setInterval(checkSignal, 1000);
  return () => clearInterval(interval);
}, []);
```

---

## Estrutura de Arquivos Final

```
F:\jarvis\
├── jarvis_core.py          # Modificado com _trigger_3d_load
├── gui/
│   ├── main_panel.py       # Modificado com Jarvis3DViewer + menu 3D AI
│   └── jarvis_3d_frontend/ # Build do React copiado aqui
│       ├── index.html
│       ├── assets/
│       │   ├── index-*.js
│       │   └── index-*.css
│       └── vite.svg
├── jarvis_3d_bridge.py     # Novo: WebSocket bridge (opcional)
└── models/                 # Modelos .glb (opcional, pode usar backend)
```

---

## Testando a Integração

### 1. Build e Copia
```bash
cd jarvis-3d-ai/frontend
npm run build
cp -r dist/* ../F/jarvis/gui/jarvis_3d_frontend/
```

### 2. Iniciar Backend
```bash
cd jarvis-3d-ai/backend
python main.py
# Verificar em http://localhost:8765/docs
```

### 3. Testar no JARVIS
1. Inicie JARVIS normal: `python main.py`
2. Diga: *"Jarvis, mostre o motor V8 em 3D"*
3. Deve abrir modal com visualizador 3D
4. Clique no pistão → pergunte *"Como funciona este pistão?"*

### 4. Debug
- Console do navegador (F12 no modal) → erros JS
- Logs do backend (`python main.py`)
- Logs do PyQt (terminal onde rodou `python main.py`)

---

## Próximos Passos

1. **Autenticação** entre PyQt e backend (token simples)
2. **Cache de modelos** no frontend (IndexedDB)
3. **Offline mode** para modelos já carregados
4. **Sincronização de estado** bidirecional completa
5. **Gravação de sessão** 3D + chat para replay