from core.solver import generate_solver_input, run_solver, parse_results
from config import DEFAULT_IP_RANGE, DEFAULT_OOP_RANGE

class PokerBridge:
    def solve(self, hand, board, pot=100, stack=1000):
        if not hand or len(hand) < 2 or hand[0] == "No players":
            return {"error": "Mano inválida"}

        board_str = ",".join(board)
        
        print(f"\n[BRIDGE] Enviando a TexasSolver: Mano={hand}, Mesa={board}, Bote={pot}")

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
        if strategy:
            self._print_strategy(strategy)
            return {"success": True, "strategy": strategy}
        return {"error": "No se obtuvieron resultados"}

    def _print_strategy(self, strat_node):
        actions = strat_node.get("actions", [])
        hands = strat_node.get("strategy", {})
        print(f"   Acciones GTO: {actions}")
        count = 0
        for hand, probs in hands.items():
            if count >= 8: break
            actions_str = ", ".join([f"{actions[i]}: {prob:.1%}" for i, prob in enumerate(probs) if prob > 0.05])
            print(f"   -> {hand}: {actions_str}")
            count += 1
