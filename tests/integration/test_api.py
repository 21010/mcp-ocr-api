from fastapi.testclient import TestClient
from mcp_ocr.main import app
from tests.fixtures.images import get_tiny_png_bytes

client = TestClient(app)


def test_health_check():
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok", "ready": True}


def test_ocr_file_too_large():
    with TestClient(app) as client:
        # Create a mock 11MB file to trigger the limit
        large_content = b"0" * (11 * 1024 * 1024)
        files = {"file": ("test.png", large_content, "image/png")}
        response = client.post("/api/v1/ocr", files=files)
        assert response.status_code == 400
        assert "File too large" in response.json()["detail"]


def test_ocr_success():
    with TestClient(app) as client:
        files = {"file": ("test.png", get_tiny_png_bytes(), "image/png")}
        response = client.post("/api/v1/ocr", files=files)
        assert response.status_code == 200
        # The OCR might return empty text for a 1x1 image, but should return a valid response structure
        data = response.json()
        assert "text" in data
        assert isinstance(data["text"], str)
