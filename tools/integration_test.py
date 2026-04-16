"""Dragon Link - Integration test (no hardware/API required).

Verifies the complete message flow:
  Device mock -> WebSocket -> Server hub -> (mock AI) -> Response -> Device mock
"""

import asyncio
import json
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from server.protocol import make_emotion, make_text, make_animate, make_heartbeat
from server.dragon_state import ServerDragonState
from server.system_monitor import SystemMonitor
from server.audio_pipeline import AudioPipeline
from server.ai_brain import AIBrain
from server.ws_hub import DragonHub
from server.personality import analyze_personality


def test_protocol():
    """Test protocol message construction."""
    e = make_emotion(80, 60, 75)
    assert e == {"type": "emotion", "mood": 80, "energy": 60, "hunger": 75}

    t = make_text("hello", scroll=True)
    assert t == {"type": "text", "content": "hello", "scroll": True}

    a = make_animate("nod", 3)
    assert a == {"type": "animate", "action": "nod", "duration": 3}

    h = make_heartbeat(90)
    assert h["type"] == "heartbeat" and h["bpm"] == 90

    print("  protocol: PASS")


def test_state_machine():
    """Test server-side dragon state management."""
    s = ServerDragonState()
    assert s.hunger == 80 and s.mood == 60

    s.update_from_device({"battery": 45, "charging": True, "uptime": 100})
    assert s.hunger == 45 and s.charging is True

    s.update_mood_from_ai("very_positive")
    assert s.mood == 75  # 60 + 15

    s.update_mood_from_ai("very_negative")
    assert s.mood == 60  # 75 - 15

    print("  state_machine: PASS")


def test_personality():
    """Test keyword-based personality evolution."""
    assert analyze_personality(["test"] * 5) is None  # too few

    tech_kws = ["代码"] * 15 + ["bug"] * 10 + ["api"] * 5
    assert analyze_personality(tech_kws) == "doctor_hat"

    stress_kws = ["焦虑"] * 15 + ["压力"] * 10 + ["deadline"] * 5
    assert analyze_personality(stress_kws) == "devil_horn"

    creative_kws = ["设计"] * 15 + ["创意"] * 10 + ["灵感"] * 5
    assert analyze_personality(creative_kws) == "crown"

    print("  personality: PASS")


def test_system_monitor():
    """Test system monitor heartbeat."""
    m = SystemMonitor()
    msg = m.get_heartbeat_msg()
    assert msg["type"] == "heartbeat"
    assert 40 <= msg["bpm"] <= 160
    print("  system_monitor: PASS")


async def test_hub_voice_pipeline():
    """Test the voice pipeline flow with mocked AI and audio."""
    mock_ai = MagicMock(spec=AIBrain)
    mock_ai.chat.return_value = {
        "text": "你好呀！我是灵龙！",
        "sentiment": "positive",
        "action": "nod",
        "keywords": ["问候"],
    }

    mock_audio = MagicMock(spec=AudioPipeline)
    mock_audio.speech_to_text = AsyncMock(return_value="你好")
    mock_audio.text_to_speech = AsyncMock(return_value="dGVzdF9hdWRpbw==")

    monitor = SystemMonitor()
    hub = DragonHub(ai_brain=mock_ai, audio=mock_audio, monitor=monitor)

    # Mock WebSocket
    sent_messages = []
    mock_ws = AsyncMock()
    mock_ws.send = AsyncMock(side_effect=lambda m: sent_messages.append(json.loads(m)))

    # Simulate voice message
    voice_msg = {
        "type": "audio",
        "data": "dGVzdA==",  # base64 "test"
        "rate": 8000,
        "ts": 12345,
    }

    await hub._process_voice(voice_msg, mock_ws)

    # Verify the pipeline
    mock_audio.speech_to_text.assert_called_once_with("dGVzdA==", 8000)
    mock_ai.chat.assert_called_once()

    # Check sent messages
    types_sent = [m["type"] for m in sent_messages]
    assert "text" in types_sent, f"Expected 'text' in {types_sent}"
    assert "emotion" in types_sent, f"Expected 'emotion' in {types_sent}"
    assert "animate" in types_sent, f"Expected 'animate' in {types_sent}"
    assert "audio" in types_sent, f"Expected 'audio' in {types_sent}"

    text_msg = next(m for m in sent_messages if m["type"] == "text")
    assert text_msg["content"] == "你好呀！我是灵龙！"

    animate_msg = next(m for m in sent_messages if m["type"] == "animate")
    assert animate_msg["action"] == "nod"

    assert hub.state.mood == 68  # 60 + 8 (positive)

    print("  hub_voice_pipeline: PASS")


async def test_state_heartbeat():
    """Test device state report handling."""
    mock_ai = MagicMock(spec=AIBrain)
    mock_audio = MagicMock(spec=AudioPipeline)
    monitor = SystemMonitor()
    hub = DragonHub(ai_brain=mock_ai, audio=mock_audio, monitor=monitor)

    state_msg = {
        "type": "state",
        "battery": 42,
        "charging": False,
        "uptime": 3600,
    }
    mock_ws = AsyncMock()
    await hub._handle_device_msg(state_msg, mock_ws)

    assert hub.state.hunger == 42
    assert hub.state.charging is False
    assert hub.state.uptime == 3600

    print("  state_heartbeat: PASS")


def main():
    print("=== Dragon Link Integration Tests ===\n")

    test_protocol()
    test_state_machine()
    test_personality()
    test_system_monitor()
    asyncio.run(test_hub_voice_pipeline())
    asyncio.run(test_state_heartbeat())

    print("\n=== ALL INTEGRATION TESTS PASSED ===")


if __name__ == "__main__":
    main()
