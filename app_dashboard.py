import streamlit as st
import os
import sys
import time
from datetime import datetime
import pandas as pd
import pygame

# --- CONFIGURACIÓN DE RUTAS ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SCRAPER_DIR = os.path.join(BASE_DIR, "scraper-repo")
sys.path.append(BASE_DIR)
sys.path.append(SCRAPER_DIR)

from src import Browser
from src.findHtml.flop_finder import get_flop
from src.findHtml.poker_finder import process_players_in_chunks, get_bets
from core.database import PokerDB
from core.bridge import PokerBridge
import re

# --- CONSTANTES ---
CAPTURE_DIR = os.path.join(BASE_DIR, "debug_captures")
SCAN_INTERVAL = 2  # Segundos entre escaneos para que sea fluido

# --- TEST DE AUDIO ---
def test_audio():
    """Prueba los 3 sonidos al iniciar (solo una vez)."""
    if st.session_state.get('audio_tested', False):
        return
    
    st.session_state['audio_tested'] = True
    
    try:
        pygame.mixer.init()
        assets_dir = os.path.join(SCRAPER_DIR, "src", "assets")
        test_files = ["fold.mp3", "raise.mp3", "pay.mp3"]
        
        for f in test_files:
            fpath = os.path.join(assets_dir, f)
            if os.path.exists(fpath):
                pygame.mixer.music.load(fpath)
                pygame.mixer.music.play()
                time.sleep(0.4)
                
        print("[AUDIO] Test completado")
    except Exception as e:
        print(f"[AUDIO] Error en test: {e}")

# --- CONFIGURACIÓN UI ---
st.set_page_config(page_title="Texas Live Scraper", layout="wide", page_icon="🎴")

def init_session_state():
    if 'last_board' not in st.session_state: st.session_state['last_board'] = []
    if 'last_players' not in st.session_state: st.session_state['last_players'] = []
    if 'last_bets' not in st.session_state: st.session_state['last_bets'] = {}
    if 'scanning_active' not in st.session_state: st.session_state['scanning_active'] = False
    if 'last_update' not in st.session_state: st.session_state['last_update'] = "Nunca"
    if 'last_advice_played' not in st.session_state: st.session_state['last_advice_played'] = None
    if 'stable_since' not in st.session_state: st.session_state['stable_since'] = time.time()
    if 'last_stable_hash' not in st.session_state: st.session_state['last_stable_hash'] = ""
    if 'last_solver_run_state' not in st.session_state: st.session_state['last_solver_run_state'] = ""
    if 'pygame_ready' not in st.session_state: st.session_state['pygame_ready'] = False

def play_advice_audio(advice):
    """Reproduce audio usando pygame."""
    audio_file = ""
    advice_lower = advice.lower()
    
    if "fold" in advice_lower:
        audio_file = "fold.mp3"
    elif "raise" in advice_lower or "bet" in advice_lower or "allin" in advice_lower:
        audio_file = "raise.mp3"
    elif "call" in advice_lower or "check" in advice_lower or "pay" in advice_lower:
        audio_file = "pay.mp3"
        
    if audio_file:
        file_path = os.path.join(SCRAPER_DIR, "src", "assets", audio_file)
        if os.path.exists(file_path):
            try:
                if not st.session_state.get('pygame_ready', False):
                    pygame.mixer.init()
                    st.session_state['pygame_ready'] = True
                
                if pygame.mixer.music.get_busy():
                    pygame.mixer.music.stop()
                
                pygame.mixer.music.load(file_path)
                pygame.mixer.music.play()
            except Exception as e:
                print(f"[AUDIO] Error reproduciendo: {e}")

@st.cache_resource
def get_poker_db():
    return PokerDB()

# --- MAIN APP ---

def get_card_url(card_str):
    if not card_str: return None
    
    # Soporte para el formato mapeado de la web (ej. "12.0" para As de tréboles)
    if '.' in card_str:
        try:
            r_idx, s_idx = map(int, card_str.split('.'))
            rank_map = ['2','3','4','5','6','7','8','9','10','jack','queen','king','ace']
            suit_map = ['clubs', 'diamonds', 'hearts', 'spades']
            
            if 0 <= r_idx < len(rank_map) and 0 <= s_idx < len(suit_map):
                rn = rank_map[r_idx]
                sn = suit_map[s_idx]
                return f"https://raw.githubusercontent.com/hayeah/playing-cards-assets/master/png/{rn}_of_{sn}.png"
        except:
            pass

    if len(card_str) != 2: return None
    ranks = {'2':'2','3':'3','4':'4','5':'5','6':'6','7':'7','8':'8','9':'9','T':'10','J':'jack','Q':'queen','K':'king','A':'ace'}
    suits = {'h':'hearts','d':'diamonds','c':'clubs','s':'spades'}
    rn = ranks.get(card_str[0].upper(), card_str[0])
    sn = suits.get(card_str[1].lower(), card_str[1])
    return f"https://raw.githubusercontent.com/hayeah/playing-cards-assets/master/png/{rn}_of_{sn}.png"

