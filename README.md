# Fragmented Memory Decoder

Hybrid Graph RAG backend for Eleven's tactical escape planning. Runs 100% locally via Ollama.

## Architecture

```
                    ┌──────────────┐
                    │  User Query  │
                    └──────┬───────┘
                           │
                    ┌──────▼───────┐
                    │   FastAPI    │
                    │  server.py   │
                    └──────┬───────┘
                           │
              ┌────────────┼────────────┐
              │            │            │
       ┌──────▼──────┐    │    ┌───────▼───────┐
       │   Ollama    │    │    │   ChromaDB    │
       │  nomic-     │    │    │  Vector Store │
       │  embed-text │    │    └───────┬───────┘
       └──────┬──────┘    │            │
              │      ┌────▼─────┐     │
              │      │ NetworkX │     │
              │      │  Graph   │     │
              │      └────┬─────┘     │
              │           │           │
              └─────┬─────┘───────────┘
                    │
             ┌──────▼───────┐
             │  Ollama      │
             │  Llama 3     │
             │  (generate)  │
             └──────┬───────┘
                    │
          ┌─────────▼──────────┐
          │  JSON Response:    │
          │  { answer, nodes,  │
          │    edges }         │
          └────────────────────┘
```

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   cd frontend && npm install
   ```

2. Configure environment (optional):
   ```bash
   cp .env.example .env
   ```

3. Build knowledge graph:
   ```bash
   python build_graph.py
   ```

4. Run backend:
   ```bash
   uvicorn server:app --host 0.0.0.0 --port 8000
   ```

5. Run frontend:
   ```bash
   cd frontend && npm run dev
   ```

## Endpoints

- `GET /health` - Health check
- `GET /graph` - Full knowledge graph
- `POST /query` - Query the system

## Configuration

All settings use environment variables with defaults. See `.env.example` for available options.
