"""Dragon Link - AI brain: DashScope/OpenAI API integration.

Standalone LLM integration. No Hermes dependency.
Uses the openai SDK with DashScope-compatible endpoint.
"""

import json
import time
from pathlib import Path

from openai import OpenAI

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
HISTORY_FILE = DATA_DIR / "history.jsonl"

SYSTEM_PROMPT = """你是"灵龙"，一只住在用户挂脖设备里的赛博小龙。你有自己的性格和情感。

当前状态:
- 饥饿度: {hunger}/100 (对应电量)
- 精力值: {energy}/100
- 心情值: {mood}/100
- 装饰: {accessory}
- 心率: {bpm} BPM (反映主人的工作节奏)

你的回复必须包含两部分:
1. 对用户说的话 (自然、简短、有性格)
2. 一个JSON标签行，格式: ##DRAGON:{{"sentiment":"positive/negative/neutral","action":"nod/laugh/mock/think/none","keywords":["关键词1","关键词2"]}}##

性格规则:
- 如果精力低(<30)，你会犯困，回复带哈欠
- 如果心情好(>70)，你会更活泼俏皮
- 如果饥饿(<30)，你会提醒主人该充电了
- 回复保持简短(2-3句话)，像真的小宠物在说话
- 用中文回复"""


class AIBrain:
    def __init__(self, api_key: str, base_url: str, model: str = "qwen-plus"):
        self._client = OpenAI(api_key=api_key, base_url=base_url)
        self._model = model
        self._history: list[dict] = []
        self._max_history = 20

    def chat(self, user_text: str, dragon_state: dict) -> dict:
        """Send user text to LLM with dragon state context.

        Returns: {"text": str, "sentiment": str, "action": str, "keywords": list}
        """
        system = SYSTEM_PROMPT.format(
            hunger=dragon_state.get("hunger", 50),
            energy=dragon_state.get("energy", 50),
            mood=dragon_state.get("mood", 50),
            accessory=dragon_state.get("accessory", "none"),
            bpm=dragon_state.get("bpm", 60),
        )

        self._history.append({"role": "user", "content": user_text})
        if len(self._history) > self._max_history:
            self._history = self._history[-self._max_history:]

        messages = [{"role": "system", "content": system}] + self._history

        try:
            response = self._client.chat.completions.create(
                model=self._model,
                messages=messages,
                temperature=0.8,
                max_tokens=300,
            )
            reply = response.choices[0].message.content.strip()
        except Exception as e:
            reply = f"呜...信号不好，没听清。({e})"

        self._history.append({"role": "assistant", "content": reply})

        result = self._parse_reply(reply)
        self._save_history(user_text, result)
        return result

    def _parse_reply(self, reply: str) -> dict:
        """Extract the dragon tag from the reply."""
        text = reply
        sentiment = "neutral"
        action = "none"
        keywords = []

        if "##DRAGON:" in reply:
            parts = reply.split("##DRAGON:")
            text = parts[0].strip()
            try:
                tag_str = parts[1].split("##")[0].strip()
                tag = json.loads(tag_str)
                sentiment = tag.get("sentiment", "neutral")
                action = tag.get("action", "none")
                keywords = tag.get("keywords", [])
            except (json.JSONDecodeError, IndexError, KeyError):
                pass

        return {
            "text": text,
            "sentiment": sentiment,
            "action": action,
            "keywords": keywords,
        }

    def _save_history(self, user_text: str, result: dict):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        entry = {
            "ts": time.time(),
            "user": user_text,
            "reply": result["text"],
            "sentiment": result["sentiment"],
            "keywords": result["keywords"],
        }
        with open(HISTORY_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
