import asyncio
import random
import re

from app.processing.base import TextProcessor


class MockTextProcessor(TextProcessor):

    def __init__(self, min_delay: float = 1.0, max_delay: float = 3.0):
        self.min_delay = min_delay
        self.max_delay = max_delay

    async def process(self, text: str) -> dict[str, int]:

        delay = random.uniform(self.min_delay, self.max_delay)
        await asyncio.sleep(delay)

        words = re.findall(r"\b\w+\b", text.lower())
        word_count = len(words)
        unique_words = len(set(words))

        return {
            "word_count": word_count,
            "unique_words": unique_words,
            "avg_word_length": round(sum(len(w) for w in words) / word_count, 2)
            if word_count
            else 0,
        }
