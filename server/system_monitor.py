"""Dragon Link - System monitor: CPU load / keyboard activity -> heartbeat BPM."""

import asyncio
import psutil


class SystemMonitor:
    """Monitors system activity and converts it to a dragon heartbeat BPM."""

    def __init__(self):
        self.cpu_percent = 0.0
        self.bpm = 60
        self._running = False

    async def run(self):
        self._running = True
        while self._running:
            self.cpu_percent = psutil.cpu_percent(interval=None)
            self.bpm = int(40 + self.cpu_percent * 1.2)
            self.bpm = max(40, min(160, self.bpm))
            await asyncio.sleep(2)

    def stop(self):
        self._running = False

    def get_heartbeat_msg(self) -> dict:
        return {
            "type": "heartbeat",
            "bpm": self.bpm,
            "intensity": min(1.0, self.bpm / 160.0),
        }
