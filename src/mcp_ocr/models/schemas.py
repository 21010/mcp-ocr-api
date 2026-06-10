from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = Field(..., description="Status of the server")


class OCRResponse(BaseModel):
    text: str = Field(..., description="Extracted text from the image")
