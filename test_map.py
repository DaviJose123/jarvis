"""
═══════════════════════════════════════════════════════════════════════════════╗
║   J.A.R.V.I.S. GLOBE TESTER — DGG Industries™                               ║
═══════════════════════════════════════════════════════════════════════════════╝
"""

import sys
import os
import requests
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from map_widget import JarvisGlobeWidget

def get_coordinates(city_name: str):
    url = f"https://nominatim.openstreetmap.org/search"
    params = {"q": city_name, "format": "json", "limit": 1}
    headers = {"User-Agent": "DGG-Industries-JARVIS/1.0"}
    
    try:
        response = requests.get(url, params=params, headers=headers, timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data:
                lat = float(data[0]["lat"])
                lon = float(data[0]["lon"])
                return lat, lon, data[0]["display_name"]
    except Exception as e:
        print(f"[ERRO DE REDE] {e}")
    return None, None, None

def main():
    print("=" * 60)
    print("  J.A.R.V.I.S. - TESTE DE GLOBO 3D GLOBAL")
    print("  Digite o nome de uma cidade ou país (ou 'sair' para fechar).")
    print("=" * 60)

    app = QApplication(sys.argv)
    
    # Função de callback para falar as curiosidades
    def speak_curiosities(msg):
        print(f"\n🗣️ JARVIS: {msg}\n")
    
    globe_window = JarvisGlobeWidget(speak_callback=speak_curiosities)

    while True:
        try:
            target = input("\n🌍 JARVIS, localize: ").strip()
            if target.lower() in ["sair", "exit"]:
                break
            
            print(f"[SYSTEM] Triangulando coordenadas para '{target}'...")
            lat, lon, full_name = get_coordinates(target)

            if lat and lon:
                print(f"[SYSTEM] Alvo encontrado: {full_name}")
                print("[SYSTEM] Indo ao painel...")
                globe_window.show_location(target.upper(), lat, lon)
            else:
                print("[SYSTEM] Falha ao localizar o alvo. Tente outro nome.")

        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"[ERROR] {e}")

if __name__ == "__main__":
    main()