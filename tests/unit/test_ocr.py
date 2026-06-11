import pytest
from mcp_ocr.services.rapid import RapidOCRService
from tests.fixtures.images import get_tiny_png_bytes


@pytest.mark.asyncio
async def test_ocr_extraction_success():
    service = RapidOCRService()
    result = await service.extract_text(get_tiny_png_bytes())
    assert isinstance(result, str)
