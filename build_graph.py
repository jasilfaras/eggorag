"""
build_graph.py — Fragmented Memory Decoder Graph Builder
Reads memories.json, embeds every fragment via Ollama, builds a NetworkX
knowledge graph with four edge types, and persists:
  • ./chroma_db/   — ChromaDB vector store (persistent)
  • ./graph.json   — serialized graph (nodes + edges)

Usage:
  python build_graph.py            # builds from memories.json
  python build_graph.py --file custom_memories.json

Configuration:
  Use environment variables or see config.py for defaults.
"""

import argparse
import json
import logging
import math
import sys
import time
from pathlib import Path

import chromadb
import httpx
import networkx as nx

from config import (
    OLLAMA_BASE,
    EMBED_MODEL,
    CHROMA_DIR,
    GRAPH_FILE,
    MEMORY_FILE,
    SEMANTIC_THRESHOLD,
    EMBEDDING_BATCH_LOG_INTERVAL,
)

# ── Logging ──────────────────────────────────────────────────────────────────

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# Entity & location vocabularies (simple keyword extraction)
LOCATION_KEYWORDS: dict[str, list[str]] = {
    "school":       ["school"],
    "cafeteria":    ["cafeteria"],
    "library":      ["library"],
    "av_room":      ["av room", "a/v room", "av-room"],
    "gym":          ["gym"],
    "boiler_room":  ["boiler room"],
    "music_room":   ["music room"],
    "pool":         ["pool"],
    "clock_tower":  ["clock tower", "clock"],
    "trailer_park": ["trailer park"],
    "creek":        ["creek"],
    "tunnel":       ["tunnel", "utility tunnel"],
    "gate_rift":    ["gate rift", "gate", "rift"],
    "janitor_closet": ["janitor's closet", "janitor closet"],
    "football_field": ["football field"],
    "east_wing":    ["east wing"],
    "main_hallway": ["main hallway", "hallway"],
    "front_entrance": ["front entrance", "entrance"],
}

ENTITY_KEYWORDS: dict[str, list[str]] = {
    "henry":        ["henry", "vecna"],
    "demogorgon":   ["demogorgon"],
    "demobats":     ["demobats", "demobat"],
    "vines":        ["vines", "vine"],
    "spores":       ["spores", "spore"],
    "hive_mind":    ["hive mind"],
    "flares":       ["flares", "flare"],
    "uv_lamps":     ["uv lamps", "uv lamp", "uv light", "bright light", "stage lights"],
    "radio":        ["radio", "walkie-talkies", "walkie"],
    "music":        ["music", "song", "running up that hill"],
    "fire":         ["fire", "flammable", "chemicals"],
    "pa_system":    ["pa system", "pa"],
    "maps":         ["maps", "map"],
    "eleven_power": ["power", "move small objects"],
}


# ── Helpers ──────────────────────────────────────────────────────────────────

def extract_keywords(text: str, vocab: dict[str, list[str]]) -> list[str]:
    """Return matching keyword keys from vocab found in text."""
    lower = text.lower()
    return [key for key, phrases in vocab.items() if any(p in lower for p in phrases)]


def cosine_similarity(a: list[float], b: list[float]) -> float:
    """Compute cosine similarity between two vectors."""
    dot = sum(x * y for x, y in zip(a, b))
    mag_a = math.sqrt(sum(x * x for x in a))
    mag_b = math.sqrt(sum(x * x for x in b))
    if mag_a == 0 or mag_b == 0:
        return 0.0
    return dot / (mag_a * mag_b)


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Embed a batch of texts via Ollama's embedding API."""
    embeddings: list[list[float]] = []
    client = httpx.Client(timeout=120.0)
    for i, text in enumerate(texts):
        resp = client.post(
            f"{OLLAMA_BASE}/api/embed",
            json={"model": EMBED_MODEL, "input": text},
        )
        resp.raise_for_status()
        data = resp.json()
        embeddings.append(data["embeddings"][0])
        # Progress feedback
        if (i + 1) % EMBEDDING_BATCH_LOG_INTERVAL == 0 or i == len(texts) - 1:
            logger.info(f"Embedded {i + 1}/{len(texts)} memories")
    client.close()
    return embeddings


# ── Main Build Pipeline ─────────────────────────────────────────────────────

