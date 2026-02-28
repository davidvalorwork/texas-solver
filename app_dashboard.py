import streamlit as st
import os
import sys
import time
from datetime import datetime

# --- CONFIGURACIÓN DE RUTAS ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SCRAPER_DIR = os.path.join(BASE_DIR, "scraper-repo")
sys.path.append(BASE_DIR)
sys.path.append(SCRAPER_DIR)

from src import Browser
from src.findHtml.flop_finder import get_flop
from src.findHtml.poker_finder import process_players_in_chunks
from core.database import PokerDB

# --- CONSTANTES ---
CAPTURE_DIR = os.path.join(BASE_DIR, "debug_captures")
SCAN_INTERVAL = 3  # Segundos entre escaneos en modo continuo

# --- INICIALIZACIÓN DE STREAMLIT ---
st.set_page_config(page_title="Texas Poker Debugger", layout="wide", page_icon="🃏")

def init_session_state():
    """Inicializa las variables de estado si no existen."""
    defaults = {
        'logs': [],
        'last_board': [],
        'last_players': [],
        'scanning_active': False,
        'frame_count': 0
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

def add_log(msg):
    """Añade un mensaje al historial con timestamp."""
    timestamp = datetime.now().strftime("%H:%M:%S")
    st.session_state['logs'].insert(0, f"[{timestamp}] {msg}")

@st.cache_resource
def get_db():
    return PokerDB()

# --- LÓGICA DE ESCANEO Y DEBUG ---

def dump_all_frames_to_html(page, label):
    """Genera un archivo HTML único con el contenido de todos los iframes detectados."""
    if not os.path.exists(CAPTURE_DIR):
        os.makedirs(CAPTURE_DIR)
        
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_FULL_DEBUG_{label}.html"
    filepath = os.path.join(CAPTURE_DIR, filename)
    
    # Construcción del HTML de debug
    html_parts = [
        "<html><head><style>",
        "body { font-family: sans-serif; background: #f0f2f6; padding: 20px; }",
        ".frame-box { border: 5px solid #ff4b4b; margin-bottom: 50px; background: white; border-radius: 10px; overflow: hidden; }",
        ".frame-header { background: #ff4b4b; color: white; padding: 10px 20px; }",
        ".frame-content { padding: 20px; overflow-x: auto; }",
        "</style></head><body>",
        f"<h1>🚨 DEBUG DUMP: {label} ({timestamp})</h1>",
        f"<p>Frames detectados: {len(page.frames)}</p><hr>"
    ]
    
    for i, frame in enumerate(page.frames):
        try:
            content = frame.evaluate("() => document.documentElement.outerHTML")
            html_parts.append(f"""
                <div class="frame-box">
                    <div class="frame-header">
                        <h2>FRAME #{i}</h2>
                        <small><b>URL:</b> {frame.url}</small>
                    </div>
                    <div class="frame-content">{content}</div>
                </div>
            """)
        except Exception as e:
            html_parts.append(f"<div class='frame-box' style='border-color:gray;'><h3>Error en Frame #{i}: {e}</h3></div>")
            
    html_parts.append("</body></html>")
    
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("".join(html_parts))
        return filename
    except Exception as e:
        print(f"Error al guardar debug: {e}")
        return None

def scan_poker_data(page):
    """Busca cartas y jugadores en todos los frames disponibles."""
    board = []
    players = []
    
    # 1. Buscar cartas (recorriendo todos los frames)
    for frame in page.frames:
        found_cards = get_flop(frame)
        if found_cards:
            board = found_cards
            break
            
    # 2. Buscar jugadores (la función ya maneja su propia lógica de frames)
    players = process_players_in_chunks(page)
    
    return board, players

# --- INTERFAZ DE USUARIO (UI) ---

def main():
    init_session_state()
    db = get_db()
    
    st.title("🃏 Texas Poker Multi-Frame Debugger")
    
    # --- BARRA LATERAL (CONTROLES) ---
    with st.sidebar:
        st.header("🎮 Controles")
        
        # Botón de Escaneo Continuo
        if not st.session_state['scanning_active']:
            if st.button("▶️ Iniciar Escaneo Continuo", type="primary", use_container_width=True):
                st.session_state['scanning_active'] = True
                add_log("🚀 Escaneo automático activado.")
                st.rerun()
        else:
            if st.button("🛑 Detener Escaneo", type="secondary", use_container_width=True):
                st.session_state['scanning_active'] = False
                add_log("🛑 Escaneo automático detenido.")
                st.rerun()
        
        st.divider()
        
        # Acciones de Debug
        if st.button("📸 Volcado HTML Total", use_container_width=True):
            with st.spinner("Generando volcado..."):
                # Necesitamos acceso a 'page' aquí, así que lo manejamos en el loop principal
                st.session_state['trigger_dump'] = True

        if st.button("🗑️ Limpiar Historial", use_container_width=True):
            st.session_state['logs'] = []
            st.rerun()

    # --- NAVEGADOR Y LÓGICA PRINCIPAL ---
    with Browser(headless=False) as page:
        st.session_state['frame_count'] = len(page.frames)
        
        # Manejar triggers manuales
        if st.session_state.get('trigger_dump'):
            fname = dump_all_frames_to_html(page, "MANUAL")
            if fname: add_log(f"📸 Debug guardado: {fname}")
            st.session_state['trigger_dump'] = False

        # Bucle de escaneo (automático o manual implícito)
        if st.session_state['scanning_active']:
            with st.spinner("Escaneando mesa..."):
                board, players = scan_poker_data(page)
                
                # Detectar cambios significativos para auto-debug
                if board != st.session_state['last_board']:
                    add_log(f"🔄 Mesa cambió: {st.session_state['last_board']} -> {board}")
                    dump_all_frames_to_html(page, f"AUTO_CHANGE_{len(board)}cards")
                    st.session_state['last_board'] = board
                
                st.session_state['last_players'] = players
                
                # Actualizar DB
                for p in players:
                    db.upsert_player(p['name'])
            
            time.sleep(SCAN_INTERVAL)
            st.rerun()

        # --- VISUALIZACIÓN DE RESULTADOS ---
        col_main, col_side = st.columns([1, 1])
        
        with col_main:
            st.subheader("📋 Estado de la Mesa")
            
            # Mostrar Cartas
            if st.session_state['last_board']:
                st.success(f"**Cartas Detectadas:** {' | '.join(st.session_state['last_board'])}")
            else:
                st.info("Esperando detección de cartas...")
            
            # Mostrar Jugadores
            st.write("**Jugadores:**")
            if st.session_state['last_players']:
                for p in st.session_state['last_players']:
                    st.code(f"{p['name']}: {p['cash']}")
            else:
                st.caption("No se detectan jugadores en este ciclo.")

            st.divider()
            st.write(f"**Frames activos en el navegador:** {st.session_state['frame_count']}")
            with st.expander("Ver URLs de los frames"):
                for i, f in enumerate(page.frames):
                    st.text(f"#{i}: {f.url}")

        with col_side:
            st.subheader("📝 Historial de Eventos")
            for log in st.session_state['logs'][:20]:
                st.text(log)

if __name__ == "__main__":
    main()
