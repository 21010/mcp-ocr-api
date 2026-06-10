import pytest
from mcp_ocr.services.rapid import RapidOCRService
from tests.fixtures.images import get_tiny_png_bytes


@pytest.mark.asyncio
async def test_ocr_extraction_success():
    service = RapidOCRService()
    # A blank 1x1 image should not fail, but may return an empty string or no text detected.
    result = await service.extract_text(get_tiny_png_bytes())
    # Should be a string (likely empty since it's just a blank pixel)
    assert isinstance(result, str)
