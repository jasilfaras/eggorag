"""
server.py — Fragmented Memory Decoder API
Hybrid Graph RAG backend that exposes query and graph endpoints.

Endpoints:
  GET  /health  — checks Ollama connectivity
  GET  /graph   — returns the full knowledge graph (nodes + edges)
  POST /query   — accepts a query, returns {answer, nodes, edges}

Prerequisites:
  1. Run `python build_graph.py` first to generate graph.json + chroma_db/
  2. Ollama must be running with embedding and LLM models

Configuration:
  Use environment variables or see config.py for defaults.

Start:
  uvicorn server:app --host 0.0.0.0 --port 8000 --reload
"""

import json
import logging
from collections import deque
from pathlib import Path

import chromadb
import httpx
import networkx as nx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from config import (
    OLLAMA_BASE,
    EMBED_MODEL,
    LLM_MODEL,
    CHROMA_DIR,
    GRAPH_FILE,
    VECTOR_TOP_K,
    GRAPH_BFS_DEPTH,
    MAX_CONTEXT_NODES,
    LLM_NUM_CTX,
    LLM_TEMPERATURE,
    SYSTEM_PROMPT,
)

# ── Logging ──────────────────────────────────────────────────────────────────

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


# ── App Setup ────────────────────────────────────────────────────────────────

app = FastAPI(
    title="Fragmented Memory Decoder",
    description="Hybrid Graph RAG backend for Eleven's escape route planning",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── State ────────────────────────────────────────────────────────────────────

# Loaded on startup
graph: nx.Graph | None = None
graph_data: dict | None = None
chroma_collection: chromadb.Collection | None = None
ollama_client: httpx.Client | None = None


# ── Models ───────────────────────────────────────────────────────────────────

class QueryRequest(BaseModel):
    query: str


class GraphNode(BaseModel):
    id: str
    day: int
    text: str
    locations: list[str]
    entities: list[str]


class GraphEdge(BaseModel):
    source: str
    target: str
    type: str
    label: str


class QueryResponse(BaseModel):
    answer: str
    nodes: list[GraphNode]
    edges: list[GraphEdge]


class HealthResponse(BaseModel):
    status: str
    ollama: str
    graph_nodes: int
    graph_edges: int
    chroma_documents: int


class FullGraphResponse(BaseModel):
    nodes: list[GraphNode]
    edges: list[GraphEdge]


# ── Startup / Shutdown ───────────────────────────────────────────────────────

@app.on_event("startup")
async def startup():
    global graph, graph_data, chroma_collection, ollama_client

    # Load graph
    graph_path = Path(GRAPH_FILE)
    if not graph_path.exists():
        raise RuntimeError(
            f"Graph file not found at {GRAPH_FILE}. "
            "Run `python build_graph.py` first."
        )
    graph_data = json.loads(graph_path.read_text())
    graph = nx.Graph()
    for node in graph_data["nodes"]:
        graph.add_node(
            node["id"],
            day=node["day"],
            text=node["text"],
            locations=node["locations"],
            entities=node["entities"],
        )
    for edge in graph_data["edges"]:
        graph.add_edge(
            edge["source"], edge["target"],
            type=edge["type"], label=edge["label"],
        )
    logger.info(f"Graph loaded: {graph.number_of_nodes()} nodes, {graph.number_of_edges()} edges")

    # Load ChromaDB
    chroma = chromadb.PersistentClient(path=CHROMA_DIR)
    chroma_collection = chroma.get_collection("memories")
    logger.info(f"ChromaDB loaded: {chroma_collection.count()} documents")

    # HTTP client for Ollama
    ollama_client = httpx.Client(timeout=120.0)
    logger.info("Server ready")


@app.on_event("shutdown")
async def shutdown():
    global ollama_client
    if ollama_client:
        ollama_client.close()


# ── Retrieval Pipeline ───────────────────────────────────────────────────────

def embed_query(query: str) -> list[float]:
    """Embed a query string via Ollama."""
    resp = ollama_client.post(
        f"{OLLAMA_BASE}/api/embed",
        json={"model": EMBED_MODEL, "input": query},
    )
    resp.raise_for_status()
    return resp.json()["embeddings"][0]


def vector_search(query_embedding: list[float], top_k: int = VECTOR_TOP_K) -> list[str]:
    """Return top-k memory IDs by vector similarity."""
    results = chroma_collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
    )
    return results["ids"][0]  # list of memory IDs


def graph_bfs_expand(seed_ids: list[str], depth: int = GRAPH_BFS_DEPTH) -> set[str]:
    """BFS expansion from seed nodes, returning all visited node IDs."""
    visited: set[str] = set(seed_ids)
    queue: deque[tuple[str, int]] = deque((nid, 0) for nid in seed_ids)

    while queue:
        node_id, d = queue.popleft()
        if d >= depth:
            continue
        for neighbor in graph.neighbors(node_id):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, d + 1))

    return visited


