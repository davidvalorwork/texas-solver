from treys import Card, Deck, Evaluator
from src.card_converter import convert_hand_to_treys
import traceback
import random

def evaluar_mano(hand, flop, num_opponents=1):
    """
    Evalúa la mano del jugador con el flop y calcula probabilidades aproximadas.
    
    Args:
        hand (list): Lista de strings con las cartas de la mano (ej. ["12.0", "11.2"])
        flop (list): Lista de strings con las cartas del flop (ej. ["10.1", "9.3", "8.0"])
    
    num_opponents (int): Número de oponentes aleatorios a simular (por defecto 1).

    Returns:
        dict: Diccionario con resultados de evaluación y probabilidades.
    """
    try:
        evaluator = Evaluator()
        treys_hand = convert_hand_to_treys(hand)
        
        # Determinar la etapa basada en el número de cartas del flop
        num_flop_cards = len(flop)
        if num_flop_cards == 0:
            board = []
            stage = "Preflop"
            remaining_cards = 5  # Flop, turn, river
        elif num_flop_cards == 3:
            board = convert_hand_to_treys(flop)
            stage = "Flop"
            remaining_cards = 2  # Turn, river
        elif num_flop_cards == 4:
            board = convert_hand_to_treys(flop)
            stage = "Turn"
            remaining_cards = 1  # River
        elif num_flop_cards == 5:
            board = convert_hand_to_treys(flop)
            stage = "River"
            remaining_cards = 0  # Mano completa
        else:
            return {"error": f"Número de cartas del flop inesperado: {num_flop_cards}"}
        
        # Evaluar la fuerza actual de la mano
        if len(board) + len(treys_hand) >= 5:
            score = evaluator.evaluate(board, treys_hand)
            hand_class = evaluator.get_rank_class(score)
            class_string = evaluator.class_to_string(hand_class)
        else:
            score = None
            class_string = "Mano preflop - evaluación requiere al menos 5 cartas"
        
        # Calcular probabilidades aproximadas mediante simulación
        if remaining_cards > 0:
            # Simular equity contra mano aleatoria
            wins = 0
            ties = 0
            total_simulations = 1000  # Ajusta para más precisión
            
            deck = Deck()
            # Remover cartas conocidas del deck
            known_cards = set(treys_hand + board)
            deck.cards = [card for card in deck.cards if card not in known_cards]

            # Run simulations but be robust to occasional evaluator errors (skip bad simulations)
            valid_sims = 0
            attempts = 0
            max_attempts = total_simulations * 5

            while valid_sims < total_simulations and attempts < max_attempts:
                attempts += 1
                # Use a shuffled copy of the remaining cards so we don't mutate the base deck
                available = deck.cards.copy()
                random.shuffle(available)
                # Ensure there are enough cards to build the board + all opponent hands
                total_needed = remaining_cards + (num_opponents * 2)
                if len(available) < total_needed:
                    # not enough cards available for this simulation; skip
                    continue

                sim_board = board + available[:remaining_cards]
                start = remaining_cards
                opponent_hands = []
                for i in range(num_opponents):
                    opp = available[start + i*2: start + (i+1)*2]
                    opponent_hands.append(opp)

                try:
                    # Evaluar mi mano
                    my_score = evaluator.evaluate(sim_board, treys_hand)

                    # Evaluar todas las manos de los oponentes y determinar el mejor rival
                    opp_scores = []
                    for opp_hand in opponent_hands:
                        opp_scores.append(evaluator.evaluate(sim_board, opp_hand))

                except Exception:
                    # Skip this simulation if evaluator fails for any reason
                    continue

                # Determine outcome against multiple opponents:
                # lower score == better hand in treys
                best_opp_score = min(opp_scores) if opp_scores else None

                if best_opp_score is None:
                    # No opponents (shouldn't happen if num_opponents>=1), treat as loss
                    valid_sims += 1
                    continue

                if my_score < best_opp_score:
                    wins += 1
                elif my_score == best_opp_score:
                    # tie if at least one opponent equals the best score
                    ties += 1

                valid_sims += 1

            if valid_sims == 0:
                return {"error": "No valid simulations could be completed"}
            
            # Use the number of valid simulations collected
            win_rate = (wins / valid_sims) * 100
            tie_rate = (ties / valid_sims) * 100
            loss_rate = 100 - win_rate - tie_rate
            
            return {
                "stage": stage,
                "score": score if score is not None else "N/A",
                "hand_class": class_string,
                "probabilities": {
                    "win": f"{win_rate:.1f}%",
                    "tie": f"{tie_rate:.1f}%",
                    "loss": f"{loss_rate:.1f}%"
                }
            }
        else:
            # River: mano completa — calcular equity contra manos de oponentes
            # Mi puntuación final (asegurar que esté calculada)
            my_score = evaluator.evaluate(board, treys_hand) if score is None else score

            # Construir mazo restante excluyendo cartas conocidas
            deck = Deck()
            known_cards = set(treys_hand + board)
            deck.cards = [card for card in deck.cards if card not in known_cards]
            available = deck.cards

            if len(available) < num_opponents * 2:
                return {"error": f"No hay suficientes cartas restantes para {num_opponents} oponentes"}

            wins = 0
            ties = 0
            losses = 0

            # Caso 1: 1 oponente -> enumerar todas las combinaciones de 2 cartas (equity exacta)
            if num_opponents == 1:
                from itertools import combinations
                total = 0
                for opp in combinations(available, 2):
                    try:
                        opp_score = evaluator.evaluate(board, list(opp))
                    except Exception:
                        # Saltar evaluación si falla
                        continue
                    if my_score < opp_score:
                        wins += 1
                    elif my_score == opp_score:
                        ties += 1
                    else:
                        losses += 1
                    total += 1

                if total == 0:
                    return {"error": "No se pudieron evaluar manos de oponentes"}

                win_rate = (wins / total) * 100
                tie_rate = (ties / total) * 100
                loss_rate = (losses / total) * 100

            else:
                # Varios oponentes -> aproximación por Monte Carlo (aleatorizando repartos)
                import random as _random
                samples = 5000
                valid = 0
                attempts = 0
                max_attempts = samples * 5

                while valid < samples and attempts < max_attempts:
                    attempts += 1
                    avail = available.copy()
                    _random.shuffle(avail)

                    # Repartir manos para cada oponente (2 cartas cada uno)
                    opps = []
                    for i in range(num_opponents):
                        opps.append(avail[i*2:(i+1)*2])

                    try:
                        opp_scores = [evaluator.evaluate(board, opp) for opp in opps]
                    except Exception:
                        continue

                    best_opp = min(opp_scores) if opp_scores else None
                    if best_opp is None:
                        continue

                    if my_score < best_opp:
                        wins += 1
                    elif my_score == best_opp:
                        ties += 1
                    else:
                        losses += 1

                    valid += 1

                if valid == 0:
                    return {"error": "No se pudieron completar simulaciones de oponentes"}

                win_rate = (wins / valid) * 100
                tie_rate = (ties / valid) * 100
                loss_rate = (losses / valid) * 100

            return {
                "stage": stage,
                "score": score if score is not None else "N/A",
                "hand_class": class_string,
                "probabilities": {
                    "win": f"{win_rate:.1f}%",
                    "tie": f"{tie_rate:.1f}%",
                    "loss": f"{loss_rate:.1f}%"
                }
            }
    
    except Exception as e:
        return {"error": str(e), "type": type(e).__name__, "traceback": traceback.format_exc()}
