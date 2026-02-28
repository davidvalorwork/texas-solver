import subprocess
import json
import os
from config import BASE_DIR, DOCKER_IMAGE, THREAD_NUM, ACCURACY, MAX_ITERATIONS

def generate_solver_input(pot, stack, board, ip_range, oop_range, output_filename="solver_input.txt"):
    """Generates the input commands for TexasSolverConsole."""
    commands = [
        f"set_pot {pot}",
        f"set_effective_stack {stack}",
        f"set_board {board}",
        f"set_range_ip {ip_range}",
        f"set_range_oop {oop_range}",
        # Bet settings - simplified for demo, can be expanded in config
        "set_bet_sizes oop,flop,bet,50,100",
        "set_bet_sizes oop,flop,raise,50,100",
        "set_bet_sizes oop,flop,allin",
        "set_bet_sizes ip,flop,bet,50,100",
        "set_bet_sizes ip,flop,raise,50,100",
        "set_bet_sizes ip,flop,allin",
        "set_allin_threshold 0.67",
        "build_tree",
        f"set_thread_num {THREAD_NUM}",
        f"set_accuracy {ACCURACY}",
        f"set_max_iteration {MAX_ITERATIONS}",
        "set_use_isomorphism 1",
        "start_solve",
        "set_dump_rounds 2",
        "dump_result /app/data/output_result.json"
    ]
    
    with open(output_filename, "w", newline='\n') as f:
        f.write("\n".join(commands))
    
    return output_filename

def run_solver(input_file):
    """Runs the TexasSolver Docker container."""
    current_dir = os.path.abspath(os.getcwd())
    cmd = [
        "docker", "run", "--rm",
        "-v", f"{current_dir}:/app/data",
        DOCKER_IMAGE,
        "--input_file", f"/app/data/{input_file}",
        "--resource_dir", "/app/resources"
    ]
    try:
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        return True
    except subprocess.CalledProcessError:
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
