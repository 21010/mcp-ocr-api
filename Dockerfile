# Use an official Python runtime as a parent image
FROM python:3.10-slim-bookworm

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

# Install system dependencies required for OpenCV and PDFium
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Install uv for fast dependency management
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Set the working directory
WORKDIR /app

# Copy dependency files first for caching
COPY pyproject.toml uv.lock* ./

# Sync dependencies without installing the project itself
# (using --no-dev to exclude test dependencies in production)
RUN uv sync --frozen --no-install-project --no-dev || uv sync --no-install-project --no-dev

# Copy the rest of the application
COPY . .

# Install the project
RUN uv sync --frozen --no-dev || uv sync --no-dev

# Expose the API port
EXPOSE 8000

# Set default host to 0.0.0.0 for Docker
ENV OCR_HOST=0.0.0.0

# Run the API by default
CMD ["uv", "run", "mcp-ocr-api"]
