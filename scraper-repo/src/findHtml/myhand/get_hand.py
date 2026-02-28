import os
import csv
from bs4 import BeautifulSoup

# Load card backgrounds mapping
card_mapping = {}
_current_dir = os.path.dirname(os.path.abspath(__file__))
_csv_path = os.path.join(_current_dir, "..", "..", "..", "card_backgrounds.csv")

if os.path.exists(_csv_path):
    with open(_csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            card_mapping[row['Background URL']] = row['Name']

def get_target_frame(page):
    """
    Busca el frame interno más profundo del juego.
    """
    print(f"[DEBUG-HAND] Buscando frame en {len(getattr(page, 'frames', []))} frames disponibles...")
    if hasattr(page, 'frames'):
        # 1. Buscar el frame del servidor de poker real
        for frame in page.frames:
            if "poker-server.com" in frame.url or "latpoker" in frame.url:
                print(f"[DEBUG-HAND] ✅ Frame interno encontrado: {frame.url[:80]}...")
                return frame
        # 2. Buscar el contenedor intermedio
        for frame in page.frames:
            if "app3.php" in frame.url:
                print(f"[DEBUG-HAND] ⚠️ Solo se encontró frame intermedio (app3.php).")
                return frame
    return page

def find_player_bar(target, player_name):
    """
    Busca el contenedor (bar) del jugador por su nombre.
    """
    try:
        selector = f".player-name:has-text('{player_name}')"
        print(f"[DEBUG-HAND] Buscando jugador '{player_name}' en frame {getattr(target, 'url', 'Unknown URL')[:80]}...")
        
        # El locator de Playwright es perezoso, verificamos visibilidad
        name_element = target.locator(selector).first
        
        if not name_element.is_visible():
            # Pequeña espera si no es visible
            print(f"[DEBUG-HAND] Jugador no visible de inmediato, esperando...")
            target.page().wait_for_timeout(500)
            if not name_element.is_visible():
                print(f"[DEBUG-HAND] ❌ Jugador '{player_name}' no localizado.")
                return None
        
        print(f"[DEBUG-HAND] ✅ Jugador '{player_name}' localizado. Buscando panel...")
        return target.locator(".panel.r-player").filter(has=name_element).first
    except Exception as e:
        print(f"[ERROR-HAND] Error localizando barra: {e}")
        return None

def extract_card_name(card_html, mapping):
    soup = BeautifulSoup(card_html, 'html.parser')
    card_name = "Unknown"
    
    # Check face
    face_div = soup.find("div", class_="face")
    if face_div and 'style' in face_div.attrs:
        style = face_div['style']
        bg_url = extract_bg_url(style)
        if bg_url and bg_url in mapping:
            card_name = mapping[bg_url]
            
    # If not, check back
    if card_name == "Unknown":
        back_div = soup.find("div", class_="back")
        if back_div and 'style' in back_div.attrs:
            style = back_div['style']
            bg_url = extract_bg_url(style)
            if bg_url and bg_url in mapping:
                card_name = mapping[bg_url]
    return card_name

def extract_bg_url(style):
    if 'background-image' in style:
        url_start = style.find('url(')
        if url_start != -1:
            url_end = style.find(')', url_start)
            if url_end != -1:
                return style[url_start+4:url_end].strip('"').strip("'")
    return None

def get_hand(page, player_name):
    """
    Obtiene las cartas de la mano de un jugador usando Playwright.
    'page' puede ser Page o Frame.
    """
    try:
        target = get_target_frame(page)
        bar = find_player_bar(target, player_name)
        
        if not bar:
            return []

        cards_selector = ".card-holder .r-card"
        cards_locator = bar.locator(cards_selector)
        count = cards_locator.count()
        print(f"[DEBUG-HAND] Encontradas {count} cartas para {player_name}.")
        
        hand = []
        for i in range(min(2, count)):
            card_html = cards_locator.nth(i).inner_html()
            card_name = extract_card_name(card_html, card_mapping)
            print(f"  -> [DEBUG-HAND] Carta {i}: {card_name}")
            hand.append(card_name)
                
        return hand
    except Exception as e:
        print(f"[ERROR-HAND] Error general: {e}")
        return []
