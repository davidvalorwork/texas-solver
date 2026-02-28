def get_player_bars(page):
    """
    Encuentra todos los elementos de barras de jugadores en la página usando Playwright.
    'page' puede ser Page o Frame.
    """
    try:
        selector = ".r-player-bar-content"
        print(f"[DEBUG-PLAYERS] Buscando barras con selector: '{selector}' en {getattr(page, 'url', 'Unknown URL')[:80]}...")
        
        player_bars = page.query_selector_all(selector)
        
        if not player_bars:
            print("[DEBUG-PLAYERS] No se encontraron barras de inmediato. Esperando 1.5s...")
            page.wait_for_timeout(1500)
            player_bars = page.query_selector_all(selector)
            
        print(f"[DEBUG-PLAYERS] Se encontraron {len(player_bars)} barras de jugadores.")
        return player_bars
    except Exception as e:
        print(f"[ERROR-PLAYERS] Error al buscar barras: {e}")
        return []


def extract_player_info(bar_element):
    """
    Extrae el nombre del jugador y el monto de fichas de un elemento usando Playwright.
    """
    try:
        text = bar_element.inner_text()
        if not text:
            return {"name": None, "cash": None}
            
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        
        if len(lines) >= 2:
            return {"name": lines[0], "cash": lines[1]}
        elif len(lines) == 1:
             return {"name": lines[0], "cash": "0"}
        
        return {"name": None, "cash": None}
    except Exception as e:
        print(f"[ERROR-PLAYERS] Error extrayendo info de barra: {e}")
        return {"name": None, "cash": None}


def process_players_in_chunks(page):
    """
    Procesa los jugadores usando Playwright directamente en el DOM proporcionado.
    """
    try:
        player_bars = get_player_bars(page)
        players_info = []
        
        for i, bar in enumerate(player_bars):
            info = extract_player_info(bar)
            if info["name"] and info["cash"]:
                print(f"  -> [DEBUG-PLAYERS] Jugador {i}: {info['name']} ({info['cash']})")
                players_info.append(info)
                
        return players_info
    except Exception as e:
        print(f"[ERROR-PLAYERS] Error general: {e}")
        return []
