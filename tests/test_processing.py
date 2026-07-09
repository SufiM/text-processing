import pytest

from app.processing.text_processor import MockTextProcessor


@pytest.mark.asyncio
async def test_processor_word_count():
    processor = MockTextProcessor(min_delay=0, max_delay=0)
    result = await processor.process("hello world hello")
    assert result["word_count"] == 3
    assert result["unique_words"] == 2


@pytest.mark.asyncio
async def test_processor_empty_text():
    processor = MockTextProcessor(min_delay=0, max_delay=0)
    result = await processor.process("")
    assert result["word_count"] == 0
    assert result["unique_words"] == 0
