def extract_background_strings(cards):
    """
    Extrae los strings de background únicos de las cartas (face y back) usando Playwright.
    'cards' es una lista de Playwright ElementHandles o Locators.
    """
    backgrounds = []
    for card in cards:
        # Playwright: buscar elementos face y back dentro de la carta
        try:
            # Intentar obtener el estilo del elemento 'face'
            face = card.query_selector(".face")
            if face:
                face_style = face.get_attribute("style")
                if face_style and "background-image" in face_style:
                    bg_url = extract_url_from_style(face_style)
                    if bg_url:
                        backgrounds.append(bg_url)
        except Exception:
            pass
        
        try:
            # Intentar obtener el estilo del elemento 'back'
            back = card.query_selector(".back")
            if back:
                back_style = back.get_attribute("style")
                if back_style and "background-image" in back_style:
                    bg_url = extract_url_from_style(back_style)
                    if bg_url:
                        backgrounds.append(bg_url)
        except Exception:
            pass
    
    # Mantener el orden si es posible pero eliminar duplicados
    seen = set()
    unique_backgrounds = []
    for bg in backgrounds:
        if bg not in seen:
            unique_backgrounds.append(bg)
            seen.add(bg)
            
    print(f"Total de backgrounds únicos encontrados: {len(unique_backgrounds)}")
    return unique_backgrounds

def extract_url_from_style(style):
    """Extrae la URL de background-image del estilo."""
    if "background-image" in style:
        # Manejar formatos como background-image: url("...") o url(...)
        start_marker = "url("
        start_idx = style.find(start_marker)
        if start_idx == -1:
            return None
            
        start = start_idx + len(start_marker)
        # Quitar comillas si existen
        if style[start] in ['"', "'"]:
            quote = style[start]
            start += 1
            end = style.find(quote, start)
        else:
            end = style.find(")", start)
            
        if end > start:
            return style[start:end]
    return None
