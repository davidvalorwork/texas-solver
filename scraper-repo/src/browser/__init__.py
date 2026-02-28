import os
import time
import sys
import asyncio
import subprocess
from playwright.sync_api import sync_playwright

class Browser:
    """Context manager que se conecta a un Chrome independiente vía CDP.
    Esto permite que Streamlit se reinicie sin cerrar el navegador.
    """
    def __init__(self, headless=False):
        self.headless = headless
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        self.port = 9222 # Puerto de depuración estándar

        if sys.platform == 'win32':
            asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

    def _launch_chrome_cmd(self, profile_path):
        """Lanza el proceso de Chrome con depuración remota habilitada."""
        # Intentar obtener el nombre del perfil de config
        try:
            import config
            profile_name = getattr(config, 'CHROME_PROFILE_NAME', 'Default')
        except ImportError:
            profile_name = 'Default'

        chrome_executable = os.path.expandvars(r"%LOCALAPPDATA%\ms-playwright\chromium-1208\chrome-win64\chrome.exe")
        if not os.path.exists(chrome_executable):
            chrome_executable = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

        args = [
            chrome_executable,
            f"--remote-debugging-port={self.port}",
            f"--user-data-dir={profile_path}" if profile_path else "--temp-profile",
            f"--profile-directory={profile_name}",
            "--no-first-run",
            "--no-default-browser-check"
        ]
        if self.headless:
            args.append("--headless=new")
        
        print(f"[BROWSER] Lanzando Chrome independiente (Perfil: {profile_name}) en puerto {self.port}...")
        subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(3) # Un poco más de tiempo para que cargue el perfil

    def __enter__(self):
        self.playwright = sync_playwright().start()
        
        try:
            import config
            profile_path = getattr(config, 'CHROME_PROFILE_PATH', None)
        except ImportError:
            profile_path = None

        # Intentar conectar al puerto 9222. Si falla, lanzamos Chrome.
        try:
            print(f"[BROWSER] Intentando conectar a Chrome en localhost:{self.port}...")
            self.browser = self.playwright.chromium.connect_over_cdp(f"http://localhost:{self.port}")
            print("✅ Conectado a instancia existente.")
        except Exception:
            print("❌ No hay instancia activa. Iniciando nueva...")
            self._launch_chrome_cmd(profile_path)
            self.browser = self.playwright.chromium.connect_over_cdp(f"http://localhost:{self.port}")
            print("✅ Conectado a nueva instancia.")

        # Obtener el contexto y la página
        self.context = self.browser.contexts[0]
        if self.context.pages:
            self.page = self.context.pages[0]
        else:
            self.page = self.context.new_page()
            
        return self.page

    def __exit__(self, exc_type, exc_val, exc_tb):
        # IMPORTANTE: En este modo, NO cerramos el browser al salir.
        # Solo detenemos la conexión de Playwright para que el siguiente hilo pueda conectar.
        if self.playwright:
            self.playwright.stop()
            print("[BROWSER] Conexión de Playwright liberada (Chrome sigue abierto).")
