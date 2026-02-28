import os
import subprocess
import undetected_chromedriver as uc
import sys

def get_chrome_version():
    """Obtiene la versión de Chrome instalado en la ruta por defecto de Windows."""
    paths = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
    ]
    
    for path in paths:
        if os.path.exists(path):
            try:
                # Comando PowerShell para obtener la versión del archivo
                cmd = f'(Get-Item "{path}").VersionInfo.FileVersion'
                version = subprocess.check_output(['powershell', '-Command', cmd]).decode().strip()
                return version, path
            except Exception as e:
                print(f"Error al leer versión en {path}: {e}")
    
    return None, None

def verify():
    print("=== VERIFICADOR DE VERSIONES CHROME vs CHROMEDRIVER ===")
    
    # 1. Obtener versión de Chrome
    chrome_version, chrome_path = get_chrome_version()
    if not chrome_version:
        print("❌ ERROR: No se encontró Chrome instalado en las rutas por defecto.")
        sys.exit(1)
    
    chrome_major = chrome_version.split('.')[0]
    print(f"[*] Chrome detectado en: {chrome_path}")
    print(f"[*] Versión de Chrome: {chrome_version} (Major: {chrome_major})")

    # 2. Obtener versión que usaría undetected_chromedriver
    # Intentamos inicializar una instancia mínima para ver qué driver descarga/usa
    print("[*] Verificando compatibilidad con undetected-chromedriver...")
    try:
        options = uc.ChromeOptions()
        options.add_argument('--headless')
        # Forzamos la versión según el major de Chrome detectado
        driver = uc.Chrome(options=options, version_main=int(chrome_major))
        driver_version = driver.capabilities['chrome']['chromedriverVersion'].split(' ')[0]
        driver_major = driver_version.split('.')[0]
        driver.quit()
        
        print(f"[*] ChromeDriver versión: {driver_version} (Major: {driver_major})")

        # 3. Comparar
        if chrome_major == driver_major:
            print("\n✅ ÉXITO: Las versiones coinciden correctamente.")
            print(f"Ambos están en la rama {chrome_major}. El sistema es estable.")
        else:
            print("\n❌ ERROR DE COMPATIBILIDAD:")
            print(f"Chrome es versión {chrome_major} pero ChromeDriver es {driver_major}.")
            print("Asegúrate de que undetected-chromedriver esté actualizado.")
            sys.exit(1)

    except Exception as e:
        print(f"\n❌ ERROR CRÍTICO al inicializar el driver: {e}")
        sys.exit(1)

if __name__ == "__main__":
    verify()
