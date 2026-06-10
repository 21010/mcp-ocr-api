import asyncio
from rapidocr_onnxruntime import RapidOCR
from .base import BaseOCRService
from ..core.config import settings
from ..core.logger import setup_logger

import time
import io
import pypdfium2 as pdfium
from PIL import Image, ImageSequence

logger = setup_logger("mcp_ocr.rapid")


class RapidOCRService(BaseOCRService):
    """Implementation of OCRService using RapidOCR (ONNX)."""

    def __init__(self):
        # Limit inter/intra op threads for ONNX runtime specifically for edge CPUs
        self.ocr = RapidOCR(
            intra_op_num_threads=settings.intra_op_num_threads,
            inter_op_num_threads=settings.inter_op_num_threads,
        )
        self._semaphore = asyncio.Semaphore(settings.max_concurrent_ocr)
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

    def _process_pdf(self, pdf_data: bytes) -> str:
        """Synchronous method to process a PDF file."""
        try:
            pdf = pdfium.PdfDocument(pdf_data)
            texts = []
            for i, page in enumerate(pdf):
                # Scale=2 for reasonable OCR resolution on edge (approx 144 DPI)
                bitmap = page.render(scale=2)
                pil_image = bitmap.to_pil()
                
                img_byte_arr = io.BytesIO()
                pil_image.save(img_byte_arr, format="PNG")
                
                page_text = self._process_image(img_byte_arr.getvalue())
                texts.append(f"--- Page {i + 1} ---\n{page_text}")
            return "\n\n".join(texts)
        except Exception as e:
            logger.error(f"Error processing PDF: {e}")
            return ""

    def _process_tiff(self, tiff_data: bytes) -> str:
        """Synchronous method to process a multi-page TIFF file."""
        try:
            image = Image.open(io.BytesIO(tiff_data))
            texts = []
            
            for i, page in enumerate(ImageSequence.Iterator(image)):
                img_byte_arr = io.BytesIO()
                # RapidOCR expects standard formats, ensure conversion to RGB
                if page.mode != "RGB":
                    page = page.convert("RGB")
                page.save(img_byte_arr, format="PNG")
                
                page_text = self._process_image(img_byte_arr.getvalue())
                texts.append(f"--- Page {i + 1} ---\n{page_text}")
                
            return "\n\n".join(texts)
        except Exception as e:
            logger.error(f"Error processing TIFF: {e}")
            return ""

    def _process_file(self, file_data: bytes) -> str:
        """Process a PDF, multi-page TIFF, or standard Image based on magic numbers."""
        if file_data.startswith(b"%PDF-"):
            return self._process_pdf(file_data)
            
        # TIFF magic numbers: little-endian (II*\\x00) or big-endian (MM\\x00*)
        if file_data.startswith(b"II*\x00") or file_data.startswith(b"MM\x00*"):
            return self._process_tiff(file_data)
            
        return self._process_image(file_data)

    async def extract_text(self, file_data: bytes) -> str:
        """Run CPU-bound OCR task in a separate thread, limited to concurrent execution."""
        async with self._semaphore:
            return await asyncio.to_thread(self._process_file, file_data)
