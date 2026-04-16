"""Dragon Link - WebSocket server hub.

Voice Input Mode:
  Device audio -> STT -> pynput types text into Mac's focused window
  Device BtnB  -> pynput presses Enter
"""

import asyncio
import json
import logging

import websockets
from pynput.keyboard import Controller as KBController, Key

from .protocol import MSG_AUDIO, MSG_STATE, MSG_BUTTON, make_text
from .dragon_state import ServerDragonState
from .audio_pipeline import AudioPipeline
from .system_monitor import SystemMonitor

logger = logging.getLogger("dragon-link")

keyboard = KBController()


class DragonHub:
    def __init__(self, audio: AudioPipeline, monitor: SystemMonitor):
        self.audio = audio
        self.monitor = monitor
        self.state = ServerDragonState()
        self._device_ws = None

    async def handler(self, websocket, path=None):
        logger.info("Device connected: %s", websocket.remote_address)
        self._device_ws = websocket
        self.state.connected = True
        self._pending_audio_header = None

        try:
            await websocket.send(json.dumps(self.state.to_emotion_msg()))
            logger.info("Sent initial emotion, waiting for messages...")

            async for raw in websocket:
                if isinstance(raw, bytes):
                    await self._handle_binary(raw, websocket)
                    continue
                try:
                    msg = json.loads(raw)
                    logger.info("Recv: %s", msg.get("type", "?"))
                except json.JSONDecodeError:
                    continue
                try:
                    await self._handle(msg, websocket)
                except Exception as e:
                    logger.exception("Error handling message: %s", e)

        except websockets.ConnectionClosed as e:
            logger.info("Device disconnected: %s", e)
        except Exception as e:
            logger.exception("Handler error: %s", e)
        finally:
            self.state.connected = False
            self._device_ws = None
            self._pending_audio_header = None

    async def _handle(self, msg, ws):
        mtype = msg.get("type", "")

        if mtype == "audio_header":
            self._pending_audio_header = msg
            logger.info("Audio header: rate=%s size=%s", msg.get("rate"), msg.get("size"))

        elif mtype == MSG_AUDIO:
            await self._voice_to_text_b64(msg, ws)

        elif mtype == MSG_BUTTON:
            btn_id = msg.get("id", "")
            if btn_id == "B":
                await self._press_enter(ws)

        elif mtype == MSG_STATE:
            self.state.update_from_device(msg)
            self._notify_desktop("state", self.state)

        elif mtype == "debug":
            logger.info("[DEVICE DBG] %s", msg.get("msg", ""))

    async def _handle_binary(self, data, ws):
        """Handle binary WebSocket frame (raw PCM audio)."""
        header = self._pending_audio_header
        self._pending_audio_header = None
        sample_rate = header.get("rate", 8000) if header else 8000
        logger.info("Binary PCM: %d bytes, rate=%d", len(data), sample_rate)
        await self._do_stt_and_type(data, sample_rate, ws, is_binary=True)

    async def _voice_to_text_b64(self, msg, ws):
        """Fallback: handle old base64-encoded audio messages."""
        b64_audio = msg.get("data", "")
        sample_rate = msg.get("rate", 8000)
        if not b64_audio:
            return
        import base64
        pcm_data = base64.b64decode(b64_audio)
        await self._do_stt_and_type(pcm_data, sample_rate, ws, is_binary=True)

    async def _do_stt_and_type(self, pcm_data, sample_rate, ws, is_binary=False):
        """Run STT on PCM data and type result into Mac's focused window."""
        logger.info("STT processing %d bytes...", len(pcm_data))

        text = await self.audio.speech_to_text_binary(pcm_data, sample_rate)

        if not text or text.strip() == "":
            logger.info("STT: empty result")
            await ws.send(json.dumps(make_text("没听清...")))
            return

        logger.info("STT result: %s", text)

        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, keyboard.type, text)
        logger.info("Typed into focused window: %s", text)

        display_text = text[:18] + ".." if len(text) > 20 else text
        await ws.send(json.dumps(make_text(display_text)))

    async def _press_enter(self, ws):
        """Simulate Enter key press on Mac."""
        loop = asyncio.get_event_loop()
        def _do_enter():
            keyboard.press(Key.enter)
            keyboard.release(Key.enter)
        await loop.run_in_executor(None, _do_enter)
        logger.info("Pressed Enter")
        await ws.send(json.dumps(make_text("sent!")))

    async def heartbeat_loop(self):
        while True:
            if self._device_ws and self.state.connected:
                bpm_msg = self.monitor.get_heartbeat_msg()
                self.state.heartbeat_bpm = bpm_msg["bpm"]
                try:
                    await self._device_ws.send(json.dumps(bpm_msg))
                except Exception:
                    pass
            await asyncio.sleep(5)

    def register_desktop_callback(self, callback):
        self._desktop_callback = callback

    def _notify_desktop(self, event_type, data):
        cb = getattr(self, '_desktop_callback', None)
        if cb:
            try:
                cb(event_type, data)
            except Exception:
                pass

    async def send_to_device(self, msg):
        if self._device_ws and self.state.connected:
            try:
                await self._device_ws.send(json.dumps(msg))
            except Exception:
                pass
