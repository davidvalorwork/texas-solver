import time
import sys
import os
import re

# --- CONFIGURACIÓN DE RUTAS ---
import config
sys.path.append(config.BASE_DIR)
sys.path.append(config.SCRAPER_DIR)

# --- IMPORTACIONES ---
from core.bridge import PokerBridge
from core.database import PokerDB

try:
    from src import Browser
    from src.findHtml.poker_finder import process_players_in_chunks
    from src.findHtml.flop_finder import get_flop
    from src.findHtml.myhand.get_hand import get_hand
except ImportError as e:
    print(f"[X] Error: No se pudo importar el scraper. {e}")
    sys.exit(1)

def clean_cash(val):
    if not val: return 1000
    cleaned = re.sub(r'[^\d]', '', str(val))
    return int(cleaned) if cleaned else 1000

def get_target_frame(page):
    """
    Busca el frame interno más profundo del juego.
    """
    # 1. Buscar frame más específico (PokerServer)
    for frame in page.frames:
        if any(k in frame.url.lower() for k in ["poker-server", "latpoker", "html5-apuestasroyal"]):
            return frame
            
    # 2. Buscar contenedor (app3.php)
    for frame in page.frames:
        if any(k in frame.url.lower() for k in ["app3.php", "redirect=poker"]):
            return frame
            
    return page

def get_pot(target):
    """
    Obtiene el valor del bote (pot) usando Playwright.
    'target' puede ser Page o Frame.
    """
    try:
        # Buscamos elementos que contengan pot-value o total-pot
        # Playwright permite buscar por texto o selectores CSS combinados
        pot_selector = ".pot-value, .total-pot, [class*='pot-value'], [class*='total-pot']"
        pot_elem = target.locator(pot_selector).first
        
        if pot_elem.is_visible():
            text = pot_elem.inner_text()
            return clean_cash(text)
        return 100
    except:
        return 100

def run():
    bridge = PokerBridge()
    db = PokerDB()
    
    last_board = []
    last_hand = []

    print("\n" + "#"*60)
    print(" TEXAS SOLVER GTO - SISTEMA INTEGRADO (PRO)")
    print("#"*60 + "\n")

    try:
        with Browser() as page:
            print(f"[*] Conectado a Chrome. Navegando a {config.URL}...")
            # En Playwright usamos goto
            page.goto(config.URL, wait_until="load")
            time.sleep(config.WAIT_INITIAL_LOAD)

            while True:
                try:
                    # Detectar el frame del juego
                    target = get_target_frame(page)
                    
                    # --- RECOLECCIÓN DE DATOS ---
                    # process_players_in_chunks ya maneja frames internamente, pero es mejor pasarle el target si ya lo tenemos
                    players = process_players_in_chunks(page)
                    board = get_flop(target)
                    my_hand = get_hand(target, config.MY_PLAYER_NAME)
                    pot = get_pot(target)
                    
                    # --- PROCESAMIENTO ---
                    my_stack = 1000
                    for p in players:
                        name = p.get("name")
                        if name:
                            db.upsert_player(name)
                            if name == config.MY_PLAYER_NAME:
                                my_stack = clean_cash(p.get("cash"))

                    # --- ANÁLISIS ---
                    # Evitamos Unknown o No players para el análisis
                    if my_hand and len(my_hand) == 2 and my_hand[0] not in ["Unknown", "No players", "No hay mano"]:
                        if my_hand != last_hand or board != last_board:
                            print(f"\n[EVENTO] {config.MY_PLAYER_NAME}: {my_hand} | Mesa: {board} | Bote: {pot}")
                            bridge.solve(my_hand, board, pot=pot, stack=my_stack)
                            last_hand, last_board = my_hand, board
                    
                    time.sleep(config.SCAN_INTERVAL)
                    
                except Exception as e:
                    print(f"[!] Error de escaneo: {e}")
                    time.sleep(5)

    except KeyboardInterrupt:
        print("\n[!] Cerrando...")

if __name__ == "__main__":
    run()