def get_card_img_html(card_str):
    url = get_card_url(card_str)
    if url:
        return f'<img src="{url}" height="60" style="margin-right:2px; vertical-align:middle;">'
    return card_str

# --- MAIN APP ---

def main():
    init_session_state()
    test_audio()
    db = get_poker_db()
    
    st.title("🎴 Texas Live Scraper & Debugger")
    
    # --- BARRA LATERAL ---
    with st.sidebar:
        st.header("🎮 Controles")
        if not st.session_state['scanning_active']:
            if st.button("▶️ INICIAR ESCANEO EN VIVO", type="primary", use_container_width=True):
                st.session_state['scanning_active'] = True
                st.rerun()
        else:
            if st.button("🛑 DETENER ESCANEO", type="secondary", use_container_width=True):
                st.session_state['scanning_active'] = False
                st.rerun()
        
        st.info(f"Última actualización: {st.session_state['last_update']}")

    # --- ZONA DE VISUALIZACIÓN ---
    col_mesa = st.container()
    
    with col_mesa:
        st.subheader("🟢 Datos Capturados")
        
        # 1. Mostrar Cartas de la Mesa
        board = st.session_state['last_board']
        if board:
            board_imgs = "".join([get_card_img_html(c) for c in board])
            st.markdown(f'<div style="padding: 1rem; border-radius: 0.5rem; background-color: #d1e7dd; color: #0f5132; margin-bottom: 1rem;"><strong>MESA:</strong><br>{board_imgs}</div>', unsafe_allow_html=True)
        else:
            st.info("Mesa vacía o no detectada.")
            
        # 2. Mostrar Jugadores y Montos
        players = st.session_state['last_players']
        bets = st.session_state['last_bets']
        
        if players:
            display_data = []
            for p in players:
                seat = p.get('seat')
                bet = bets.get(seat, "0")
                status = p.get('status', 'Active')
                
                # Make status visually distinct matching the requested behavior
                if status == "Fold":
                    status_display = "❌ Fold"
                else:
                    status_display = "✅ " + status
                    
                cards = p.get('cards', [])
                c1_url = get_card_url(cards[0]) if len(cards) > 0 else None
                c2_url = get_card_url(cards[1]) if len(cards) > 1 else None

                name = p.get('name')
                metrics = db.get_player_metrics(name) if name else {"vpip": 0, "pfr": 0, "af": 0, "hands": 0}
                
                display_data.append({
                    "Asiento": int(seat) if seat and seat.isdigit() else 99,
                    "Jugador": name,
                    "Estado": status_display,
                    "VPIP%": metrics["vpip"],
                    "PFR%": metrics["pfr"],
                    "AF": metrics["af"],
                    "Manos": metrics["hands"],
                    "Carta 1": c1_url,
                    "Carta 2": c2_url,
                    "Stack": p.get('cash'),
                    "Apuesta": bet
                })
            
            df = pd.DataFrame(display_data)
            
            # Orden personalizado: 6, 0, 1, 2, 3, 4, 5
            # Mapeamos los asientos a un orden numérico para el sort
            custom_order = {6: 0, 0: 1, 1: 2, 2: 3, 3: 4, 4: 5, 5: 6}
            df['sort_order'] = df['Asiento'].map(lambda x: custom_order.get(x, 100))
            
            df = df.sort_values('sort_order').drop('sort_order', axis=1)
            # Volver a string para la UI
            df["Asiento"] = df["Asiento"].apply(lambda x: str(x) if x != 99 else "N/A")
            
            st.dataframe(
                df, 
                hide_index=True,
                column_config={
                    "VPIP%": st.column_config.NumberColumn("VPIP%", help="Voluntarily Put in Pot: % de veces que pone dinero voluntariamente pre-flop."),
                    "PFR%": st.column_config.NumberColumn("PFR%", help="Pre-Flop Raise: Frecuencia con la que sube la apuesta antes del flop."),
                    "AF": st.column_config.NumberColumn("AF", help="Aggression Factor (0 a 10): 0 es nada agresivo (solo hace calls), 10 es hiper-agresivo (todo lo que hace son raises post-flop)."),
                    "Manos": st.column_config.NumberColumn("Manos", help="Cantidad total de manos registradas para este jugador."),
                    "Carta 1": st.column_config.ImageColumn("Carta 1", help="Primera carta"),
                    "Carta 2": st.column_config.ImageColumn("Carta 2", help="Segunda carta")
                }
            )
        else:
            st.caption("Buscando jugadores...")


    # --- LÓGICA DE ESCANEO ---
    with Browser(headless=False) as page:
        # Bucle de Escaneo Automático
        if st.session_state['scanning_active']:
            # 1. Escaneo de datos
            new_board = []
            for frame in page.frames:
                res = get_flop(frame)
                if res:
                    new_board = res
                    break
            
            new_players = process_players_in_chunks(page)
            new_bets = get_bets(page)
            
            # Detectar nueva mano: si antes había cartas en flop y ahora no
            if len(st.session_state['last_board']) > 0 and len(new_board) == 0:
                st.session_state['current_hand_id'] = int(time.time())
            elif 'current_hand_id' not in st.session_state:
                st.session_state['current_hand_id'] = int(time.time())
                
            hand_id = st.session_state['current_hand_id']

            # 2. Detectar cambios
            if new_board != st.session_state['last_board']:
                st.session_state['last_board'] = new_board

            st.session_state['last_players'] = new_players
            st.session_state['last_bets'] = new_bets
            st.session_state['last_update'] = datetime.now().strftime("%H:%M:%S")
            
            # 3. Guardar en DB
            saved_to_db = False
            if new_players:
                db.save_snapshot(hand_id, new_board, new_players, new_bets)
                saved_to_db = True

            for p in new_players:
                if p.get('name'):
                    db.upsert_player(p['name'])
            
            if saved_to_db:
                st.toast("✅ Estado de la partida guardado en MongoDB")
                
            # --- Evaluar GTO para mi mano ---
            hero_player = next((p for p in new_players if len(p.get('cards', [])) == 2 and p.get('status') != 'Fold'), None)
            
            if hero_player:
                hero_seat = hero_player.get('seat')
                hero_cards = hero_player['cards']
                hero_cash_str = hero_player.get('cash', '1000')
                hero_base_cash = float(re.sub(r'[^\d.]', '', hero_cash_str) or 1000)
                
                active_players = len([p for p in new_players if p.get('status') != 'Fold' and p.get('cash')])
                
                hero_bet_str = new_bets.get(hero_seat, '0') if hero_seat else '0'
                hero_bet = float(re.sub(r'[^\d.]', '', hero_bet_str) or 0)
                
                opp_bet = 0
                total_pot = 0
                for seat, bstr in new_bets.items():
                    val = float(re.sub(r'[^\d.]', '', bstr) or 0)
                    total_pot += val
                    if seat != hero_seat and val > opp_bet:
                        opp_bet = val
                
                if total_pot == 0: total_pot = 10
                
                current_state_hash = f"{hero_cards}_{new_board}_{hero_bet}_{opp_bet}_{active_players}_{total_pot}"
                
                if current_state_hash != st.session_state['last_stable_hash']:
                    st.session_state['last_stable_hash'] = current_state_hash
                    st.session_state['stable_since'] = time.time()
                
                time_stable = time.time() - st.session_state['stable_since']
                
                if time_stable >= 3.0:
                    if st.session_state['last_solver_run_state'] != current_state_hash:
                        bridge = PokerBridge()
                        st.toast(f"⏳ Evaluando {hero_cards} (Pot: {total_pot}, Call: {max(0, opp_bet - hero_bet)}) contra {active_players-1} villano/s", icon="🤖")
                        
                        res = bridge.solve(
                            hand=hero_cards, 
                            board=new_board, 
                            pot=total_pot, 
                            stack=hero_base_cash, 
                            hero_bet=hero_bet, 
                            opp_bet=opp_bet, 
                            active_players=active_players
                        )
                        
                        st.session_state['last_solver_run_state'] = current_state_hash
                        
                        if res.get("success"):
                            advice = res['advice']
                            desc = f"Consejo GTO ({res['process_time']:.2f}s) | Jugadores: {active_players} | A pagar: {max(0, opp_bet - hero_bet)} -> Acción: {advice}"
                            st.toast(f"✅ {desc}", icon="🤖")
                            print(f"👉 {desc}")
                            
                            play_advice_audio(advice)
                        else:
                            print(f"👉 EV falló: {res.get('error')}")
            
            time.sleep(SCAN_INTERVAL)
            st.rerun()

if __name__ == "__main__":
    main()
