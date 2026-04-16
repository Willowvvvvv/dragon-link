"""Dragon Link - Server-side dragon state management with JSON persistence."""

import json
import time
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
STATE_FILE = DATA_DIR / "state.json"


class ServerDragonState:
    """Mirrors the device-side dragon state, enriched with server-computed fields."""

    def __init__(self):
        self.hunger = 80
        self.energy = 100
        self.mood = 60
        self.accessory = None
        self.heartbeat_bpm = 60
        self.charging = False
        self.battery = 80
        self.uptime = 0
        self.connected = False
        self.last_interaction = time.time()
        self.conversation_keywords = []
        self._load()

    def _load(self):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        if STATE_FILE.exists():
            try:
                data = json.loads(STATE_FILE.read_text())
                self.mood = data.get("mood", self.mood)
                self.energy = data.get("energy", self.energy)
                self.accessory = data.get("accessory", self.accessory)
                self.conversation_keywords = data.get("keywords", [])
            except (json.JSONDecodeError, OSError):
                pass

    def save(self):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        STATE_FILE.write_text(json.dumps({
            "mood": self.mood,
            "energy": self.energy,
            "accessory": self.accessory,
            "keywords": self.conversation_keywords[-200:],
        }, indent=2))

    def update_from_device(self, msg: dict):
        """Process a state heartbeat from the device."""
        self.battery = msg.get("battery", self.battery)
        self.hunger = self.battery
        self.charging = msg.get("charging", self.charging)
        self.uptime = msg.get("uptime", self.uptime)

    def update_mood_from_ai(self, sentiment: str):
        """Adjust mood based on AI sentiment analysis."""
        adjustments = {
            "very_positive": 15, "positive": 8, "neutral": 0,
            "negative": -8, "very_negative": -15,
        }
        delta = adjustments.get(sentiment, 0)
        self.mood = max(0, min(100, self.mood + delta))

    def add_keywords(self, words):
        self.conversation_keywords.extend(words)
        if len(self.conversation_keywords) > 500:
            self.conversation_keywords = self.conversation_keywords[-200:]

    def to_emotion_msg(self) -> dict:
        return {
            "type": "emotion",
            "mood": int(self.mood),
            "energy": int(self.energy),
            "hunger": int(self.hunger),
        }
