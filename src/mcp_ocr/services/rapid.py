import asyncio
from rapidocr_onnxruntime import RapidOCR
from .base import BaseOCRService

import logging
import time

logger = logging.getLogger("mcp_ocr")
logger.setLevel(logging.INFO)
if not logger.handlers:
    ch = logging.StreamHandler()
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    ch.setFormatter(formatter)
    logger.addHandler(ch)


class RapidOCRService(BaseOCRService):
    """Implementation of OCRService using RapidOCR (ONNX)."""

    def __init__(self):
        # Limit inter/intra op threads for ONNX runtime specifically for edge CPUs
        self.ocr = RapidOCR(intra_op_num_threads=2, inter_op_num_threads=1)
        self._semaphore = asyncio.Semaphore(1)
        logger.info("RapidOCR models loaded into memory.")

    def _process_image(self, image_data: bytes) -> str:
        """Synchronous method to process the image bytes."""
        start_time = time.perf_counter()
        result, _ = self.ocr(image_data)
        elapsed = time.perf_counter() - start_time

        kb_size = len(image_data) / 1024
        logger.info(f"OCR processed {kb_size:.1f}KB image in {elapsed:.3f}s")

        if not result:
            return ""

        # result is a list of tuples: [[(box_coords), "text", confidence], ...]
        extracted_texts = [item[1] for item in result if len(item) > 1]
        return "\n".join(extracted_texts)

    async def extract_text(self, image_data: bytes) -> str:
        """Run CPU-bound OCR task in a separate thread, limited to 1 concurrent execution."""
        async with self._semaphore:
            return await asyncio.to_thread(self._process_image, image_data)
