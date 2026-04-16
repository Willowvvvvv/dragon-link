"""Dragon Link - Main firmware loop v2.5

A 键点击切换：点一下开始录音，再点一下停止并发送。10秒自动停止。
B 键点击：发送回车。
"""

import time
import json
import gc
import network

try:
    import M5
    from M5 import BtnA, BtnB, Power
    _HAS_M5 = True
except ImportError:
    _HAS_M5 = False

if not hasattr(time, 'ticks_ms'):
    time.ticks_ms = lambda: int(time.time() * 1000)
    time.ticks_add = lambda t, d: t + d
    time.ticks_diff = lambda a, b: a - b

from config import WS_URL
from dragon_core import DragonState, THINKING, HAPPY
from dragon_renderer import DragonRenderer
from ws_client import WebSocketClient
from voice_recorder import VoiceRecorder

MAX_REC_MS = 30000


class Vitality:
    def __init__(self):
        self.battery = 100
        self.charging = False
        self.fatigue = 0.0

    def on_interact(self):
        self.fatigue = min(1.0, self.fatigue + 0.05)

    def update(self):
        if _HAS_M5:
            try:
                self.battery = Power.getBatteryLevel()
                self.charging = Power.isCharging()
            except Exception:
                pass
        self.fatigue = max(0.0, self.fatigue - 0.001)

    @property
    def value(self):
        return int(self.battery * (1.0 - self.fatigue))


def _stop_and_send(recorder, renderer, dragon, vitality, ws):
    """停止录音并发送音频。"""
    renderer.set_recording(False)
    renderer.set_text("processing...")
    dragon.update()
    renderer.render(dragon)

    pcm_data = None
    try:
        pcm_data = recorder.stop()
    except Exception as e:
        renderer.set_text("err:" + str(e)[:14])
        return

    if pcm_data:
        vitality.on_interact()
        sz = len(pcm_data)
        renderer.set_text("send:" + str(sz // 1000) + "KB")
        gc.collect()
        if ws.connected:
            try:
                # Send header first, then raw binary PCM
                ws.send_json({"type": "audio_header", "rate": 16000, "size": sz})
                ws.send_binary(pcm_data)
                renderer.set_text("sent! waiting..")
                dragon.override_state(THINKING, 10000)
            except Exception as e:
                renderer.set_text("ws:" + str(e)[:14])
        else:
            renderer.set_text("offline")
    else:
        renderer.set_text("err:" + recorder.last_error)
        dragon.override_state(HAPPY, 500)


def main():
    gc.collect()
    dragon = DragonState()
    renderer = DragonRenderer()
    recorder = VoiceRecorder()
    vitality = Vitality()

    ws = WebSocketClient(WS_URL)
    ws_retry_at = 0

    btn_a_was = False
    btn_b_was = False
    last_state_report = time.ticks_ms()
    startup = time.ticks_ms()

    wlan = network.WLAN(network.STA_IF)
    renderer.set_text("starting...")

    while True:
        now = time.ticks_ms()

        if _HAS_M5:
            M5.update()

        vitality.update()
        renderer.set_vitality(vitality.value, vitality.battery, vitality.charging)

        # -- WebSocket reconnect --
        if not ws.connected and time.ticks_diff(now, ws_retry_at) >= 0:
            if wlan.isconnected():
                try:
                    ws.connect()
                    renderer.set_text("connected!")
                except Exception:
                    renderer.set_text("WS fail")
                    ws_retry_at = time.ticks_add(now, 5000)
            else:
                ws_retry_at = time.ticks_add(now, 10000)

        # -- Button A: 点击切换录音 --
        if _HAS_M5:
            a_now = BtnA.wasClicked()

            if a_now:
                if not recorder.is_recording:
                    renderer.set_text("REC...")
                    renderer.set_recording(True)
                    dragon.override_state(THINKING, 30000)
                    try:
                        recorder.start()
                    except Exception as e:
                        renderer.set_text("mic err")
                else:
                    _stop_and_send(recorder, renderer, dragon, vitality, ws)

            # Auto-stop at max duration
            if recorder.is_recording and recorder.duration_ms > MAX_REC_MS:
                _stop_and_send(recorder, renderer, dragon, vitality, ws)

            # -- Button B: send Enter --
            if BtnB.wasClicked():
                if ws.connected:
                    try:
                        ws.send_json({
                            "type": "button",
                            "id": "B",
                            "action": "press",
                        })
                        renderer.set_text("Enter!")
                    except Exception:
                        pass

        # -- Periodic state report --
        if time.ticks_diff(now, last_state_report) > 30000:
            last_state_report = now
            if ws.connected:
                try:
                    ws.send_json({
                        "type": "state",
                        "battery": vitality.battery,
                        "charging": vitality.charging,
                        "vitality": vitality.value,
                        "uptime": time.ticks_diff(now, startup) // 1000,
                    })
                except Exception:
                    pass

        # -- Receive server messages --
        if ws.connected:
            try:
                msg = ws.recv_json(timeout_ms=0)
                if msg:
                    _handle_msg(msg, dragon, renderer)
            except Exception:
                pass

        # -- Render --
        try:
            dragon.update()
            renderer.render(dragon)
        except Exception:
            pass

        time.sleep_ms(80)


def _handle_msg(msg, dragon, renderer):
    t = msg.get("type", "")
    if t == "emotion":
        dragon.set_mood(msg.get("mood", dragon.mood))
    elif t == "heartbeat":
        dragon.set_heartbeat(msg.get("bpm", 60))
    elif t == "text":
        renderer.set_text(msg.get("content", ""))
        dragon.override_state(HAPPY, 2000)
    elif t == "evolve":
        dragon.set_accessory(msg.get("accessory"))


main()
