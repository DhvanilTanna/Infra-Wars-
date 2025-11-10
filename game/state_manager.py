import time
from datetime import datetime

class GameStateManager:
    def __init__(self):
        self.game_state = {
            "mode": None,
            "health": 100,
            "round_timer": 300,
            "red_team_coach": None,
            "blue_team_coach": None,
            "commentary": [],
            "infrastructure": {},
            "vulnerable_code": "",
            "secured_code": "",
            "attack_count": 0,
            "successful_attacks": 0,
            "defense_count": 0,
            "successful_defenses": 0,
            "threat_level": "DEFCON 4",
            "game_start_time": None,
            "last_attack_time": None,
            "infrastructure_nodes": {
                "web-server": {"status": "secure", "type": "server"},
                "database": {"status": "secure", "type": "database"},
                "firewall": {"status": "secure", "type": "security"},
                "load-balancer": {"status": "secure", "type": "network"}
            }
        }

    def start_game(self, mode):
        self.game_state["mode"] = mode
        self.game_state["game_start_time"] = datetime.now()
        self.game_state["health"] = 100
        self.game_state["round_timer"] = 300
        self.game_state["commentary"] = []
        self.game_state["attack_count"] = 0
        self.game_state["successful_attacks"] = 0
        self.game_state["defense_count"] = 0
        self.game_state["successful_defenses"] = 0
        self.game_state["threat_level"] = "DEFCON 4"

        # Reset infrastructure nodes
        for node in self.game_state["infrastructure_nodes"]:
            self.game_state["infrastructure_nodes"][node]["status"] = "secure"

    def get_state(self):
        # Return a serializable copy of the game state
        state_copy = self.game_state.copy()
        if state_copy["game_start_time"]:
            state_copy["game_start_time"] = state_copy["game_start_time"].isoformat()
        if state_copy["last_attack_time"]:
            state_copy["last_attack_time"] = state_copy["last_attack_time"].isoformat()
        return state_copy

    def update_health(self, change):
        old_health = self.game_state["health"]
        self.game_state["health"] += change

        if self.game_state["health"] > 100:
            self.game_state["health"] = 100
        elif self.game_state["health"] < 0:
            self.game_state["health"] = 0

        # Update threat level based on health
        self.update_threat_level()

        # Log significant health changes
        if abs(change) >= 10:
            if change < 0:
                self.add_commentary("SYSTEM", f"System integrity compromised! Health decreased by {abs(change)}%")
            else:
                self.add_commentary("SYSTEM", f"System defenses strengthened! Health increased by {change}%")

    def update_threat_level(self):
        health = self.game_state["health"]
        old_level = self.game_state["threat_level"]

        if health < 30:
            self.game_state["threat_level"] = "DEFCON 1"
        elif health < 50:
            self.game_state["threat_level"] = "DEFCON 2"
        elif health < 80:
            self.game_state["threat_level"] = "DEFCON 3"
        else:
            self.game_state["threat_level"] = "DEFCON 4"

        if old_level != self.game_state["threat_level"]:
            self.add_commentary("SYSTEM", f"Threat level updated: {self.game_state['threat_level']}")

    def record_attack(self, success=False):
        self.game_state["attack_count"] += 1
        self.game_state["last_attack_time"] = datetime.now()

        if success:
            self.game_state["successful_attacks"] += 1
            # Compromise a random infrastructure node
            self.compromise_random_node()

    def record_defense(self, success=False):
        self.game_state["defense_count"] += 1

        if success:
            self.game_state["successful_defenses"] += 1
            # Secure a compromised node
            self.secure_random_node()

    def compromise_random_node(self):
        secure_nodes = [node for node, data in self.game_state["infrastructure_nodes"].items()
                       if data["status"] == "secure"]
        if secure_nodes:
            import random
            node = random.choice(secure_nodes)
            self.game_state["infrastructure_nodes"][node]["status"] = "compromised"
            self.add_commentary("SYSTEM", f"Infrastructure node '{node}' has been compromised!")

    def secure_random_node(self):
        compromised_nodes = [node for node, data in self.game_state["infrastructure_nodes"].items()
                           if data["status"] == "compromised"]
        if compromised_nodes:
            import random
            node = random.choice(compromised_nodes)
            self.game_state["infrastructure_nodes"][node]["status"] = "secure"
            self.add_commentary("SYSTEM", f"Infrastructure node '{node}' has been secured!")

    def add_commentary(self, source, text):
        self.game_state["commentary"].append(f"[{source}]: {text}")

        # Keep only last 50 messages to prevent memory issues
        if len(self.game_state["commentary"]) > 50:
            self.game_state["commentary"] = self.game_state["commentary"][-50:]

    def get_game_stats(self):
        """Return game statistics for UI display"""
        total_attacks = max(self.game_state["attack_count"], 1)
        total_defenses = max(self.game_state["defense_count"], 1)

        return {
            "red_attacks": self.game_state["attack_count"],
            "red_success_rate": round((self.game_state["successful_attacks"] / total_attacks) * 100),
            "blue_blocks": self.game_state["defense_count"],
            "blue_defense_rate": round((self.game_state["successful_defenses"] / total_defenses) * 100),
            "threat_level": self.game_state["threat_level"],
            "uptime": self.get_uptime()
        }

    def get_uptime(self):
        if self.game_state["game_start_time"]:
            delta = datetime.now() - self.game_state["game_start_time"]
            return str(delta).split('.')[0]  # Remove microseconds
        return "00:00:00"
