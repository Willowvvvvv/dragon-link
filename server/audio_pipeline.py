"""Dragon Link - Audio pipeline: faster-whisper STT optimized for Chinese.

Uses faster-whisper 'small' model with tuned parameters for accurate
Chinese speech recognition from M5StickC Plus2 microphone input.
"""

import asyncio
import base64
import io
import struct
import tempfile
import logging

logger = logging.getLogger("dragon-link")


class AudioPipeline:
    def __init__(self, whisper_model: str = "small"):
        self._whisper = None
        self._model_name = whisper_model
        self._load_model()

    def _load_model(self):
        from faster_whisper import WhisperModel
        logger.info("Loading whisper model '%s' ...", self._model_name)
        self._whisper = WhisperModel(
            self._model_name, device="cpu", compute_type="int8"
        )
        logger.info("Whisper model loaded.")

    @staticmethod
    def pcm_to_wav_bytes(pcm_data: bytes, sample_rate: int = 16000) -> bytes:
        num_samples = len(pcm_data) // 2
        buf = io.BytesIO()
        buf.write(b"RIFF")
        data_size = num_samples * 2
        buf.write(struct.pack("<I", 36 + data_size))
        buf.write(b"WAVE")
        buf.write(b"fmt ")
        buf.write(struct.pack("<IHHIIHH", 16, 1, 1, sample_rate, sample_rate * 2, 2, 16))
        buf.write(b"data")
        buf.write(struct.pack("<I", data_size))
        buf.write(pcm_data)
        return buf.getvalue()

    async def speech_to_text(self, b64_pcm: str, sample_rate: int = 16000) -> str:
        pcm_data = base64.b64decode(b64_pcm)
        return await self.speech_to_text_binary(pcm_data, sample_rate)

    async def speech_to_text_binary(self, pcm_data: bytes, sample_rate: int = 16000) -> str:
        wav_bytes = self.pcm_to_wav_bytes(pcm_data, sample_rate)

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=True) as f:
            f.write(wav_bytes)
            f.flush()

            loop = asyncio.get_event_loop()
            try:
                text = await asyncio.wait_for(
                    loop.run_in_executor(None, self._transcribe, f.name),
                    timeout=30,
                )
            except asyncio.TimeoutError:
                logger.warning("STT timeout")
                text = ""
        return text

    def _transcribe(self, wav_path: str) -> str:
        segments, info = self._whisper.transcribe(
            wav_path,
            language="zh",
            initial_prompt="以下是简体中文的句子。",
            beam_size=8,
            vad_filter=True,
            vad_parameters=dict(
                min_silence_duration_ms=300,
                speech_pad_ms=200,
            ),
            condition_on_previous_text=False,
        )
        texts = []
        for seg in segments:
            t = seg.text.strip()
            if t:
                texts.append(t)
        return "".join(texts)
