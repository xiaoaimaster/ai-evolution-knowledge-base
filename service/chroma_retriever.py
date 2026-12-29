"""Optional Chroma + fastembed (ONNX) dense retriever for AI Evolution Knowledge Base.

Decoupled from base FastAPI service (`requirements-service.txt`) and Docker image:
install optional dependencies via:
    pip install -r requirements-chroma.txt

Uses `BAAI/bge-small-zh-v1.5` via fastembed ONNX Runtime (zero PyTorch/transformers
version conflict) and `chromadb.PersistentClient` with cosine distance.

Also supports exact direct-cosine scoring over the same normalized embeddings so
Chroma HNSW indexing results can be cross-checked against exact cosine math.
"""

from __future__ import annotations

import os
import sqlite3
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np


DEFAULT_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
DEFAULT_COLLECTION_NAME = "ai_kb_tech_entities"


def _dir_size_bytes(path: Path) -> int:
    if not path.exists():
        return 0
    return sum(p.stat().st_size for p in path.rglob("*") if p.is_file())


def load_entity_texts(db_path: str) -> List[Dict[str, str]]:
    """Load the exact same 151 technical entities & fields used by SQLiteGraphRAG."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            """
            SELECT e.id, e.name, e.aliases_json, e.problem_origin, e.core_mechanism,
                   e.known_bottlenecks, COALESCE(d.name, '') AS domain_name
            FROM entities e
            LEFT JOIN domains d ON e.primary_domain_code = d.code
            WHERE e.is_technical = 1
            ORDER BY e.year_start ASC, e.id ASC
            """
        ).fetchall()
    finally:
        conn.close()

    import json

    docs: List[Dict[str, str]] = []
    for r in rows:
        aliases = ""
        try:
            al = json.loads(r["aliases_json"] or "[]")
            if isinstance(al, list):
                aliases = " ".join(str(a) for a in al)
        except json.JSONDecodeError:
            aliases = ""
        text = " ".join(
            part for part in [
                r["name"] or "",
                aliases,
                r["domain_name"] or "",
                r["problem_origin"] or "",
                r["core_mechanism"] or "",
                r["known_bottlenecks"] or "",
            ] if part
        )
        docs.append({"entity_id": r["id"], "name": r["name"], "text": text})
    return docs


class ChromaDenseRetriever:
    """Local persistent Chroma vector store backed by fastembed ONNX embeddings."""

    def __init__(
        self,
        db_path: str,
        persist_dir: str,
        model_name: str = DEFAULT_MODEL_NAME,
        collection_name: str = DEFAULT_COLLECTION_NAME,
        rebuild: bool = False,
    ) -> None:
        import chromadb
        from fastembed import TextEmbedding

        self.db_path = db_path
        self.persist_dir = Path(persist_dir)
        self.model_name = model_name
        self.collection_name = collection_name

        t_load0 = time.perf_counter()
        self.embedder = TextEmbedding(model_name=model_name)
        self.model_load_s = round(time.perf_counter() - t_load0, 3)

        self.docs = load_entity_texts(db_path)
        self.doc_ids = [d["entity_id"] for d in self.docs]

        # Build normalized document matrix for exact direct-cosine sanity check
        t_emb0 = time.perf_counter()
        raw_vecs = list(self.embedder.embed([d["text"] for d in self.docs]))
        mat = np.asarray(raw_vecs, dtype=np.float32)
        norms = np.linalg.norm(mat, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        self.doc_matrix = mat / norms
        self.embed_dim = int(self.doc_matrix.shape[1])
        self.doc_embed_time_s = round(time.perf_counter() - t_emb0, 3)

        # Persist into Chroma with explicit cosine distance space
        self.persist_dir.mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=str(self.persist_dir))
        if rebuild:
            try:
                self.client.delete_collection(collection_name)
            except Exception:
                pass
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
        )
        t_idx0 = time.perf_counter()
        if self.collection.count() != len(self.docs) or rebuild:
            self.collection.upsert(
                ids=self.doc_ids,
                embeddings=self.doc_matrix.tolist(),
                documents=[d["text"] for d in self.docs],
                metadatas=[{"name": d["name"]} for d in self.docs],
            )
        self.chroma_upsert_time_s = round(time.perf_counter() - t_idx0, 3)
        self.index_size_bytes = _dir_size_bytes(self.persist_dir)

    def encode_query(self, query: str) -> np.ndarray:
        vec = np.asarray(next(iter(self.embedder.embed([query]))), dtype=np.float32)
        norm = float(np.linalg.norm(vec))
        return vec / norm if norm > 0 else vec

    def search_direct_cosine(
        self, query: str, top_k: int = 10, q_vec: Optional[np.ndarray] = None
    ) -> List[Tuple[str, float]]:
        """Exact cosine similarity over normalized embeddings (sanity check vs Chroma)."""
        qv = q_vec if q_vec is not None else self.encode_query(query)
        scores = self.doc_matrix @ qv
        order = np.argsort(-scores)[:top_k]
        return [(self.doc_ids[int(i)], float(scores[int(i)])) for i in order]

    def search_chroma(
        self, query: str, top_k: int = 10, q_vec: Optional[np.ndarray] = None
    ) -> List[Tuple[str, float]]:
        """Chroma cosine query; converts cosine distance (1 - cos) back to similarity."""
        qv = q_vec if q_vec is not None else self.encode_query(query)
        res = self.collection.query(
            query_embeddings=[qv.tolist()],
            n_results=min(top_k, len(self.doc_ids)),
            include=["distances"],
        )
        ids = res["ids"][0]
        dists = res["distances"][0]
        # For hnsw:space="cosine", Chroma returns distance = 1 - cosine_similarity
        return [(eid, float(1.0 - dist)) for eid, dist in zip(ids, dists)]

    def metadata(self) -> Dict[str, Any]:
        return {
            "model_name": self.model_name,
            "embed_dim": self.embed_dim,
            "distance_space": "cosine (similarity = 1 - distance)",
            "doc_count": len(self.doc_ids),
            "model_load_s": self.model_load_s,
            "doc_embed_time_s": self.doc_embed_time_s,
            "chroma_upsert_time_s": self.chroma_upsert_time_s,
            "chroma_dir": str(self.persist_dir),
            "chroma_disk_bytes": self.index_size_bytes,
            "chroma_disk_mb": round(self.index_size_bytes / (1024 * 1024), 2),
        }
