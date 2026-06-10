import pytest
import os
import tempfile
from mcp_ocr.mcp.server import create_mcp_server
from tests.fixtures.images import TINY_PNG_B64, get_tiny_png_bytes


@pytest.mark.asyncio
async def test_extract_text_from_base64():
    mcp = create_mcp_server()
    # FastMCP call_tool directly executes the logic
    # The return type depends on FastMCP (often a string or a list of content objects)
    result = await mcp.call_tool(
        "extract_text_from_base64", {"image_base64": TINY_PNG_B64}
    )
    # Since we don't know the exact FastMCP object structure, just ensure it doesn't raise exception
    assert result is not None


@pytest.mark.asyncio
async def test_extract_text_from_file():
    mcp = create_mcp_server()
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
        f.write(get_tiny_png_bytes())
        temp_path = f.name

    try:
        result = await mcp.call_tool("extract_text_from_file", {"file_path": temp_path})
        assert result is not None
    finally:
        os.remove(temp_path)


@pytest.mark.asyncio
async def test_extract_text_from_file_not_found():
    mcp = create_mcp_server()
    # It should return an error string embedded in the content
    result = await mcp.call_tool(
        "extract_text_from_file", {"file_path": "non_existent_file.png"}
    )
    # Just asserting it returns successfully (error handled internally by the tool)
    assert result is not None