def build(memory_file: str) -> None:
    # ─ 1. Load memories ──────────────────────────────────────────────────────
    logger.info(f"Loading memories from {memory_file}")
    raw = json.loads(Path(memory_file).read_text())
    memories: list[dict] = []
    for m in raw:
        mem = {
            "id": m["id"],
            "day": m["day"],
            "text": m["text"],
            "locations": extract_keywords(m["text"], LOCATION_KEYWORDS),
            "entities": extract_keywords(m["text"], ENTITY_KEYWORDS),
        }
        memories.append(mem)
    logger.info(f"Loaded {len(memories)} memories")

    # ─ 2. Embed all memories ─────────────────────────────────────────────────
    logger.info(f"Embedding memories via Ollama ({EMBED_MODEL})")
    texts = [m["text"] for m in memories]
    embeddings = embed_texts(texts)
    for mem, emb in zip(memories, embeddings):
        mem["embedding"] = emb

    # ─ 3. Build ChromaDB collection ──────────────────────────────────────────
    logger.info(f"Building ChromaDB collection at {CHROMA_DIR}")
    chroma = chromadb.PersistentClient(path=CHROMA_DIR)
    # Delete existing collection if it exists, to allow reruns
    try:
        chroma.delete_collection("memories")
    except Exception:
        pass
    collection = chroma.create_collection(
        name="memories",
        metadata={"hnsw:space": "cosine"},
    )
    collection.add(
        ids=[m["id"] for m in memories],
        documents=[m["text"] for m in memories],
        embeddings=[m["embedding"] for m in memories],
        metadatas=[
            {
                "day": m["day"],
                "locations": json.dumps(m["locations"]),
                "entities": json.dumps(m["entities"]),
            }
            for m in memories
        ],
    )
    logger.info(f"Indexed {collection.count()} documents")

    # ─ 4. Build NetworkX graph ───────────────────────────────────────────────
    logger.info("Building knowledge graph")
    G = nx.Graph()

    # Add nodes
    for m in memories:
        G.add_node(
            m["id"],
            day=m["day"],
            text=m["text"],
            locations=m["locations"],
            entities=m["entities"],
        )

    # Add edges
    edge_counts: dict[str, int] = {
        "shared_location": 0,
        "shared_entity": 0,
        "temporal": 0,
        "semantic": 0,
    }

    for i in range(len(memories)):
        for j in range(i + 1, len(memories)):
            a, b = memories[i], memories[j]

            # Shared location edges
            shared_locs = set(a["locations"]) & set(b["locations"])
            for loc in shared_locs:
                if not G.has_edge(a["id"], b["id"]):
                    G.add_edge(a["id"], b["id"], type="shared_location", label=loc)
                    edge_counts["shared_location"] += 1

            # Shared entity edges
            shared_ents = set(a["entities"]) & set(b["entities"])
            for ent in shared_ents:
                if not G.has_edge(a["id"], b["id"]):
                    G.add_edge(a["id"], b["id"], type="shared_entity", label=ent)
                    edge_counts["shared_entity"] += 1

            # Temporal edges (same day or adjacent days)
            if abs(a["day"] - b["day"]) <= 1 and not G.has_edge(a["id"], b["id"]):
                G.add_edge(
                    a["id"], b["id"],
                    type="temporal",
                    label=f"day{a['day']}-day{b['day']}",
                )
                edge_counts["temporal"] += 1

            # Semantic edges
            sim = cosine_similarity(a["embedding"], b["embedding"])
            if sim >= SEMANTIC_THRESHOLD and not G.has_edge(a["id"], b["id"]):
                G.add_edge(
                    a["id"], b["id"],
                    type="semantic",
                    label=f"sim={sim:.2f}",
                )
                edge_counts["semantic"] += 1

    logger.info(f"Nodes: {G.number_of_nodes()}")
    logger.info(f"Edges: {G.number_of_edges()}")
    for etype, count in edge_counts.items():
        logger.info(f"  {etype}: {count}")

    # ─ 5. Serialize graph to JSON ────────────────────────────────────────────
    logger.info(f"Saving graph to {GRAPH_FILE}")
    graph_data = {
        "nodes": [
            {
                "id": n,
                "day": G.nodes[n]["day"],
                "text": G.nodes[n]["text"],
                "locations": G.nodes[n]["locations"],
                "entities": G.nodes[n]["entities"],
            }
            for n in G.nodes
        ],
        "edges": [
            {
                "source": u,
                "target": v,
                "type": G.edges[u, v]["type"],
                "label": G.edges[u, v]["label"],
            }
            for u, v in G.edges
        ],
    }
    Path(GRAPH_FILE).write_text(json.dumps(graph_data, indent=2))
    logger.info(f"Saved {len(graph_data['nodes'])} nodes, {len(graph_data['edges'])} edges")
    logger.info("Graph build complete!")


# ── CLI ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build the Fragmented Memory graph")
    parser.add_argument(
        "--file", default=MEMORY_FILE,
        help=f"Path to the memories JSON file (default: {MEMORY_FILE})",
    )
    args = parser.parse_args()

    if not Path(args.file).exists():
        logger.error(f"Memory file not found: {args.file}")
        sys.exit(1)

    start = time.time()
    build(args.file)
    elapsed = time.time() - start
    logger.info(f"Total build time: {elapsed:.1f}s")
