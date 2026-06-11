from abc import ABC, abstractmethod


class BaseOCRService(ABC):
    """Abstract base class for OCR services."""

    @abstractmethod
    async def extract_text(self, file_data: bytes) -> str:
        """
        Extract text from file bytes asynchronously.

        Args:
            file_data: Raw bytes of the file.

        Returns:
            Extracted text as a string.
        """
        pass
