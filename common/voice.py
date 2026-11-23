"""manim-voiceover SpeechService for Microsoft Edge's neural voices (pip package edge-tts).

Free and needs no API key, but it sends the narration text to Microsoft's TTS service.
It returns word timings, so `<bookmark mark="X"/>` and `self.wait_until_bookmark("X")` work.
"""
import asyncio
import random
import re
import time
from pathlib import Path

import edge_tts
from manim_voiceover.helper import remove_bookmarks
from manim_voiceover.services.base import SpeechService, initialize_speech_service, path_to_string


class EdgeTTSService(SpeechService):
    def __init__(self, voice="en-US-AvaMultilingualNeural", rate="+0%", **kwargs):
        initialize_speech_service(self, kwargs)
        self.voice = voice
        self.rate = rate

    def generate_from_text(self, text, cache_dir=None, path=None, **kwargs):
        cache_dir = cache_dir or self.cache_dir
        input_text = remove_bookmarks(text)
        input_data = {"input_text": input_text, "service": "edge-tts",
                      "voice": self.voice, "rate": self.rate}
        cached = self.get_cached_result(input_data, cache_dir)
        if cached is not None:
            # The cache key ignores bookmarks (same words, same audio), so take the bookmarks
            # from the current text, not from whichever text produced the cached audio.
            cached["input_text"] = text
            return cached

        audio_path = path_to_string(path) if path else self.get_audio_basename(input_data) + ".mp3"
        # Microsoft's service sometimes times out, or (when throttling) ends the stream early
        # without an error, leaving audio that stops mid-narration. Check the result covers the
        # whole text, and back off exponentially (with jitter) between attempts.
        delays = [5, 15, 45, 120, 240]
        for attempt in range(len(delays) + 1):
            try:
                words = asyncio.run(asyncio.wait_for(
                    self._synthesize(input_text, Path(cache_dir) / audio_path), timeout=120))
                if covers_text(input_text, words):
                    break
                problem = f"truncated audio (stopped early, {len(words)} words)"
            except (asyncio.TimeoutError, OSError, edge_tts.exceptions.EdgeTTSException) as exc:
                problem = repr(exc)
            if attempt == len(delays):
                raise RuntimeError(f"edge-tts failed after {attempt + 1} attempts: {problem}")
            wait = delays[attempt] * random.uniform(0.8, 1.2)
            print(f"edge-tts: {problem}; retrying in {wait:.0f} s")
            time.sleep(wait)
        return {
            "input_text": text,
            "input_data": input_data,
            "original_audio": audio_path,
            "word_boundaries": _word_boundaries(input_text, words),
        }

    async def _synthesize(self, text, out_path):
        communicate = edge_tts.Communicate(text, self.voice, rate=self.rate, boundary="WordBoundary")
        words = []
        with open(out_path, "wb") as f:
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    f.write(chunk["data"])
                elif chunk["type"] == "WordBoundary":
                    words.append(chunk)
        return words


def _tokens(text):
    return re.findall(r"[A-Za-z0-9]+", text)


def covers_text(text, words):
    """True if the synthesized word events reach (nearly) the end of the text.

    Measured by character position, not word counts (tokenizers disagree on "That's", "w-one")."""
    bounds = _word_boundaries(text, words)
    if not bounds:
        return False
    reached = bounds[-1]["text_offset"] + bounds[-1]["word_length"]
    return reached >= 0.9 * len(text.rstrip(" .!?\"'"))


def _word_boundaries(text, words):
    """Map edge-tts word events (offsets in 100 ns ticks) to character offsets in `text`."""
    boundaries, cursor = [], 0
    for w in words:
        found = text.find(w["text"], cursor)
        if found < 0:
            continue
        cursor = found + len(w["text"])
        boundaries.append({
            "audio_offset": int(w["offset"]),
            "duration_milliseconds": int(w["duration"] / 10_000),
            "text_offset": found,
            "word_length": len(w["text"]),
            "text": w["text"],
            "boundary_type": "Word",
        })
    return boundaries
