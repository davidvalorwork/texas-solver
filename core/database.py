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

    def save_snapshot(self, hand_id, board, players, bets):
        if not self.client: return
        snapshot = {
            "hand_id": hand_id,
            "timestamp": datetime.datetime.now(),
            "board": board,
            "stage": self._get_stage(board),
            "players": players,
            "bets": bets
        }
        self.db["table_snapshots"].insert_one(snapshot)

    def _get_stage(self, board):
        mapping = {0: "preflop", 3: "flop", 4: "turn", 5: "river"}
        return mapping.get(len(board), "unknown")

    def get_player_metrics(self, player_name):
        if not self.client: return {"vpip": 0.0, "pfr": 0.0, "af": 0.0, "hands": 0}
        
        snaps = list(self.db["table_snapshots"].find({}, {"_id": 0}).sort("timestamp", 1))
        hands = {}
        for s in snaps:
            hid = s.get("hand_id")
            if not hid: continue
            if hid not in hands: hands[hid] = []
            hands[hid].append(s)
            
        total_hands = 0
        vpip_hands = 0
        pfr_hands = 0
        calls_postflop = 0
        raises_postflop = 0
        
        def parse_bet(bstr):
            if not bstr: return 0.0
            import re
            m = re.search(r'[\d\.]+', str(bstr))
            return float(m.group()) if m else 0.0

        for hid, h_snaps in hands.items():
            preflop_snaps = [s for s in h_snaps if s["stage"] == "preflop"]
            if not preflop_snaps: continue
            
            player_seat = None
            for p in preflop_snaps[0].get("players", []):
                if p.get("name") == player_name:
                    player_seat = p.get("seat")
                    break
                    
            if not player_seat: continue
            total_hands += 1
            
            last_bet = 0.0
            did_vpip = False
            did_pfr = False
            
            for s in h_snaps:
                bets = s.get("bets", {})
                current_bet = parse_bet(bets.get(str(player_seat), "0"))
                max_bet_all = max([parse_bet(v) for v in bets.values()] + [0])
                
                # Se reinician las apuestas en cada nueva calle (stage)
                if current_bet == 0 and last_bet > 0:
                    last_bet = 0.0
                    
                if current_bet > last_bet:
                    if s["stage"] == "preflop":
                        did_vpip = True
                        # PFR aproximado: si su subida iguala a la máxima de la mesa
                        if current_bet == max_bet_all and current_bet > 0:
                            did_pfr = True
                    else:
                        # Postflop AF
                        if current_bet == max_bet_all:
                            raises_postflop += 1
                        else:
                            calls_postflop += 1
                    last_bet = current_bet
                    
            if did_vpip: vpip_hands += 1
            if did_pfr: pfr_hands += 1
            
        vpip = (vpip_hands / total_hands * 100) if total_hands > 0 else 0
        pfr = (pfr_hands / total_hands * 100) if total_hands > 0 else 0
        total_postflop_actions = raises_postflop + calls_postflop
        af = round((raises_postflop / total_postflop_actions) * 10, 1) if total_postflop_actions > 0 else 0.0
        
        return {
            "vpip": round(vpip, 1),
            "pfr": round(pfr, 1),
            "af": af,
            "hands": total_hands
        }
