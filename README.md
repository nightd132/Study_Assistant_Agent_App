# Study Assistant Agent

Study Assistant Agent is a local AI application for asking questions, chatting about uploaded PDF documents, and searching the web for current information. It combines FastAPI, LangGraph, Ollama, ChromaDB, and Streamlit.

## Features

- Persistent conversations stored in SQLite
- PDF document upload and text extraction
- Image description for images found inside PDFs
- Semantic document search with ChromaDB
- Local chat models and embeddings through Ollama
- Current-web-search fallback through Tavily
- Streamlit chat interface
- REST API for conversations, messages, chat, and document uploads

## Project Structure

```text
src/study_assistant/
  api.py       # FastAPI application and REST endpoints
  agent.py     # LangGraph chat agent
  rag.py       # PDF ingestion and vector search
  tools.py     # Document and Tavily search tools
  database.py  # SQLite conversation storage
  config.py    # Paths and model names
frontend/
  home.py      # Streamlit interface
data/          # SQLite databases, uploads, and ChromaDB data
```

## Requirements

- Python 3.9 or newer
- [uv](https://docs.astral.sh/uv/)
- [Ollama](https://ollama.com/)
- A Tavily API key

## Installation

Clone the repository and enter the project directory:

```bash
git clone https://github.com/nightd132/Study_Assistant_Agent_App.git
cd Study_Assistant_Agent_App
```

Install the Python dependencies:

```bash
uv sync
```

Install and start Ollama, then download the models used by the application:

```bash
ollama pull qwen3.5:2B
ollama pull nomic-embed-text-v2-moe
```

Create a `.env` file in the project root:

```bash
TAVILY_API_KEY=your_tavily_api_key
```

You can change the chat and embedding models in `src/study_assistant/config.py` if needed.

## Running the Application

Start the FastAPI backend:

```bash
uv run uvicorn src.study_assistant.api:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`. Interactive API documentation is available at `http://localhost:8000/docs`.

In a second terminal, start the Streamlit interface:

```bash
uv run streamlit run frontend/home.py
```

Open `http://localhost:8501` in your browser.

## Usage

1. Start Ollama.
2. Start the FastAPI backend.
3. Start the Streamlit frontend.
4. Use **Add to knowledge base** in the sidebar to upload a PDF.
5. Ask questions in the chat input.
6. Select a previous conversation from the sidebar to continue it.

The agent searches uploaded documents before using web search. Web search is only used for current or time-sensitive information when local document results are not sufficient.

## API Examples

Check the API health:

```bash
curl http://localhost:8000/health
```

Create a conversation:

```bash
curl -X POST http://localhost:8000/conversations \
  -H "Content-Type: application/json" \
  -d "{\"title\":\"My study chat\"}"
```

List conversations:

```bash
curl http://localhost:8000/conversations
```

Send a message:

```bash
curl -X POST http://localhost:8000/conversations/CONVERSATION_ID/chat \
  -H "Content-Type: application/json" \
  -d "{\"message\":\"Summarize the uploaded document\"}"
```

Get conversation messages:

```bash
curl http://localhost:8000/conversations/CONVERSATION_ID/messages
```

Upload a PDF:

```bash
curl -X POST http://localhost:8000/documents \
  -F "file=@./data/MLfPS_lecture42.pdf"
```

Replace `CONVERSATION_ID` with the `id` returned when creating a conversation.

## Data Storage

The application creates and updates the following files in `data/`:

- `app.db` - conversation metadata
- `student_assistant_langgraph_checkpoint.sqlite` - agent and message checkpoints
- `study_chromadb/` - persistent document embeddings
- `uploads/` - uploaded PDF files

## Troubleshooting

### Ollama connection fails

Make sure Ollama is running and the configured models are installed:

```bash
ollama list
```

### Tavily search is unavailable

Verify that `TAVILY_API_KEY` is set correctly in `.env`.

### Backend cannot start

Install dependencies again and verify the Python environment:

```bash
uv sync
uv run python --version
```

### PDF ingestion is slow

Processing is slower for PDFs with many images because the application sends images to the configured Ollama chat model for description.