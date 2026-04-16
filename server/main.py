"""Dragon Link - Server entry point.

Starts the WebSocket server, system monitor, and personality analyzer.
"""

import asyncio
import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
import websockets

from .ws_hub import DragonHub
from .audio_pipeline import AudioPipeline
from .system_monitor import SystemMonitor
from .personality import analyze_personality

# Load .env from project root
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(name)s %(levelname)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("dragon-link")


async def personality_loop(hub: DragonHub):
    """Periodically analyze conversation keywords and update dragon accessory."""
    while True:
        await asyncio.sleep(300)  # every 5 minutes
        acc = analyze_personality(hub.state.conversation_keywords)
        if acc and acc != hub.state.accessory:
            hub.state.accessory = acc
            logger.info("Dragon evolved: %s", acc)
            await hub.send_to_device({"type": "evolve", "accessory": acc})
            hub.state.save()


async def run_server():
    host = os.getenv("WS_HOST", "0.0.0.0")
    port = int(os.getenv("WS_PORT", "9527"))

    audio = AudioPipeline(whisper_model="small")
    monitor = SystemMonitor()
    hub = DragonHub(audio=audio, monitor=monitor)

    logger.info("Dragon Link server starting on ws://%s:%d", host, port)

    async with websockets.serve(
        hub.handler, host, port,
        ping_interval=None,
        ping_timeout=None,
        max_size=2**21,
    ):
        await asyncio.gather(
            monitor.run(),
            hub.heartbeat_loop(),
            personality_loop(hub),
            asyncio.Future(),
        )


def main():
    print(r"""
     ____                              _     _       _
    |  _ \ _ __ __ _  __ _  ___  _ __ | |   (_)_ __ | | __
    | | | | '__/ _` |/ _` |/ _ \| '_ \| |   | | '_ \| |/ /
    | |_| | | | (_| | (_| | (_) | | | | |___| | | | |   <
    |____/|_|  \__,_|\__, |\___/|_| |_|_____|_|_| |_|_|\_\
                     |___/
              灵 龙 链 路  v0.1.0
    """)

    desktop_mode = "--no-gui" not in sys.argv

    if desktop_mode:
        try:
            from PySide6.QtWidgets import QApplication
            from PySide6.QtCore import QTimer
            import qasync

            qt_app = QApplication(sys.argv)
            loop = qasync.QEventLoop(qt_app)
            asyncio.set_event_loop(loop)

            with loop:
                loop.run_until_complete(_start_with_desktop(loop))
                loop.run_forever()
        except ImportError:
            logger.info("PySide6/qasync not available, running server-only mode")
            asyncio.run(run_server())
    else:
        asyncio.run(run_server())


async def _start_with_desktop(loop):
    """Start server and desktop pet together."""
    from .desktop_pet.app import create_desktop_pet

    host = os.getenv("WS_HOST", "0.0.0.0")
    port = int(os.getenv("WS_PORT", "9527"))

    audio = AudioPipeline(whisper_model="small")
    monitor = SystemMonitor()
    hub = DragonHub(audio=audio, monitor=monitor)

    window, tray, bridge = create_desktop_pet(hub)
    window.show()

    logger.info("Dragon Link server + desktop pet starting on ws://%s:%d", host, port)

    async with websockets.serve(
        hub.handler, host, port,
        ping_interval=None,
        ping_timeout=None,
        max_size=2**21,
    ):
        await asyncio.gather(
            monitor.run(),
            hub.heartbeat_loop(),
            personality_loop(hub),
            asyncio.Future(),
        )


if __name__ == "__main__":
    main()
