import time
import os
import sys

# --- CONFIGURACIÓN DE RUTAS PARA SCRAPER ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRAPER_DIR = os.path.join(BASE_DIR, "scraper-repo")
if SCRAPER_DIR not in sys.path:
    sys.path.append(SCRAPER_DIR)
    # También añadir src para que los imports internos del scraper funcionen
    sys.path.append(os.path.join(SCRAPER_DIR, "src"))

from core.solver import generate_solver_input, run_solver, parse_results
from config import DEFAULT_IP_RANGE, DEFAULT_OOP_RANGE

# IMPORTANTE: Cambiar a True para volver a usar TexasSolver (Docker)
USE_TEXAS_SOLVER = False

def format_card(card_str):
    if not card_str: return ""
    if '.' in card_str:
        try:
            r_idx, s_idx = map(int, str(card_str).split('.'))
            rank_map = ['2','3','4','5','6','7','8','9','T','J','Q','K','A']
            suit_map = ['c', 'd', 'h', 's']
            if 0 <= r_idx < len(rank_map) and 0 <= s_idx < len(suit_map):
                return "{}{}".format(rank_map[r_idx], suit_map[s_idx])
        except:
            pass
    return str(card_str)

class PokerBridge:
    def solve(self, hand, board, pot=100, stack=1000, hero_bet=0, opp_bet=0, active_players=2):
        if not hand or len(hand) < 2 or hand[0] == "No players":
            return {"error": "Mano inválida"}
            
        start_time = time.time()

        if USE_TEXAS_SOLVER:
            return self._solve_with_texas_solver(hand, board, pot, stack, hero_bet, opp_bet, active_players, start_time)
        else:
            return self._solve_with_python_evaluator(hand, board, active_players, start_time)

    def _solve_with_texas_solver(self, hand, board, pot, stack, hero_bet, opp_bet, active_players, start_time):
        board_fmt = [format_card(c) for c in board]
        hand_fmt = [format_card(c) for c in hand]
        
        board_str = "".join(board_fmt)
        if len(board_str) < 6:
            return {"error": "Esperando el Flop", "process_time": 0}
            
        hero_hand = "".join(hand_fmt)
        hero_hand_rev = "".join(hand_fmt[::-1])

        print("\n[BRIDGE] Enviando a TexasSolver: Mano={}, Mesa={}, Bote={}".format(hero_hand, board_str, pot))

        input_file = generate_solver_input(
            pot=pot,
            stack=stack,
            board=board_str,
            ip_range=DEFAULT_IP_RANGE,
            oop_range=DEFAULT_OOP_RANGE,
            output_filename="last_scraped_situation.txt"
        )

        success = run_solver(input_file)
        if not success:
            return {"error": "Error ejecutando Docker"}

        strategy = parse_results()
        process_time = time.time() - start_time
        print("[BRIDGE] Tiempo de procesamiento (Solver): {:.2f} segundos".format(process_time))

        if strategy:
            actions = strategy.get("actions", [])
            hands = strategy.get("strategy", {})
            
            my_probs = None
            if hero_hand in hands:
                my_probs = hands[hero_hand]
            elif hero_hand_rev in hands:
                my_probs = hands[hero_hand_rev]

            advice = "Desconocido"
            if my_probs:
                best_action_idx = max(range(len(my_probs)), key=my_probs.__getitem__)
                advice = actions[best_action_idx]
                
            return {
                "success": True, 
                "process_time": process_time,
                "strategy_all": strategy,
                "hero_hand": hero_hand,
                "my_probs": my_probs,
                "actions": actions,
                "advice": advice
            }
        return {"error": "No se obtuvieron resultados de GTO", "process_time": process_time}

    def _solve_with_python_evaluator(self, hand, board, active_players, start_time):
        try:
            # Importar el evaluador dinámicamente para evitar errores si no está en el path
            from src.hand_evaluator import evaluar_mano
            
            print("\n[BRIDGE] Usando Evaluador Python (Treys)...")
            # El evaluador de scraper-repo usa el formato original "12.0"
            res_eval = evaluar_mano(hand, board, num_opponents=active_players-1)
            
            process_time = time.time() - start_time
            
            if "error" in res_eval:
                return {"error": res_eval["error"], "process_time": process_time}
            
            # Convertir probabilidad a consejo (advice) simple
            win_prob_str = res_eval.get("probabilities", {}).get("win", "0%")
            win_prob = float(win_prob_str.replace("%", ""))
            
            advice = "Fold"
            if win_prob > 50:
                advice = "Raise"
            elif win_prob > 15:
                advice = "Call"
            
            print("[BRIDGE] Resultado Python: {} (Win: {})".format(advice, win_prob_str))
            
            return {
                "success": True,
                "process_time": process_time,
                "advice": advice,
                "win_prob": win_prob_str,
                "hand_class": res_eval.get("hand_class", "N/A")
            }
        except Exception as e:
            return {"error": "Error en Evaluador Python: {}".format(str(e)), "process_time": 0}
