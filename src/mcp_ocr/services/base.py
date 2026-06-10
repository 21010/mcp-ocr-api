from abc import ABC, abstractmethod


class BaseOCRService(ABC):
    """Abstract base class for OCR services."""

    @abstractmethod
    async def extract_text(self, image_data: bytes) -> str:
        """
        Extract text from image bytes asynchronously.

        Args:
            image_data: Raw bytes of the image file.

        Returns:
            Extracted text as a string.
        """
        pass
