import os
from .flop.extract import extract_background_strings
from .flop.background_mapper import (
    load_background_mapping,
    translate_background_to_name,
)

def get_flop(page):
    """
    Encuentra todas las cartas de la mesa dentro de r-table-cards usando Playwright.
    'page' puede ser una instancia de Page o Frame de Playwright.
    """
    try:
        selector = ".r-table-cards.max-cards-5 .card-holder .r-card"
        print(f"[DEBUG-FLOP] Buscando mesa con selector: '{selector}' en {getattr(page, 'url', 'Unknown URL')[:80]}...")
        
        cards = page.query_selector_all(selector)
        
        if not cards:
            print("[DEBUG-FLOP] No se encontraron cartas. Esperando 1s...")
            page.wait_for_timeout(1000)
            cards = page.query_selector_all(selector)
            
        print(f"[DEBUG-FLOP] Se encontraron {len(cards)} cartas en la mesa.")

        # Extraer backgrounds de las cartas encontradas
        backgrounds = extract_background_strings(cards)

        # Cargar el mapeo desde el CSV
        csv_path = os.path.join(
            os.path.dirname(__file__), "..", "..", "card_backgrounds.csv"
        )
        mapping = load_background_mapping(csv_path)

        # Traducir backgrounds a nombres
        translated_names = [
            translate_background_to_name(bg, mapping) for bg in backgrounds
        ]
        
        # Filtrar 'Unknown'
        translated_names = [name for name in translated_names if name != "Unknown"]
        print(f"[DEBUG-FLOP] Mesa detectada: {translated_names}")

        return translated_names
    except Exception as e:
        print(f"[ERROR-FLOP] Error buscando mesa: {e}")
        return []
