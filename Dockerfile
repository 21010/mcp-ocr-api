# Use a slim python base image for edge deployment
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Prevent Python from writing .pyc files and enable unbuffered logging
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Install uv for rapid dependency resolution
RUN pip install uv

# Copy only requirements first to cache them
COPY pyproject.toml uv.lock* ./

# Install dependencies into the system environment to keep docker simple
RUN uv pip install --system -r pyproject.toml

# Copy project files
COPY src/ ./src/

# Create a non-root user for security
RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser

# Expose the API port
EXPOSE 8000

# Run the API server using uvicorn via python
CMD ["python", "-m", "uvicorn", "mcp_ocr.main:app", "--host", "0.0.0.0", "--port", "8000"]