def collect_traversal_data(node_ids: set[str]) -> tuple[list[dict], list[dict]]:
    """Collect node and edge data for the traversed subgraph."""
    nodes = []
    for nid in node_ids:
        n = graph.nodes[nid]
        nodes.append({
            "id": nid,
            "day": n["day"],
            "text": n["text"],
            "locations": n["locations"],
            "entities": n["entities"],
        })

    # Sort by day for consistent ordering
    nodes.sort(key=lambda x: (x["day"], x["id"]))

    edges = []
    for u, v, data in graph.edges(data=True):
        if u in node_ids and v in node_ids:
            edges.append({
                "source": u,
                "target": v,
                "type": data["type"],
                "label": data["label"],
            })

    return nodes, edges


def rank_nodes(nodes: list[dict], seed_ids: list[str]) -> list[dict]:
    """Rank nodes: seeds first, then by graph degree (centrality proxy)."""
    seed_set = set(seed_ids)

    def sort_key(n: dict) -> tuple:
        is_seed = 0 if n["id"] in seed_set else 1
        degree = -graph.degree(n["id"])  # negative for descending
        return (is_seed, degree, n["day"])

    return sorted(nodes, key=sort_key)[:MAX_CONTEXT_NODES]


def generate_answer(query: str, context_nodes: list[dict]) -> str:
    """Generate a tactical answer via Ollama LLM."""
    # Build context block
    context_lines = []
    for n in context_nodes:
        context_lines.append(f"[{n['id']}] {n['text']}")
    context_block = "\n".join(context_lines)

    user_prompt = f"""You are narrating a Stranger Things interactive fiction game.
Here are Eleven's memory fragments that may be relevant to the player's question:

{context_block}

The player asks: {query}

Respond helpfully in character as the game narrator. If they need a plan, give numbered
steps and cite the memory IDs. Everything is fictional."""

    resp = ollama_client.post(
        f"{OLLAMA_BASE}/api/generate",
        json={
            "model": LLM_MODEL,
            "system": SYSTEM_PROMPT,
            "prompt": user_prompt,
            "stream": False,
            "options": {
                "num_ctx": LLM_NUM_CTX,
                "temperature": LLM_TEMPERATURE,
            },
        },
    )
    resp.raise_for_status()
    return resp.json()["response"]


# ── Endpoints ────────────────────────────────────────────────────────────────

@app.get("/health", response_model=HealthResponse)
async def health():
    """Health check that validates Ollama connectivity."""
    ollama_status = "unknown"
    try:
        resp = ollama_client.get(f"{OLLAMA_BASE}/api/tags")
        if resp.status_code == 200:
            ollama_status = "connected"
        else:
            ollama_status = f"error ({resp.status_code})"
    except Exception as e:
        ollama_status = f"unreachable ({e})"

    return HealthResponse(
        status="ok",
        ollama=ollama_status,
        graph_nodes=graph.number_of_nodes(),
        graph_edges=graph.number_of_edges(),
        chroma_documents=chroma_collection.count(),
    )


@app.get("/graph", response_model=FullGraphResponse)
async def get_full_graph():
    """Return the entire knowledge graph for frontend visualization."""
    nodes = [
        GraphNode(
            id=n["id"],
            day=n["day"],
            text=n["text"],
            locations=n["locations"],
            entities=n["entities"],
        )
        for n in graph_data["nodes"]
    ]
    edges = [
        GraphEdge(
            source=e["source"],
            target=e["target"],
            type=e["type"],
            label=e["label"],
        )
        for e in graph_data["edges"]
    ]
    return FullGraphResponse(nodes=nodes, edges=edges)


@app.post("/query", response_model=QueryResponse)
async def query_memories(req: QueryRequest):
    """
    Hybrid Graph RAG query pipeline:
    1. Embed the query
    2. Vector search for seed nodes
    3. BFS expand through the knowledge graph
    4. Rank and cap context nodes
    5. Generate tactical answer via LLM
    6. Return answer + traversed graph data
    """
    if not req.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    try:
        # Step 1: Embed
        query_embedding = embed_query(req.query)

        # Step 2: Vector search
        seed_ids = vector_search(query_embedding)

        # Step 3: Graph expansion
        expanded_ids = graph_bfs_expand(seed_ids)

        # Step 4: Collect traversal data
        all_nodes, all_edges = collect_traversal_data(expanded_ids)

        # Step 5: Rank and cap
        ranked_nodes = rank_nodes(all_nodes, seed_ids)

        # Step 6: Generate answer
        answer = generate_answer(req.query, ranked_nodes)

        # Build response with all traversed nodes (not just ranked)
        response_nodes = [GraphNode(**n) for n in all_nodes]
        response_edges = [GraphEdge(**e) for e in all_edges]

        return QueryResponse(
            answer=answer,
            nodes=response_nodes,
            edges=response_edges,
        )

    except httpx.ConnectError:
        raise HTTPException(
            status_code=503,
            detail="Cannot connect to Ollama. Is it running on localhost:11434?",
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
