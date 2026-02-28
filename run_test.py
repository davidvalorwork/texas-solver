import time
import os
import sys
import datetime
from config import URL, SCRAPER_DIR, BASE_DIR

# Añadir rutas para importar el scraper
sys.path.append(BASE_DIR)
sys.path.append(SCRAPER_DIR)

try:
    from src import Browser
    from src.findHtml.flop_finder import get_flop
    from src.findHtml.poker_finder import process_players_in_chunks
except ImportError as e:
    print(f"Error importando módulos: {e}")
    sys.exit(1)

CAPTURE_DIR = os.path.join(BASE_DIR, "debug_captures")

def run_diagnostic():
    """
    Test de diagnóstico del Scraper (Playwright Migrado).
    """
    print("\n" + "="*50)
    print("TEST DE DIAGNÓSTICO DEL SCRAPER (PLAYWRIGHT)")
    print("="*50)
    
    if not os.path.exists(CAPTURE_DIR):
        os.makedirs(CAPTURE_DIR)

    try:
        # Iniciamos Browser (Playwright)
        with Browser(headless=False) as page:
            print(f"[*] Accediendo a {URL}...")
            # wait_until="networkidle" es útil para SPAs como React
            page.goto(URL, wait_until="load", timeout=60000)
            
            print("[*] Esperando carga inicial (20s)...")
            page.wait_for_timeout(20000)
            
            # Buscar el frame del juego si existe
            target = page
            for frame in page.frames:
                if "poker-live" in frame.url or "game" in frame.url:
                    target = frame
                    print(f"[*] Detectado frame del juego: {frame.url}")
                    break

            stages = ["initial_scan", "retry_scan"]
            
            for stage in stages:
                print(f"\n--- Fase de Test: {stage} ---")
                
                # 1. Detectar mesa
                board = get_flop(target)
                print(f" > Cartas detectadas en mesa: {board}")
                
                # 2. Detectar jugadores
                players = process_players_in_chunks(page) # process_players_in_chunks ya busca el frame
                print(f" > Jugadores detectados: {len(players)}")
                for p in players:
                    print(f"   - {p.get('name')}: {p.get('cash')}")

                # 3. Guardar HTML para análisis
                timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                html_content = target.content()
                filename = os.path.join(CAPTURE_DIR, f"{timestamp}_{stage}.html")
                with open(filename, "w", encoding="utf-8") as f:
                    f.write(html_content)
                print(f"[TEST] Dump guardado: {filename}")
                
                if stage != stages[-1]:
                    print("[*] Esperando 10 segundos para siguiente fase...")
                    page.wait_for_timeout(10000)
                
            print("\n" + "="*50)
            print("TEST FINALIZADO CON ÉXITO")
            print(f"Revisa la carpeta '{CAPTURE_DIR}' para ver los resultados.")
            print("="*50)

    except Exception as e:
        print(f"\n[X] Error crítico durante el test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_diagnostic()
