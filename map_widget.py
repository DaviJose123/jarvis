"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║   J.A.R.V.I.S. GLOBE WIDGET 3D — DGG Industries™                              ║
║   VERSÃO FINAL: Voo Funcional + Zoom + Curiosidades dos Países               ║
╚═══════════════════════════════════════════════════════════════════════════════╝
"""

from PyQt5.QtWidgets import QWidget, QVBoxLayout, QApplication
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtCore import QTimer, Qt
import json
import os

GLOBE_HTML = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>JARVIS Globe 3D</title>
    <style>
        body, html { 
            margin: 0; 
            padding: 0; 
            height: 100%; 
            background: #000000;
            overflow: hidden;
            font-family: 'Consolas', monospace;
        }
        #canvas-container { 
            width: 100vw; 
            height: 100vh; 
        }
        .hud-overlay {
            position: fixed;
            top: 20px;
            left: 20px;
            color: #00d4ff;
            font-size: 14px;
            letter-spacing: 2px;
            text-shadow: 0 0 10px #00d4ff;
            pointer-events: none;
            z-index: 100;
        }
        .hud-title {
            font-size: 22px;
            font-weight: bold;
            margin-bottom: 5px;
        }
        .hud-status {
            font-size: 11px;
            color: #00ff88;
            opacity: 0.8;
        }
        .hud-coords {
            position: fixed;
            bottom: 20px;
            left: 20px;
            color: #00d4ff;
            font-size: 12px;
            letter-spacing: 1px;
            pointer-events: none;
            z-index: 100;
        }
        #loading {
            position: fixed;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            color: #00d4ff;
            font-size: 18px;
            letter-spacing: 3px;
            animation: pulse 1.5s infinite;
            z-index: 200;
            background: rgba(0,0,0,0.8);
            padding: 20px 40px;
            border: 1px solid #00d4ff;
        }
        @keyframes pulse {
            0%, 100% { opacity: 0.4; }
            50% { opacity: 1; }
        }
    </style>
</head>
<body>
    <div id="loading">[ CARREGANDO GLOBO 3D... ]</div>
    <div class="hud-overlay">
        <div class="hud-title">◈ J.A.R.V.I.S. GLOBAL POSITIONING</div>
        <div class="hud-status" id="statusText">● INICIALIZANDO...</div>
    </div>
    <div class="hud-coords" id="coordsText">ZOOM: 1.0x | DIST: 3.00</div>
    <div id="canvas-container"></div>

    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>

    <script>
        let scene, camera, renderer, globe, atmosphere, controls;
        let cityLabels = [];
        let isAnimating = false;
        let autoRotate = true;
        let isReady = false;
        let audioContext;
        let audioEnabled = false;
        let countryInfo = {};

        const TEXTURES = {
            earth: 'https://raw.githubusercontent.com/mrdoob/three.js/master/examples/textures/planets/earth_atmos_2048.jpg',
            specular: 'https://raw.githubusercontent.com/mrdoob/three.js/master/examples/textures/planets/earth_specular_2048.jpg',
            normal: 'https://raw.githubusercontent.com/mrdoob/three.js/master/examples/textures/planets/earth_normal_2048.jpg',
            clouds: 'https://raw.githubusercontent.com/mrdoob/three.js/master/examples/textures/planets/earth_clouds_1024.png'
        };

        const ALL_COUNTRIES = [
            { name: "BRASIL", lat: -14.24, lng: -51.93 },
            { name: "ARGENTINA", lat: -38.42, lng: -63.62 },
            { name: "CHILE", lat: -35.68, lng: -71.54 },
            { name: "PERU", lat: -9.19, lng: -75.02 },
            { name: "COLÔMBIA", lat: 4.57, lng: -74.30 },
            { name: "VENEZUELA", lat: 6.42, lng: -66.59 },
            { name: "EUA", lat: 37.09, lng: -95.71 },
            { name: "CANADÁ", lat: 56.13, lng: -106.35 },
            { name: "MÉXICO", lat: 23.63, lng: -102.55 },
            { name: "CUBA", lat: 21.52, lng: -77.78 },
            { name: "PANAMÁ", lat: 8.54, lng: -80.78 },
            { name: "REINO UNIDO", lat: 55.38, lng: -3.44 },
            { name: "FRANÇA", lat: 46.23, lng: 2.21 },
            { name: "ALEMANHA", lat: 51.17, lng: 10.45 },
            { name: "ITÁLIA", lat: 41.87, lng: 12.57 },
            { name: "ESPANHA", lat: 40.46, lng: -3.75 },
            { name: "PORTUGAL", lat: 39.40, lng: -8.22 },
            { name: "RÚSSIA", lat: 61.52, lng: 105.32 },
            { name: "UCRÂNIA", lat: 48.38, lng: 31.17 },
            { name: "POLÔNIA", lat: 51.92, lng: 19.15 },
            { name: "JAPÃO", lat: 36.20, lng: 138.25 },
            { name: "CHINA", lat: 35.86, lng: 104.20 },
            { name: "ÍNDIA", lat: 20.59, lng: 78.96 },
            { name: "AUSTRÁLIA", lat: -25.27, lng: 133.78 },
            { name: "EGITO", lat: 26.82, lng: 30.80 },
            { name: "ÁFRICA DO SUL", lat: -30.56, lng: 22.94 },
            { name: "NIGÉRIA", lat: 9.08, lng: 8.68 },
            { name: "ARÁBIA SAUDITA", lat: 23.89, lng: 45.08 },
            { name: "TURQUIA", lat: 38.96, lng: 35.24 },
            { name: "COREIA DO SUL", lat: 35.91, lng: 127.77 },
            { name: "INDONÉSIA", lat: -0.79, lng: 113.92 }
        ];

        function initAudio() {
            if (!audioContext) {
                audioContext = new (window.AudioContext || window.webkitAudioContext)();
            }
            if (audioContext.state === 'suspended') {
                audioContext.resume();
            }
            audioEnabled = true;
        }

        function playBeep(frequency = 800, duration = 0.1, volume = 0.3) {
            if (!audioEnabled || !audioContext) return;
            const oscillator = audioContext.createOscillator();
            const gainNode = audioContext.createGain();
            oscillator.connect(gainNode);
            gainNode.connect(audioContext.destination);
            oscillator.frequency.value = frequency;
            oscillator.type = 'sine';
            gainNode.gain.setValueAtTime(volume, audioContext.currentTime);
            gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + duration);
            oscillator.start(audioContext.currentTime);
            oscillator.stop(audioContext.currentTime + duration);
        }

        function playScanSound() {
            if (!audioEnabled || !audioContext) return;
            const oscillator = audioContext.createOscillator();
            const gainNode = audioContext.createGain();
            oscillator.connect(gainNode);
            gainNode.connect(audioContext.destination);
            oscillator.frequency.setValueAtTime(400, audioContext.currentTime);
            oscillator.frequency.exponentialRampToValueAtTime(1200, audioContext.currentTime + 0.5);
            oscillator.type = 'sine';
            gainNode.gain.setValueAtTime(0.2, audioContext.currentTime);
            gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.5);
            oscillator.start(audioContext.currentTime);
            oscillator.stop(audioContext.currentTime + 0.5);
        }

        function playLockSound() {
            if (!audioEnabled || !audioContext) return;
            const osc1 = audioContext.createOscillator();
            const gain1 = audioContext.createGain();
            osc1.connect(gain1);
            gain1.connect(audioContext.destination);
            osc1.frequency.value = 1000;
            gain1.gain.setValueAtTime(0.3, audioContext.currentTime);
            gain1.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.15);
            osc1.start(audioContext.currentTime);
            osc1.stop(audioContext.currentTime + 0.15);
            
            setTimeout(() => {
                const osc2 = audioContext.createOscillator();
                const gain2 = audioContext.createGain();
                osc2.connect(gain2);
                gain2.connect(audioContext.destination);
                osc2.frequency.value = 1500;
                gain2.gain.setValueAtTime(0.3, audioContext.currentTime);
                gain2.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.2);
                osc2.start(audioContext.currentTime);
                osc2.stop(audioContext.currentTime + 0.2);
            }, 150);
        }

        function latLngToVector3(lat, lng, radius) {
            const phi = (90 - lat) * (Math.PI / 180);
            const theta = (lng + 180) * (Math.PI / 180);
            const x = -(radius * Math.sin(phi) * Math.cos(theta));
            const z = (radius * Math.sin(phi) * Math.sin(theta));
            const y = (radius * Math.cos(phi));
            return new THREE.Vector3(x, y, z);
        }

        function createTextSprite(text, color = '#00d4ff', fontSize = 14) {
            const canvas = document.createElement('canvas');
            const ctx = canvas.getContext('2d');
            canvas.width = 512;
            canvas.height = 128;
            ctx.font = `bold ${fontSize * 3}px Consolas, monospace`;
            ctx.fillStyle = color;
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.shadowColor = color;
            ctx.shadowBlur = 15;
            ctx.fillText(text, 256, 64);
            const texture = new THREE.CanvasTexture(canvas);
            const material = new THREE.SpriteMaterial({ 
                map: texture, 
                transparent: true,
                blending: THREE.AdditiveBlending,
                depthWrite: false
            });
            const sprite = new THREE.Sprite(material);
            sprite.scale.set(0.4, 0.1, 1);
            return sprite;
        }

        function getZoomLevel() {
            const dist = camera.position.distanceTo(new THREE.Vector3(0, 0, 0));
            if (dist > 5) return 1;
            if (dist > 3) return 2;
            if (dist > 2) return 3;
            return 4;
        }

        function init() {
            const container = document.getElementById('canvas-container');
            scene = new THREE.Scene();
            camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 1000);
            camera.position.z = 3;
            renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
            renderer.setSize(window.innerWidth, window.innerHeight);
            renderer.setPixelRatio(window.devicePixelRatio);
            container.appendChild(renderer.domElement);

            const geometry = new THREE.SphereGeometry(1, 128, 128);
            const textureLoader = new THREE.TextureLoader();
            const earthTexture = textureLoader.load(TEXTURES.earth);
            const specularTexture = textureLoader.load(TEXTURES.specular);
            const normalTexture = textureLoader.load(TEXTURES.normal);
            
            const material = new THREE.MeshPhongMaterial({
                map: earthTexture,
                specularMap: specularTexture,
                normalMap: normalTexture,
                normalScale: new THREE.Vector2(0.85, 0.85),
                specular: new THREE.Color(0x333333),
                shininess: 25
            });
            
            globe = new THREE.Mesh(geometry, material);
            scene.add(globe);

            const cloudsGeometry = new THREE.SphereGeometry(1.01, 64, 64);
            const cloudsTexture = textureLoader.load(TEXTURES.clouds);
            const cloudsMaterial = new THREE.MeshPhongMaterial({
                map: cloudsTexture,
                transparent: true,
                opacity: 0.4,
                blending: THREE.AdditiveBlending,
                side: THREE.DoubleSide,
                depthWrite: false
            });
            const clouds = new THREE.Mesh(cloudsGeometry, cloudsMaterial);
            globe.add(clouds);

            const atmosphereGeometry = new THREE.SphereGeometry(1.15, 64, 64);
            const atmosphereMaterial = new THREE.ShaderMaterial({
                vertexShader: `
                    varying vec3 vNormal;
                    void main() {
                        vNormal = normalize(normalMatrix * normal);
                        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
                    }
                `,
                fragmentShader: `
                    varying vec3 vNormal;
                    void main() {
                        float intensity = pow(0.7 - dot(vNormal, vec3(0, 0, 1.0)), 2.0);
                        gl_FragColor = vec4(0.0, 0.83, 1.0, 1.0) * intensity;
                    }
                `,
                blending: THREE.AdditiveBlending,
                side: THREE.BackSide,
                transparent: true,
                depthWrite: false
            });
            atmosphere = new THREE.Mesh(atmosphereGeometry, atmosphereMaterial);
            scene.add(atmosphere);

            const starsGeometry = new THREE.BufferGeometry();
            const starsCount = 8000;
            const posArray = new Float32Array(starsCount * 3);
            const colorArray = new Float32Array(starsCount * 3);
            
            for(let i = 0; i < starsCount * 3; i += 3) {
                const r = 50 + Math.random() * 100;
                const theta = Math.random() * Math.PI * 2;
                const phi = Math.acos(2 * Math.random() - 1);
                posArray[i] = r * Math.sin(phi) * Math.cos(theta);
                posArray[i+1] = r * Math.sin(phi) * Math.sin(theta);
                posArray[i+2] = r * Math.cos(phi);
                const brightness = 0.5 + Math.random() * 0.5;
                colorArray[i] = brightness;
                colorArray[i+1] = brightness;
                colorArray[i+2] = brightness;
            }
            
            starsGeometry.setAttribute('position', new THREE.BufferAttribute(posArray, 3));
            starsGeometry.setAttribute('color', new THREE.BufferAttribute(colorArray, 3));
            const starsMaterial = new THREE.PointsMaterial({
                size: 0.15,
                vertexColors: true,
                transparent: true,
                opacity: 0.9
            });
            const stars = new THREE.Points(starsGeometry, starsMaterial);
            scene.add(stars);

            const ambientLight = new THREE.AmbientLight(0x404040, 0.6);
            scene.add(ambientLight);
            const sunLight = new THREE.DirectionalLight(0xffffff, 1.2);
            sunLight.position.set(5, 3, 5);
            scene.add(sunLight);
            const backLight = new THREE.DirectionalLight(0x0066ff, 0.3);
            backLight.position.set(-5, -3, -5);
            scene.add(backLight);

            const markerGeometry = new THREE.SphereGeometry(0.02, 16, 16);
            const markerMaterial = new THREE.MeshBasicMaterial({ 
                color: 0x00d4ff,
                transparent: true,
                opacity: 0.95
            });
            window.marker = new THREE.Mesh(markerGeometry, markerMaterial);
            window.marker.visible = false;
            scene.add(window.marker);

            const ringGeometry = new THREE.RingGeometry(0.03, 0.04, 32);
            const ringMaterial = new THREE.MeshBasicMaterial({ 
                color: 0x00d4ff, 
                transparent: true, 
                opacity: 0.7,
                side: THREE.DoubleSide
            });
            window.markerRing = new THREE.Mesh(ringGeometry, ringMaterial);
            window.markerRing.visible = false;
            scene.add(window.markerRing);

            ALL_COUNTRIES.forEach(country => {
                const sprite = createTextSprite(country.name, '#00d4ff', 10);
                const pos = latLngToVector3(country.lat, country.lng, 1.08);
                sprite.position.copy(pos);
                sprite.userData = { location: country, type: 'country' };
                scene.add(sprite);
                cityLabels.push(sprite);
            });

            controls = new THREE.OrbitControls(camera, renderer.domElement);
            controls.enableDamping = true;
            controls.dampingFactor = 0.05;
            controls.enablePan = false;
            controls.minDistance = 1.5;
            controls.maxDistance = 10;
            controls.autoRotate = true;
            controls.autoRotateSpeed = 0.5;

            document.getElementById('loading').style.display = 'none';
            document.getElementById('statusText').innerText = '● GLOBO 3D ONLINE • INTERATIVO';
            document.getElementById('statusText').style.color = '#00ff88';
            isReady = true;
            
            animate();
        }

        function animate() {
            requestAnimationFrame(animate);
            controls.update();
            
            const zoomLevel = getZoomLevel();
            
            cityLabels.forEach(label => {
                const location = label.userData.location;
                const pos = latLngToVector3(location.lat, location.lng, 1.08);
                pos.applyQuaternion(globe.quaternion);
                label.position.copy(pos);
                
                const cameraDir = new THREE.Vector3(0, 0, 1).applyQuaternion(camera.quaternion);
                const labelDir = pos.clone().normalize();
                const dot = cameraDir.dot(labelDir);
                
                label.visible = dot > 0.2;
                
                const dist = camera.position.distanceTo(pos);
                const scale = Math.max(0.3, Math.min(1.0, 3 / dist));
                label.scale.set(0.4 * scale, 0.1 * scale, 1);
            });
            
            if (window.marker && window.marker.visible) {
                const scale = 1 + Math.sin(Date.now() * 0.005) * 0.3;
                window.marker.scale.set(scale, scale, scale);
                window.markerRing.rotation.x = Math.PI / 2;
                window.markerRing.position.copy(window.marker.position);
            }
            
            const dist = camera.position.distanceTo(new THREE.Vector3(0, 0, 0));
            document.getElementById('coordsText').innerText = 
                `ZOOM: ${zoomLevel}x | DIST: ${dist.toFixed(2)}`;
            
            renderer.render(scene, camera);
        }

        // ═══════════════════════════════════════════════════════════════════════
        // FUNÇÃO DE VOAR ATÉ O PAÍS (CORRIGIDA)
        // ═══════════════════════════════════════════════════════════════════════
        window.jarvisFlyTo = function(lat, lng, cityName, countryData) {
            if (!isReady) return;

            if (!audioEnabled) initAudio();
            playScanSound();
            
            window.targetCity = cityName;
            controls.autoRotate = false;
            isAnimating = true;
            
            // Converte lat/lng para rotação do globo
            // A rotação Y controla longitude, X controla latitude
            const targetY = -(lng + 180) * (Math.PI / 180);
            const targetX = -lat * (Math.PI / 180);
            
            document.getElementById('statusText').innerText = '◈ INDO AO PAINEL: ' + cityName.toUpperCase() + '...';
            document.getElementById('statusText').style.color = '#ffaa00';
            
            if (window.marker) {
                window.marker.visible = false;
                window.markerRing.visible = false;
            }
            
            // Animação suave usando quaternion para evitar problemas de gimbal lock
            const startQuaternion = globe.quaternion.clone();
            
            // Cria quaternion alvo
            const targetQuaternion = new THREE.Quaternion();
            const euler = new THREE.Euler(targetX, targetY, 0, 'XYZ');
            targetQuaternion.setFromEuler(euler);
            
            const duration = 6000;
            const startTime = Date.now();
            
            let beepInterval = setInterval(() => {
                playBeep(800, 0.05, 0.1);
            }, 500);
            
            function animateFly() {
                const elapsed = Date.now() - startTime;
                const progress = Math.min(elapsed / duration, 1);
                
                // Ease in-out
                const easeProgress = progress < 0.5 
                    ? 2 * progress * progress 
                    : -1 + (4 - 2 * progress) * progress;
                
                // Interpola quaternion
                globe.quaternion.slerpQuaternions(startQuaternion, targetQuaternion, easeProgress);
                
                if (progress < 1) {
                    requestAnimationFrame(animateFly);
                } else {
                    clearInterval(beepInterval);
                    isAnimating = false;
                    playLockSound();
                    
                    document.getElementById('statusText').innerText = '◈ ALVO BLOQUEADO: ' + cityName.toUpperCase();
                    document.getElementById('statusText').style.color = '#00ff88';
                    
                    const markerPos = latLngToVector3(lat, lng, 1.02);
                    markerPos.applyQuaternion(globe.quaternion);
                    window.marker.position.copy(markerPos);
                    window.marker.visible = true;
                    window.markerRing.position.copy(markerPos);
                    window.markerRing.visible = true;
                    
                    // Fala as curiosidades se tiver dados
                    if (countryData && window.speakCallback) {
                        const year = new Date().getFullYear();
                        const msg = `${cityName}. Capital: ${countryData.capital}. Presidente: ${countryData.presidente}. Língua: ${countryData.lingua}. Ano atual: ${year}. ${countryData.curiosidade}`;
                        window.speakCallback(msg);
                    }
                    
                    setTimeout(() => {
                        controls.autoRotate = true;
                    }, 15000);
                }
            }
            
            animateFly();
        };

        // Callback para falar as curiosidades
        window.setSpeakCallback = function(callback) {
            window.speakCallback = callback;
        };

        window.addEventListener('resize', () => {
            camera.aspect = window.innerWidth / window.innerHeight;
            camera.updateProjectionMatrix();
            renderer.setSize(window.innerWidth, window.innerHeight);
        });

        window.addEventListener('load', () => {
            setTimeout(init, 500);
        });

        document.addEventListener('click', () => {
            if (!audioEnabled) {
                initAudio();
                playBeep(600, 0.2, 0.2);
            }
        });
    </script>
</body>
</html>
"""


