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
        
        cards = page.query_selector_all(selector)
        
        if not cards:
            # Eliminamos el sleep de 1s que trababa el loop cuando no hay flop
            return []
            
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

        return translated_names
    except Exception as e:
        return []
