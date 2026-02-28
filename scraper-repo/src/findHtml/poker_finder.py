import re
import os

from .flop.extract import extract_background_strings
from .flop.background_mapper import (
    load_background_mapping,
    translate_background_to_name,
)

def get_player_bars(page):
    """Encuentra todos los contenedores de jugadores (r-seat) en la mesa."""
    try:
        # El r-seat es el contenedor que tiene la posición de la mesa y engloba al panel.r-player
        selector = ".r-seat"
        elements = page.query_selector_all(selector)
        if not elements:
            return []
        return elements
    except:
        return []

def extract_player_info(seat_element):
    """Extrae datos directamente del contenedor r-seat."""
    try:
        # 1. Identificar el Asiento por clases CSS en el r-seat
        classes = seat_element.get_attribute("class") or ""
        match_s = re.search(r'\bs-(\d+)\b', classes)
        match_t = re.search(r'seat-template-(\d+)', classes)
        
        # Usamos s-X como ID de asiento primario
        seat_id = match_s.group(1) if match_s else (match_t.group(1) if match_t else None)

        # 2. Extraer Nombre y Cash buscando el panel interno
        content_el = seat_element.query_selector(".panel.r-player .r-player-bar-content")
        if not content_el: return None
        
        text = content_el.inner_text()
        lines = [line.strip() for line in text.split('\n') if line.strip()]

        # 3. Detectar estado de Fold
        fold_el = seat_element.query_selector(".pa-fold")
        status = "Fold" if fold_el else "Active"
        
        # 4. Extraer las cartas del jugador (Hole Cards) si se están mostrando
        cards = seat_element.query_selector_all(".r-card.hole-card")
        player_cards = []
        if cards:
            backgrounds = extract_background_strings(cards)
            csv_path = os.path.join(
                os.path.dirname(__file__), "..", "..", "card_backgrounds.csv"
            )
            mapping = load_background_mapping(csv_path)
            
            translated_names = [
                translate_background_to_name(bg, mapping) for bg in backgrounds
            ]
            player_cards = [name for name in translated_names if name != "Unknown"]

        if len(lines) >= 2:
            return {
                "name": lines[0],
                "cash": lines[1],
                "seat": seat_id,
                "status": status,
                "cards": player_cards
            }
        return None
    except:
        return None

def get_bets(page):
    """Escanea las apuestas y las mapea al ID de asiento (s-X o seat-template)."""
    bets = {}
    try:
        for frame in page.frames:
            # Seleccionamos elementos que tengan valor de apuesta
            bet_elements = frame.query_selector_all(".r-player-bet")
            for bet_el in bet_elements:
                value_el = bet_el.query_selector(".value")
                if not value_el: continue
                
                val_text = value_el.inner_text().strip()
                classes = bet_el.get_attribute("class") or ""
                
                # Buscamos el ID de asiento en la apuesta
                m_s = re.search(r'\bs-(\d+)\b', classes)
                m_t = re.search(r'seat-template-(\d+)', classes)
                s_id = m_s.group(1) if m_s else (m_t.group(1) if m_t else None)
                
                if s_id:
                    bets[s_id] = val_text
            if bets: break
        return bets
    except:
        return {}

def process_players_in_chunks(page):
    """
    Recorre los iframes y procesa los paneles de jugadores encontrados.
    """
    players_info = []
    try:
        for frame in page.frames:
            if "google" in frame.url or "analytics" in frame.url: continue
                
            panels = get_player_bars(frame)
            if panels:
                for p_panel in panels:
                    info = extract_player_info(p_panel)
                    if info:
                        players_info.append(info)
                
                if players_info:
                    break
                    
        return players_info
    except Exception as e:
        return []
