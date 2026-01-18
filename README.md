# OCR Agent

A powerful AI-powered document analysis and retrieval system that leverages **LlamaIndex**, **FastAPI**, and **OpenAI** to provide intelligent interactions with PDF documents. This agent supports uploading PDFs, extracting text via OCR, and performing context-aware queries on the entire document or specific pages.

## Features

- **📄 Smart PDF Upload**: Upload PDFs directly to LlamaCloud for advanced OCR and indexing.
- **🔍 Contextual Querying**: Ask questions about your uploaded documents and get accurate, context-aware answers.
- **pg Page-Level Granularity**: Target your queries to specific pages for precise information retrieval.
- **🔐 Secure Access**: Header-based authentication to protect your API endpoints.
- **🐳 Docker Ready**: Fully containerized backend for easy deployment and scaling.
- **⚡ Fast & Async**: Built with FastAPI for high performance and asynchronous processing.

## Tech Stack

- **Backend Framework**: [FastAPI](https://fastapi.tiangolo.com/)
- **AI / LLM Orchestration**: [LlamaIndex](https://www.llamaindex.ai/) & [LlamaCloud](https://cloud.llamaindex.ai/)
- **OCR & Parsing**: LlamaParse
- **Vector Database**: Qdrant (via LlamaIndex integration)
- **Containerization**: Docker & Docker Compose

## Prerequisites

Before running the application, ensure you have the following installed:

- **Docker** & **Docker Compose**
- **Python 3.11+** (if running locally)
- A **LlamaCloud** API Key
- An **OpenAI** API Key

## Configuration

The application requires environment variables to be set. Create a `.env` file in the `backend/` directory with the following keys:

```env
OPENAI_API_KEY=sk-...
LLAMA_CLOUD_API_KEY=llx-...
LLAMA_INDEX_API_KEY=llx-...
```

> **Note**: Ensure you have valid API keys from OpenAI and LlamaCloud.

## 🚀 Getting Started

### Option 1: Run with Docker (Recommended)

The easiest way to run the application is using Docker Compose.

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd OCR_Agent
    ```

2.  **Set up your environment variables** as described in the [Configuration](#configuration) section.

3.  **Build and run the container:**
    ```bash
    docker-compose up --build
    ```

The API will be available at `http://localhost:8000`.

### Option 2: Run Locally

1.  **Navigate to the backend directory:**
    ```bash
    cd backend
    ```

2.  **Create a virtual environment:**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Run the application:**
    ```bash
    uvicorn modules.app:app --host 0.0.0.0 --port 8000 --reload
    ```

## 📚 API Documentation

Once the server is running, you can access the interactive API docs (Swagger UI) at:
👉 **[http://localhost:8000/docs](http://localhost:8000/docs)**

### Authentication

All API requests require the following headers for authentication:

| Header | Value | Description |
| :--- | :--- | :--- |
| `username` | `aurainteract` | Verified username |
| `pass` | `aurainteract` | Verified password |

### Key Endpoints

#### 1. Upload PDF
**POST** `/upload_pdf/`
- Uploads a PDF file for OCR and indexing.
- **Returns**: File ID and status.

#### 2. Query Document
**POST** `/query/document/`
- Ask a question based on the entire uploaded document context.
- **Params**: `question` (string)

#### 3. Query Specific Page
**POST** `/query/page/`
- Ask a question restricted to a specific page number.
- **Params**: `question` (string), `page_number` (int)

#### 4. Job Status
**GET** `/job_status/{job_id}`
- Check the status of a background processing job definition.

## Project Structure

```
OCR_Agent/
├── backend/
│   ├── modules/
│   │   ├── app.py          # Main FastAPI application
│   │   ├── indexing.py     # Indexing logic
│   │   ├── query_v1.py     # Document query logic
│   │   └── query_page.py   # Page-specific query logic
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── .env
│   └── ...
├── docker-compose.yml      # Docker orchestration
└── README.md
```
