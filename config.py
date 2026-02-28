import os
from dotenv import load_dotenv

# Cargar variables del archivo .env si existe
load_dotenv()

# --- APP CONFIG ---
URL = "https://app.apuestasroyal.com/poker-live"
MY_PLAYER_NAME = os.getenv("MY_PLAYER_NAME", "DavidV")
SCAN_INTERVAL = 3 # Segundos entre escaneos
WAIT_INITIAL_LOAD = 20 # Segundos de espera inicial

# --- MONGODB CONFIG ---
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DB_NAME = os.getenv("DB_NAME", "poker_tracker")

# --- DOCKER / SOLVER CONFIG ---
DOCKER_IMAGE = "texassolver"
THREAD_NUM = 4
ACCURACY = 0.5
MAX_ITERATIONS = 10 

# --- DEFAULT POKER RANGES ---
DEFAULT_IP_RANGE = "AA,KK,QQ,JJ,TT,99,88,77,AKs,AQs,AJs,ATs,KQs,KJs,KTs,QJs,QTs,JTs"
DEFAULT_OOP_RANGE = "AA,KK,QQ,JJ,TT,99,88,77,AKs,AQs,AJs,ATs,KQs,KJs,KTs,QJs,QTs,JTs"

# --- CHROME SESSION CONFIG ---
CHROME_PROFILE_PATH = os.getenv("CHROME_PROFILE_PATH")
CHROME_PROFILE_NAME = os.getenv("CHROME_PROFILE_NAME", "Default")

# --- DYNAMIC PATHS ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SCRAPER_DIR = os.path.join(BASE_DIR, "scraper-repo")
