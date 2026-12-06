"""Exact, whole-utterance frames for bounded simulated situations (version 1)."""
import json
from pathlib import Path
from functools import lru_cache

POLICY = 'sim-ja-action-frame/1'
SLOTS = json.loads(Path(__file__).with_name('soul_context_ja_v1.json').read_text(encoding='utf-8'))

@lru_cache(maxsize=512)
def frame(text):
    """A single unambiguous complete parse, or None. Never normalize unknown prose."""
    if not isinstance(text, str) or len(text) > 256:
        return None
    text = text.removesuffix('。')
    states = {(0, ())}
    for slot in SLOTS:
        states = {(pos + len(surface), path + (key,))
                  for pos, path in states for key, alternatives in slot.items()
                  for surface in alternatives if text.startswith(surface, pos)}
        if not states:
            return None
    found = {path for pos, path in states if pos == len(text)}
    return next(iter(found)) if len(found) == 1 else None
