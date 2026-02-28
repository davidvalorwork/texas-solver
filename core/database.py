import datetime
from pymongo import MongoClient
from config import MONGO_URI, DB_NAME

class PokerDB:
    def __init__(self, uri=MONGO_URI, db_name=DB_NAME):
        try:
            self.client = MongoClient(uri, serverSelectionTimeoutMS=2000)
            self.client.server_info()
            self.db = self.client[db_name]
            self.players_col = self.db["players"]
            self.hands_col = self.db["hands_history"]
            print(f"[DB] Conectado exitosamente a MongoDB: {db_name}")
        except Exception as e:
            print(f"[DB] Error conectando a MongoDB: {e}")
            self.client = None

    def upsert_player(self, player_name):
        if not self.client: return
        self.players_col.update_one(
            {"name": player_name},
            {"$set": {"last_seen": datetime.datetime.now()}, "$setOnInsert": {"first_seen": datetime.datetime.now(), "is_friend": True}},
            upsert=True
        )

    def save_hand_observation(self, player_name, player_hand, board, bet_size, pot):
        if not self.client: return
        observation = {
            "player_name": player_name,
            "hand": player_hand,
            "board": board,
            "bet_size": bet_size,
            "pot": pot,
            "timestamp": datetime.datetime.now(),
            "board_stage": self._get_stage(board)
        }
        self.hands_col.insert_one(observation)

    def _get_stage(self, board):
        mapping = {0: "preflop", 3: "flop", 4: "turn", 5: "river"}
        return mapping.get(len(board), "unknown")