class JarvisGlobeWidget(QWidget):
    def __init__(self, parent=None, speak_callback=None):
        super().__init__(parent)
        self.setWindowTitle("J.A.R.V.I.S. - Global Positioning System 3D")
        self.setStyleSheet("background-color: #020610;")
        self.resize(1200, 800)
        self.speak_callback = speak_callback

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.web_view = QWebEngineView()
        self.web_view.setHtml(GLOBE_HTML)
        layout.addWidget(self.web_view)

        # Carrega dados dos países
        self.country_data = self._load_country_data()

    def _load_country_data(self):
        """Carrega o banco de dados de países"""
        try:
            json_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "country_info.json")
            if os.path.exists(json_path):
                with open(json_path, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception as e:
            print(f"[ERRO] Não foi possível carregar country_info.json: {e}")
        return {}

    def show_location(self, city_name: str, latitude: float, longitude: float):
        """Envia comando JavaScript para voar até a cidade no globo 3D."""
        self.show()
        self.raise_()
        self.activateWindow()
        
        # Aguarda o globo carregar
        QTimer.singleShot(2000, lambda: self._execute_fly(city_name, latitude, longitude))

    def _execute_fly(self, city_name: str, latitude: float, longitude: float):
        """Executa a animação de voo."""
        # Busca dados do país
        country_data = self.country_data.get(city_name.upper(), None)
        
        # Converte para JSON para passar ao JavaScript
        country_data_json = json.dumps(country_data) if country_data else "null"
        
        js_code = f"""
            window.jarvisFlyTo({latitude}, {longitude}, '{city_name}', {country_data_json});
        """
        self.web_view.page().runJavaScript(js_code)
        
        # Registra o callback de voz
        if self.speak_callback:
            js_callback = f"""
                window.setSpeakCallback(function(msg) {{
                    // Envia mensagem de volta para Python via console
                    console.log('[SPEAK]: ' + msg);
                }});
            """
            self.web_view.page().runJavaScript(js_callback)