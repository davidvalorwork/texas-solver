# Texas Solver GTO - Sistema de Análisis en Tiempo Real

Este proyecto integra un **GTO Solver (C++)**, un **Web Scraper (Selenium)** y una **Base de Datos (MongoDB)** para proporcionar asistencia estratégica en tiempo real para póker online en Apuestas Royale.

---

## 🛠️ Cómo Ejecutar

### 1. Requisitos Previos
- Docker Desktop.
- MongoDB (puerto 27017).
- Python 3.10+.
- Chrome instalado.
- **Importante**: Chrome y ChromeDriver deben ser de la misma versión.

### 2. Configuración Inicial
1. Instala las dependencias: `pip install -r scraper-repo/requirements.txt pymongo python-dotenv`
2. Construye la imagen del solver: `docker build -t texassolver .`
3. **Clonación del Perfil de Chrome (Recomendado)**:
   Para evitar conflictos de bloqueo y mantener tus sesiones (cookies, login de Binance, etc.) activas en el bot, clona tu perfil de Chrome localmente:
   - Cierra Chrome por completo.
   - Copia la carpeta `%LOCALAPPDATA%\Google\Chrome\User Data`.
   - Pégala en la raíz del proyecto como una carpeta llamada `chrome_profile`.
4. Configura tu sesión en el archivo `.env`:
   ```env
   CHROME_PROFILE_PATH="C:\Users\davidvalorwork\texas-solver\chrome_profile"
   CHROME_PROFILE_NAME="Default"
   MY_PLAYER_NAME="TU_NOMBRE_EN_EL_PÓKER"
   ```

### 3. Ejecutar el Sistema Principal
```bash
python main.py
```
*Recuerda cerrar todas las ventanas de Chrome antes de empezar.*

---

## 🎮 Panel de Control (Streamlit + Playwright)

Hemos implementado un Panel de Control interactivo que permite desarrollar y probar el bot en tiempo real sin reiniciar el navegador.

### Cómo iniciarlo:
```bash
streamlit run app_dashboard.py
```

### Ventajas del Panel:
- **Hot-Reload**: Puedes modificar los selectores o la lógica en `scraper-repo/` y ver los cambios reflejados al instante pulsando los botones del panel.
- **Navegador Persistente**: El Chrome abierto por Playwright se mantiene activo mientras editas el código.
- **Acciones Rápidas**:
  - `Escanear Mesa`: Detecta el Flop/Turn/River actual.
  - `Escanear Jugadores`: Extrae nombres y fichas de los oponentes.
  - `Logs en tiempo real`: Visualiza qué está detectando el bot bajo el capó.

---

## 🧪 Diagnóstico y Testing del Scraper

Para asegurar que el sistema detecta correctamente las cartas y los jugadores sin necesidad de ejecutar el solver completo, puedes usar el script de diagnóstico:

```bash
python run_test.py
```

### ¿Qué hace este test?
1.  **Validación de Sesión**: Comprueba si Chrome carga correctamente tu perfil y cookies.
2.  **Detección de Mesa**: Intenta identificar las cartas en el Flop, Turn y River.
3.  **Detección de Jugadores**: Valida si el sistema lee los nombres y los stacks (fichas) de los oponentes.
4.  **Captura de Evidencias (Debug)**: Cada vez que el test encuentra (o no) datos, guarda el **HTML completo** del sitio en la carpeta `debug_captures/`.

### Carpeta `debug_captures/`
- Esta carpeta se crea automáticamente y está en el `.gitignore` para no subir datos sensibles al repositorio.
- Los archivos se nombran por fecha y fase (ej: `20260228_121500_board_3.html`).
- **Análisis**: Si el scraper falla al detectar un Flop, puedes abrir estos archivos HTML para ver cómo está estructurado el código de la página en ese momento exacto y actualizar los selectores de Selenium.

## 🔄 Flujo de Trabajo para Debugging en Tiempo Real

El sistema está diseñado para permitirte iterar sobre el código sin cerrar el navegador, facilitando la detección de errores en los selectores.

### Pasos del Flujo:
1.  **Iniciar Panel**: Ejecuta `streamlit run app_dashboard.py`.
2.  **Preparar Mesa**: En el Chrome que se abre, navega y entra en una sala de póker.
3.  **Iniciar Monitoreo**: Pulsa `▶️ Start Monitoring` en el panel lateral. El bot empezará a:
    - Escanear jugadores y guardarlos en MongoDB automáticamente.
    - Detectar cartas de la mesa (Flop/Turn/River).
    - Registrar eventos en el log inferior.
4.  **Debug Activo**:
    - Si ves en el log que un monto o una carta no se detecta correctamente:
    - **No cierres el navegador**.
    - Abre el archivo de código correspondiente (ej: `poker_finder.py`) y ajusta el selector.
    - Guarda el archivo. Streamlit detectará el cambio y el botón `Start Monitoring` usará la **nueva lógica inmediatamente**.
5.  **Análisis de Capturas**:
    - Si un error es difícil de ver, revisa los archivos HTML en `debug_captures/`.
    - Puedes pasarle ese HTML a Gemini para que identifique el nuevo selector de la apuesta o el bote.

---

## 🚀 Arquitectura del Sistema
(Módulos modularizados en `core/` y configuración centralizada en `config.py`)

---

## 📈 Futuras Mejoras
...
