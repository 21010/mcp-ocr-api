import base64

# A 1x1 white PNG image
TINY_PNG_B64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+ip1sAAAAASUVORK5CYII="


def get_tiny_png_bytes() -> bytes:
    return base64.b64decode(TINY_PNG_B64)
