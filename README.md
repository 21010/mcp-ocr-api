# MCP OCR Service

[![Python Version](https://img.shields.io/badge/python-%3E%3D3.10-blue)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.136+-009688.svg?logo=fastapi)](https://fastapi.tiangolo.com/)
[![MCP](https://img.shields.io/badge/MCP-FastMCP-673ab7.svg)](https://modelcontextprotocol.io/)
[![Linting: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/charliermarsh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![Security: Bandit](https://img.shields.io/badge/security-bandit-yellow.svg)](https://github.com/PyCQA/bandit)

A simple, robust, and highly optimized API and Model Context Protocol (MCP) server for Optical Character Recognition (OCR) on documents.

## Purpose

This project is built to provide fast, **fully offline** OCR capabilities specifically tailored for edge devices and non-GPU environments. It leverages `RapidOCR` with `ONNXRuntime` under the hood to ensure rapid processing without relying on heavy deep-learning frameworks like PyTorch or external cloud APIs. 

It is designed following SOLID and CUPID principles, keeping the architecture stateless and easily integrable with Large Language Models (LLMs) via FastMCP.

## Features

- **Broad Format Support**: Seamlessly processes standard images (PNG, JPG), **multipage PDFs** (via `pypdfium2`), and **multipage TIFFs** (via `Pillow`).
- **Fully Offline & CPU-Optimized**: Runs beautifully on edge devices with configurable thread counts and memory limits.
- **Dual Interfaces**: Exposes both a standard REST API (FastAPI) and an MCP Server (FastMCP via SSE and stdio).
- **Secure & Configurable**: Features configurable CORS, host bindings, and strict file size limits to prevent edge OOMs.

---

## Configuration

You can easily configure the server using environment variables (managed via `pydantic-settings`). Defaults are highly optimized for edge limits:

| Variable | Default | Description |
|---|---|---|
| `OCR_HOST` | `0.0.0.0` | The network interface the API binds to. |
| `OCR_PORT` | `8000` | The port for the FastAPI server. |
| `OCR_CORS_ORIGINS`| `["*"]` | Allowed CORS origins for the web API. |
| `OCR_API_KEY` | `None` | Optional API Key to secure the REST endpoint (passed via `X-API-Key` header). |
| `OCR_MAX_FILE_SIZE` | `10485760` (10MB) | The maximum allowed upload file size. |
| `OCR_INTRA_OP_THREADS`| `2` | ONNX runtime intra-op threads. |
| `OCR_INTER_OP_THREADS`| `1` | ONNX runtime inter-op threads. |
| `OCR_MAX_CONCURRENT` | `1` | Max concurrent OCR jobs allowed. |

---

## How to Use

### Prerequisites
- Python 3.10+
- [uv](https://github.com/astral-sh/uv) (Extremely fast Python package manager)

### Installation
Clone the repository and sync the environment:
```bash
git clone <your-repo-url>
cd mcp-ocr
uv sync
```

### Running the Services

You can run either the REST API or the MCP server using the provided scripts.

**1. Run the REST API & MCP SSE Endpoint**
```bash
uv run mcp-ocr-api
```
*The API will start on `http://localhost:8000`. The interactive Swagger docs are at `http://localhost:8000/docs`. The MCP Inspector can be attached to `http://localhost:8000/mcp/sse`.*

**2. Run the MCP Server (stdio mode for local LLMs)**
```bash
uv run mcp-ocr-stdio
```
*This starts the FastMCP server, allowing LLMs (like Claude Desktop) to connect directly via standard input/output without exposing a web port.*

**3. Docker Deployment**

A fully optimized `Dockerfile` and `docker-compose.yml` are provided.

```bash
docker compose up --build -d
```
*This will build the image and start the API on port 8000. You can configure the `OCR_API_KEY` in the `docker-compose.yml` file.*

---

## Usage Examples

### Via REST API

**Health Check**
```bash
curl http://localhost:8000/health
# Response: {"status": "ok"}
```

**OCR File Upload (Image, PDF, or TIFF)**
```bash
curl -X POST http://localhost:8000/api/v1/ocr \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/absolute/path/to/document.pdf"
# Response: {"text": "Extracted text here..."}
```

### Via MCP (LLM Prompts)

Once the MCP server is hooked up to an LLM agent, you can prompt the LLM naturally:

* **Example 1:** "Read the text from the document located at `C:/Users/user/Desktop/scanned.pdf`"
  * *The LLM will automatically invoke the `extract_text_from_file` tool.*
* **Example 2:** "I have this base64 string of an image. Can you tell me what it says? `iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJ...`"
  * *The LLM will automatically invoke the `extract_text_from_base64` tool.*

---

## Project Structure

The codebase is organized using modern Python best practices (`src` layout):

```text
mcp-ocr/
├── pyproject.toml         # Project configuration and dependency management via `uv`
├── .python-version        # Pinned Python version (3.10)
├── Dockerfile             # Container definition for production edge deployment
├── docker-compose.yml     # Compose file for easy orchestration
├── .env.example           # Example environment variables
├── src/
│   └── mcp_ocr/
│       ├── core/          # Configuration and settings management
│       ├── api/           # FastAPI application and routing
│       ├── mcp/           # FastMCP server definition and tool configuration
│       ├── services/      # Core business logic (RapidOCR integration, PDF parsing)
│       └── main.py        # Entry points for the CLI scripts
└── tests/
    ├── fixtures/          # Reusable test assets (e.g., base64 strings, bytes)
    ├── integration/       # API endpoint integration testing
    ├── mcp/               # Testing FastMCP tools directly
    └── unit/              # Isolated testing of the OCR service
```

---

## Testing & Quality Assurance

This project enforces strict code quality and security checks. We use `pytest` for unit/integration testing, `ruff` for fast linting, `pyrefly` (Pyright) for static type checking, and `bandit` for security analysis.

**Run the Test Suite**
```bash
uv run pytest
```

**Run Linting & Formatting**
```bash
uv run ruff check .
uv run ruff format .
```

**Run Static Type Checking**
```bash
uv run pyrefly check
```

**Run Security Analysis**
```bash
uv run bandit -c pyproject.toml -r src
```
