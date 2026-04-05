import subprocess
import json
import os
from config import BASE_DIR, DOCKER_IMAGE, THREAD_NUM, ACCURACY, MAX_ITERATIONS

def generate_solver_input(pot, stack, board, ip_range, oop_range, output_filename="solver_input.txt"):
    """Generates the input commands for TexasSolverConsole."""
    
    # TexasSolver requires comma separated board: e.g. "As,Ks,Qs"
    formatted_board = board
    if "," not in board and len(board) >= 6:
        cards = [board[i:i+2] for i in range(0, len(board), 2)]
        formatted_board = ",".join(cards)

    commands = [
        "set_pot {}".format(pot),
        "set_effective_stack {}".format(stack),
        "set_board {}".format(formatted_board),
        "set_range_ip {}".format(ip_range),
        "set_range_oop {}".format(oop_range),
    ]
    
    # TexasSolver string `board` length: Flop=6, Turn=8, River=10 (unformatted)
    clean_board = board.replace(",", "")
    length = len(clean_board)
    streets = []
    if length <= 6:
        streets.extend(["flop", "turn", "river"])
    elif length == 8:
        streets.extend(["turn", "river"])
    else:
        streets.append("river")

    for s in streets:
        commands.extend([
            "set_bet_sizes oop,{},bet,50,100".format(s),
            "set_bet_sizes oop,{},raise,50,100".format(s),
            "set_bet_sizes oop,{},allin".format(s),
            "set_bet_sizes ip,{},bet,50,100".format(s),
            "set_bet_sizes ip,{},raise,50,100".format(s),
            "set_bet_sizes ip,{},allin".format(s),
        ])
        
    commands.extend([
        "set_allin_threshold 0.67",
        "build_tree",
        "set_thread_num {}".format(THREAD_NUM),
        "set_accuracy {}".format(ACCURACY),
        "set_max_iteration {}".format(MAX_ITERATIONS),
        "set_use_isomorphism 1",
        "start_solve",
        "set_dump_rounds 2",
        "dump_result /app/data/output_result.json"
    ])
    
    # IMPORTANTE: Forzar saltos de linea Unix (\n) para evitar errores en Docker (Linux)
    with open(output_filename, "w", newline='\n') as f:
        f.write("\n".join(commands))
    
    return output_filename

def run_solver(input_file):
    """Runs the TexasSolver Docker container."""
    current_dir = os.path.abspath(os.getcwd())
    cmd = [
        "docker", "run", "--rm",
        "-v", "{}:/app/data".format(current_dir),
        DOCKER_IMAGE,
        "--input_file", "/app/data/{}".format(input_file),
        "--resource_dir", "/app/resources"
    ]
    try:
        proc = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("[SOLVER LOG]:\n{}".format(proc.stdout))
        return True
    except subprocess.CalledProcessError as e:
        print("[SOLVER ERROR] Fallo Docker. Salida de la consola:\n--- STDOUT ---\n{}\n--- STDERR ---\n{}".format(e.stdout, e.stderr))
        return False

def parse_results(result_file="output_result.json"):
    if not os.path.exists(result_file): return None
    try:
        with open(result_file, "r") as f:
            data = json.load(f)
            if "strategy" in data:
                return data["strategy"]
    except:
        return None
    return None
