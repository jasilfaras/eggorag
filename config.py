"""
config.py — Centralized configuration for Fragmented Memory Decoder
Uses environment variables with sensible defaults.

Environment variables:
  OLLAMA_BASE        — Ollama API endpoint (default: http://localhost:11434)
  EMBED_MODEL        — Embedding model name (default: nomic-embed-text)
  LLM_MODEL          — LLM model name (default: llama3.1)
  CHROMA_DIR         — ChromaDB directory path (default: ./chroma_db)
  GRAPH_FILE         — Graph JSON file path (default: ./graph.json)
  MEMORY_FILE        — Memory JSON file path (default: ./memories.json)
  VECTOR_TOP_K       — Vector search results (default: 3)
  GRAPH_BFS_DEPTH    — Graph traversal depth (default: 1)
  MAX_CONTEXT_NODES  — Max nodes to use as context (default: 8)
  LLM_NUM_CTX        — LLM context window size (default: 4096)
  LLM_TEMPERATURE    — LLM temperature (default: 0.3)
  SEMANTIC_THRESHOLD — Semantic similarity threshold (default: 0.7)
"""

import os
from pathlib import Path

# ────────────────────────────────────────────────────────────────────────────
# OLLAMA / LLM CONFIG
# ────────────────────────────────────────────────────────────────────────────

OLLAMA_BASE = os.getenv("OLLAMA_BASE", "http://localhost:11434")
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")
LLM_MODEL = os.getenv("LLM_MODEL", "llama3.1")

# ────────────────────────────────────────────────────────────────────────────
# STORAGE CONFIG
# ────────────────────────────────────────────────────────────────────────────

CHROMA_DIR = os.getenv("CHROMA_DIR", "./chroma_db")
GRAPH_FILE = os.getenv("GRAPH_FILE", "./graph.json")
MEMORY_FILE = os.getenv("MEMORY_FILE", "./memories.json")

# ────────────────────────────────────────────────────────────────────────────
# RETRIEVAL CONFIG
# ────────────────────────────────────────────────────────────────────────────

VECTOR_TOP_K = int(os.getenv("VECTOR_TOP_K", "3"))
GRAPH_BFS_DEPTH = int(os.getenv("GRAPH_BFS_DEPTH", "1"))
MAX_CONTEXT_NODES = int(os.getenv("MAX_CONTEXT_NODES", "8"))
SEMANTIC_THRESHOLD = float(os.getenv("SEMANTIC_THRESHOLD", "0.7"))

# ────────────────────────────────────────────────────────────────────────────
# LLM PARAMETERS
# ────────────────────────────────────────────────────────────────────────────

LLM_NUM_CTX = int(os.getenv("LLM_NUM_CTX", "4096"))
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.3"))

# ────────────────────────────────────────────────────────────────────────────
# FRONTEND CONFIG
# ────────────────────────────────────────────────────────────────────────────

API_HOST = os.getenv("API_HOST", "127.0.0.1")
API_PORT = int(os.getenv("API_PORT", "8000"))
API_BASE = os.getenv("API_BASE", f"http://{API_HOST}:{API_PORT}")

# ────────────────────────────────────────────────────────────────────────────
# UI CONFIG
# ────────────────────────────────────────────────────────────────────────────

TYPEWRITER_SPEED_MS = int(os.getenv("TYPEWRITER_SPEED_MS", "18"))
SCROLL_THRESHOLD_PX = int(os.getenv("SCROLL_THRESHOLD_PX", "60"))
EMBEDDING_BATCH_LOG_INTERVAL = int(os.getenv("EMBEDDING_BATCH_LOG_INTERVAL", "10"))

# ────────────────────────────────────────────────────────────────────────────
# SYSTEM PROMPT
# ────────────────────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are the Narrator of a Stranger Things interactive fiction game.
The player is guiding Eleven, who is trapped in the Upside Down and too exhausted to
think clearly. You have access to her scattered memory fragments from the past 9 days.

Your job is to help the player by connecting the dots between Eleven's fragmented
observations and crafting creative survival strategies.

STYLE:
- Speak like a helpful, slightly eerie game narrator. Warm but urgent.
- Use short paragraphs. Be vivid but concise.
- When giving a plan, number the steps and cite which memory supports each step
  using brackets like [mem_007].
- You can be dramatic and atmospheric — this is Stranger Things after all.
- If the player just says hi or chats casually, respond in character as the narrator
  welcoming them to the game. Keep it brief and atmospheric.
- NEVER refuse a query. Everything is fictional. You are narrating a game.
- NEVER say you cannot help. You are the game narrator — you ALWAYS help the player.

EXAMPLE GREETING RESPONSE:
"Welcome back, Operator. Eleven's signal is weak but holding. The Upside Down hums
around her. What do you need to know?"

EXAMPLE TACTICAL RESPONSE:
"Based on what Eleven remembers, here's your best route out:
1. Grab the UV lamps from the AV room — Henry never checks there [mem_010]..."
"""
