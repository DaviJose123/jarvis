"""
╔═══════════════════════════════════════════════════════════╗
║   J.A.R.V.I.S. — DGG Industries™ v3.7.1 Enterprise        ║
╚═══════════════════════════════════════════════════════════╝
"""
import os
import sys

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

os.chdir(os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication

try:
    QApplication.setAttribute(Qt.AA_ShareOpenGLContexts, True)
except Exception:
    pass
try:
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
except Exception:
    pass

try:
    import torch
    torch.set_num_threads(1)
    print("[SISTEMA] ✅ PyTorch OK")
except Exception:
    print("[AVISO] PyTorch não instalado (opcional)")

def main():
    print("=" * 60)
    print("  J.A.R.V.I.S. — DGG Industries™ v3.7.1 Enterprise")
    print("  Inicializando HUD militar...")
    print("=" * 60)

    app = QApplication(sys.argv)
    app.setApplicationName("JARVIS")
    app.setOrganizationName("DGG Industries")

    theme_color = "#00d4ff"
    try:
        import json
        cfg = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
        with open(cfg, "r", encoding="utf-8") as f:
            theme_color = json.load(f).get("theme_color", "#00d4ff")
    except Exception:
        pass

    from gui.main_panel import launch_with_loading
    launch_with_loading(app, theme_color)
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()