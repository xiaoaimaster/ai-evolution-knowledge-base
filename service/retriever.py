"""Shared retrieval, reranking, and abstention gate engine.

Single source of truth used by FastAPI service (`service.rag_engine` / `service.main`),
offline evaluation (`eval.run_rag_eval` / `eval.eval_p1_ab`), and Gradio demo (`demo_app.py`).

Zero GPU / zero external API dependencies: Python stdlib + NumPy only.
Never reads evaluation datasets or ground-truth labels.
"""

from __future__ import annotations

import json
import math
import re
import sqlite3
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Sequence, Set, Tuple

import numpy as np


TOKEN_RE = re.compile(r"[a-z0-9_+#.-]+|[\u4e00-\u9fff]+", re.IGNORECASE)
CJK_STOP = set("的是什么了与和在有中对为及等用如何怎吗呢把被让将从到于并或这那一个些个种")

# General conversational wrappers stripped before sparse-gate & exact-alias checks.
# Technical terms and version numbers are never removed.
LEADING_WRAPPERS = (
    "请问一下", "请问", "麻烦问一下", "麻烦帮我", "麻烦",
    "能否解释一下", "能否解释下", "能否介绍一下", "能否介绍下",
    "请介绍一下", "请解释一下", "请解释", "介绍一下", "介绍下",
    "帮我解释一下", "帮我解释", "帮我介绍一下", "帮我介绍",
    "我想知道", "你能说说", "请说说", "什么是", "什么叫",
    "解释一下", "解释下", "讲讲",
)
TRAILING_WRAPPERS = (
    "是什么", "是什么意思", "有什么用", "有哪些", "吗", "呢",
)
VERSION_PAIR_RE = re.compile(r"\b([A-Za-z][A-Za-z0-9_+#.-]{1,24})\s+v?(\d+(?:\.\d+)*)\b")
OUTER_PUNCT_RE = re.compile(r"^[\s？?。！!，,、：:；;\"'“”‘’()（）\[\]]+|[\s？?。！!，,、：:；;\"'“”‘’()（）\[\]]+$")

SUPPORTED_STRATEGIES = (
    "bm25_baseline",
    "bm25_graph_1hop",
    "dense_svd_semantic",
    "hybrid_rrf_rerank",
)
DEFAULT_STRATEGY = "hybrid_rrf_rerank"
DEFAULT_HYBRID_GATE_THRESHOLD = 0.175
DEFAULT_DENSE_GATE_THRESHOLD = 0.24


def strip_conversational_wrappers(query: str) -> str:
    """Strip common polite/question filler phrases while keeping technical terms and versions."""
    core = OUTER_PUNCT_RE.sub("", (query or "").strip())
    if not core:
        return ""
    for _ in range(2):
        changed = False
        for prefix in LEADING_WRAPPERS:
            if core.startswith(prefix) and len(core) > len(prefix):
                candidate = OUTER_PUNCT_RE.sub("", core[len(prefix) :])
                if candidate:
                    core = candidate
                    changed = True
                    break
        for suffix in TRAILING_WRAPPERS:
            if core.endswith(suffix) and len(core) > len(suffix):
                candidate = OUTER_PUNCT_RE.sub("", core[: -len(suffix)])
                if candidate:
                    core = candidate
                    changed = True
                    break
        if not changed:
            break
    return core or (query or "").strip()


def _extract_primary_head(name: str) -> str:
    """Extract concise leading technical name before subtitles/parentheses."""
    s = (name or "").strip()
    if not s:
        return ""
    # Split before common subtitle delimiters
    for delim in ("（", "(", "：", ":", " 与", " - "):
        if delim in s:
            head = s.split(delim, 1)[0].strip()
            if len(head) >= 2:
                s = head
    # If leading ASCII identifier followed by space and CJK description (e.g. "RAG 检索增强生成")
    m = re.match(r"^([A-Za-z][A-Za-z0-9_+#.-]*(?:\s+[A-Za-z0-9_+#.-]+)?)\s+[\u4e00-\u9fff]", s)
    if m:
        return m.group(1).strip()
    return s.strip()


def _extract_version_pairs(text: str) -> List[Tuple[str, str]]:
    """Find (latin_name, version_number) pairs, ignoring calendar years (1950-2035)."""
    pairs: List[Tuple[str, str]] = []
    for name_tok, ver_tok in VERSION_PAIR_RE.findall(text or ""):
        if ver_tok.isdigit() and 1950 <= int(ver_tok) <= 2035:
            continue
        pairs.append((name_tok, ver_tok))
    return pairs


def _has_inner_caps(token: str) -> bool:
    """True for stylized camel/mixed-case identifiers like ReAct, PyTorch, LightGBM."""
    return any(ch.isupper() for ch in token[1:]) and any(ch.islower() for ch in token)


def tokenize_char_word(text: str) -> List[str]:
    """Richer bilingual tokenizer (Latin terms + 3-grams + CJK 1/2/3-grams) for TF-IDF/SVD."""
    if not text:
        return []
    out: List[str] = []
    for seg in TOKEN_RE.findall(text.lower()):
        if "\u4e00" <= seg[0] <= "\u9fff":
            clean = "".join(ch for ch in seg if ch not in CJK_STOP)
            if not clean:
                continue
            out.extend(list(clean))
            if len(clean) >= 2:
                out.extend(clean[i : i + 2] for i in range(len(clean) - 1))
            if len(clean) >= 3:
                out.extend(clean[i : i + 3] for i in range(len(clean) - 2))
        else:
            out.append(seg)
            if len(seg) >= 4:
                out.extend(seg[i : i + 3] for i in range(len(seg) - 2))
    return out


@dataclass
class RetrievalResult:
    items: List[Tuple[str, float]]
    abstained: bool
    abstention_reason: Optional[str]
    strategy: str
    gate_threshold: Optional[float]
    gate_score: Optional[float]
    diagnostics: Dict[str, Any]


class DenseSVDRetriever:
    """Offline dense semantic retriever using TF-IDF + Truncated SVD (LSA) with L2-normalized cosine."""

    def __init__(self, docs: Sequence[Any], n_components: int = 96, max_vocab: int = 8000) -> None:
        self.docs = list(docs)
        self.doc_ids = [d.entity_id for d in self.docs]
        self.n_docs = len(self.docs)

        doc_tokens: List[Counter] = []
        df: Counter = Counter()
        for d in self.docs:
            text = " ".join([
                d.name, d.name, d.domain_name,
                d.problem_origin, d.core_mechanism, d.known_bottlenecks,
            ])
            cnt = Counter(tokenize_char_word(text))
            doc_tokens.append(cnt)
            for term in cnt:
                df[term] += 1

        # Keep terms with df >= 2 for low-rank SVD stability, plus df == 1 full Latin
        # technical identifiers (len >= 4, e.g. single-entity names like "lightgbm")
        # so unique product/algorithm names are not treated as OOV by the sparse gate.
        vocab_items = [
            (term, freq)
            for term, freq in df.items()
            if (freq >= 2 or bool(re.fullmatch(r"[a-z0-9_+#.-]{4,}", term)))
            and freq <= int(self.n_docs * 0.85)
        ]
        vocab_items.sort(key=lambda x: (-x[1], x[0]))
        vocab_items = vocab_items[:max_vocab]
        self.vocab: Dict[str, int] = {t: idx for idx, (t, _) in enumerate(vocab_items)}
        self.idf = np.zeros(len(self.vocab), dtype=np.float32)
        for term, idx in self.vocab.items():
            self.idf[idx] = math.log((self.n_docs + 1.0) / (df[term] + 1.0)) + 1.0

        mat = np.zeros((self.n_docs, len(self.vocab)), dtype=np.float32)
        for row_idx, cnt in enumerate(doc_tokens):
            for term, tf in cnt.items():
                col = self.vocab.get(term)
                if col is not None:
                    mat[row_idx, col] = (1.0 + math.log(tf)) * self.idf[col]
        norms = np.linalg.norm(mat, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        self.tfidf_norm = mat / norms

        k = min(n_components, max(1, min(mat.shape) - 1))
        u, s, vt = np.linalg.svd(self.tfidf_norm, full_matrices=False)
        self.vt_k = vt[:k, :]
        self.s_k = s[:k]
        doc_dense = u[:, :k] * self.s_k[None, :]
        d_norms = np.linalg.norm(doc_dense, axis=1, keepdims=True)
        d_norms[d_norms == 0] = 1.0
        self.doc_dense = doc_dense / d_norms

    def score_all(self, query: str) -> Dict[str, Tuple[float, float]]:
        """Return {entity_id: (dense_svd_cosine, sparse_tfidf_cosine)}."""
        cnt = Counter(tokenize_char_word(query))
        q_vec = np.zeros(len(self.vocab), dtype=np.float32)
        for term, tf in cnt.items():
            col = self.vocab.get(term)
            if col is not None:
                q_vec[col] = (1.0 + math.log(tf)) * self.idf[col]
        q_norm = float(np.linalg.norm(q_vec))
        if q_norm == 0.0:
            return {eid: (0.0, 0.0) for eid in self.doc_ids}
        q_unit = q_vec / q_norm

        sparse_scores = self.tfidf_norm @ q_unit
        q_dense = self.vt_k @ q_unit
        qd_norm = float(np.linalg.norm(q_dense))
        if qd_norm > 0.0:
            dense_scores = self.doc_dense @ (q_dense / qd_norm)
        else:
            dense_scores = np.zeros(self.n_docs, dtype=np.float32)

        return {
            self.doc_ids[i]: (float(dense_scores[i]), float(sparse_scores[i]))
            for i in range(self.n_docs)
        }


class SharedKnowledgeRetriever:
    """Unified multi-strategy retriever backing both live FastAPI service and evaluation."""

    def __init__(
        self,
        db_path: str,
        docs: Sequence[Any],
        tokenize_fn: Callable[[str], List[str]],
        bm25_search_fn: Callable[[str, int], List[Dict[str, Any]]],
        n_components: int = 96,
    ) -> None:
        self.db_path = db_path
        self.docs = list(docs)
        self.tokenize_fn = tokenize_fn
        self.bm25_search_fn = bm25_search_fn
        self.dense = DenseSVDRetriever(self.docs, n_components=n_components)
        self.neighbors = self._load_graph_neighbors()
        self.is_technical = self._load_technical_flags()
        self.alias_exact_lower: Dict[str, List[str]] = defaultdict(list)
        self.alias_raw_by_entity: Dict[str, Set[str]] = defaultdict(set)
        self.entity_versions: Dict[str, Set[str]] = {}
        self.entity_names_raw: Dict[str, str] = {d.entity_id: d.name for d in self.docs}
        self._load_alias_index()
        self.doc_title_tokens = {
            d.entity_id: set(self.tokenize_fn(d.name)) for d in self.docs
        }
        self.doc_body_tokens = {
            d.entity_id: set(
                self.tokenize_fn(
                    f"{d.domain_name} {d.problem_origin} {d.core_mechanism} {d.known_bottlenecks}"
                )
            )
            for d in self.docs
        }

    def _load_graph_neighbors(self) -> Dict[str, List[str]]:
        conn = sqlite3.connect(self.db_path)
        adj: Dict[str, set] = defaultdict(set)
        try:
            for src, dst in conn.execute(
                "SELECT source_id, target_id FROM entity_relations"
            ).fetchall():
                adj[src].add(dst)
                adj[dst].add(src)
        finally:
            conn.close()
        return {k: sorted(v) for k, v in adj.items()}

    def _load_technical_flags(self) -> Dict[str, bool]:
        conn = sqlite3.connect(self.db_path)
        try:
            flags = {
                row[0]: bool(row[1])
                for row in conn.execute("SELECT id, is_technical FROM entities").fetchall()
            }
        finally:
            conn.close()
        return flags

    def _load_alias_index(self) -> None:
        conn = sqlite3.connect(self.db_path)
        try:
            rows = conn.execute(
                """
                SELECT id, name, aliases_json, problem_origin, core_mechanism, known_bottlenecks
                FROM entities
                WHERE is_technical = 1
                """
            ).fetchall()
        finally:
            conn.close()

        for eid, name, aliases_json, prob, mech, bot in rows:
            candidates: List[str] = []
            if name:
                candidates.append(name.strip())
                head = _extract_primary_head(name)
                if head:
                    candidates.append(head)
            try:
                alias_list = json.loads(aliases_json or "[]")
                if isinstance(alias_list, list):
                    candidates.extend(str(a).strip() for a in alias_list if str(a).strip())
            except json.JSONDecodeError:
                pass

            seen_lower: Set[str] = set()
            for cand in candidates:
                self.alias_raw_by_entity[eid].add(cand)
                low = cand.lower()
                if len(low) >= 2 and low not in seen_lower:
                    seen_lower.add(low)
                    self.alias_exact_lower[low].append(eid)

            # Collect standalone numeric/version tokens present anywhere in this entity
            blob = " ".join(str(x or "") for x in (eid, name, aliases_json, prob, mech, bot))
            self.entity_versions[eid] = set(re.findall(r"(?<![A-Za-z0-9])\d+(?:\.\d+)*(?![A-Za-z0-9])", blob))

    def _check_short_version_conflict(self, q_core: str) -> Optional[str]:
        """Detect short queries pairing a known alias with an unmatched version number.

        Example: "React 19" against alias "ReAct" (which lacks version "19").
        Returns diagnostic reason string if conflicted, else None.
        """
        pairs = _extract_version_pairs(q_core)
        if not pairs:
            return None
        # Only enforce hard homonym/version rejection on concise versioned lookups
        if len(q_core.split()) > 4:
            return None
        for name_tok, ver_tok in pairs:
            matched_eids = self.alias_exact_lower.get(name_tok.lower(), [])
            if not matched_eids:
                continue
            has_matching_version = any(
                ver_tok in self.entity_versions.get(eid, set()) for eid in matched_eids
            )
            if not has_matching_version:
                # Extra confidence if stylized casing differs (e.g. "React" vs "ReAct")
                return f"version_mismatch:{name_tok} {ver_tok}"
        return None

    def _exact_alias_matches(self, q_core: str) -> List[str]:
        """Return technical entity IDs whose exact name/primary-head/alias equals q_core."""
        key = q_core.strip().lower()
        if not key:
            return []
        matched = list(self.alias_exact_lower.get(key, []))
        if not matched:
            return []
        # Prefer exact case match first when stylized mixed-case aliases exist
        def sort_key(eid: str) -> Tuple[int, int, str]:
            raws = self.alias_raw_by_entity.get(eid, set())
            case_exact = 0 if q_core.strip() in raws else 1
            head_exact = 0 if _extract_primary_head(self.entity_names_raw.get(eid, "")).lower() == key else 1
            return (case_exact, head_exact, eid)
        matched.sort(key=sort_key)
        return matched

    def _bm25_scores(self, query: str) -> Dict[str, float]:
        hits = self.bm25_search_fn(query, len(self.docs))
        return {h["entity_id"]: float(h["score"]) for h in hits if h.get("score", 0.0) > 0.0}

    def retrieve(
        self,
        query: str,
        strategy: str = DEFAULT_STRATEGY,
        top_k: int = 5,
        gate_threshold: Optional[float] = None,
        enable_alias_rules: bool = True,
        enable_graph: bool = True,
        enable_rerank: bool = True,
        enable_abstention: bool = True,
    ) -> RetrievalResult:
        """Execute one retrieval strategy with consistent ordering and abstention logic."""
        if strategy not in SUPPORTED_STRATEGIES:
            raise ValueError(f"Unknown strategy: {strategy}")

        bm25_map = self._bm25_scores(query)
        q_core = strip_conversational_wrappers(query) if enable_alias_rules else (query or "").strip()
        dense_map = (
            self.dense.score_all(q_core)
            if strategy in ("dense_svd_semantic", "hybrid_rrf_rerank")
            else {}
        )

        if strategy == "bm25_baseline":
            ranked = sorted(bm25_map.items(), key=lambda x: x[1], reverse=True)
            top = ranked[:top_k]
            max_bm25 = top[0][1] if top else 0.0
            abstained = len(top) == 0
            return RetrievalResult(
                items=top,
                abstained=abstained,
                abstention_reason="no_lexical_match" if abstained else None,
                strategy=strategy,
                gate_threshold=None,
                gate_score=round(max_bm25, 4),
                diagnostics={"max_bm25": round(max_bm25, 4)},
            )

        if strategy == "bm25_graph_1hop":
            seeds = sorted(bm25_map.items(), key=lambda x: x[1], reverse=True)[:5]
            boosted = dict(bm25_map)
            for seed_id, seed_score in seeds:
                for nb in self.neighbors.get(seed_id, []):
                    if self.is_technical.get(nb, False):
                        boosted[nb] = boosted.get(nb, 0.0) + 0.22 * seed_score
            ranked = sorted(boosted.items(), key=lambda x: x[1], reverse=True)
            top = ranked[:top_k]
            max_score = top[0][1] if top else 0.0
            abstained = len(top) == 0
            return RetrievalResult(
                items=top,
                abstained=abstained,
                abstention_reason="no_lexical_match" if abstained else None,
                strategy=strategy,
                gate_threshold=None,
                gate_score=round(max_score, 4),
                diagnostics={"max_bm25_graph": round(max_score, 4)},
            )

        if strategy == "dense_svd_semantic":
            threshold = (
                DEFAULT_DENSE_GATE_THRESHOLD
                if gate_threshold is None
                else float(gate_threshold)
            )
            scores = {
                eid: 0.65 * d_cos + 0.35 * s_cos
                for eid, (d_cos, s_cos) in dense_map.items()
                if self.is_technical.get(eid, False)
            }
            ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
            top = ranked[:top_k]
            max_cos = top[0][1] if top else 0.0
            abstained = enable_abstention and ((not top) or (max_cos < threshold))
            reason = (
                "no_candidate"
                if not top
                else ("below_dense_threshold" if abstained else None)
            )
            return RetrievalResult(
                items=[] if abstained else top,
                abstained=abstained,
                abstention_reason=reason,
                strategy=strategy,
                gate_threshold=threshold if enable_abstention else None,
                gate_score=round(max_cos, 4),
                diagnostics={"max_dense": round(max_cos, 4)},
            )

        # hybrid_rrf_rerank
        threshold = (
            DEFAULT_HYBRID_GATE_THRESHOLD
            if gate_threshold is None
            else float(gate_threshold)
        )

        # Optional general version-conflict check for concise homonym queries (e.g. "React 19" vs "ReAct")
        version_conflict = self._check_short_version_conflict(q_core) if enable_alias_rules else None
        exact_alias_ids = self._exact_alias_matches(q_core) if (enable_alias_rules and not version_conflict) else []

        bm25_tech = [
            (eid, s) for eid, s in bm25_map.items() if self.is_technical.get(eid, False)
        ]
        bm25_tech.sort(key=lambda x: x[1], reverse=True)

        dense_tech = [
            (eid, 0.55 * d_cos + 0.45 * s_cos)
            for eid, (d_cos, s_cos) in dense_map.items()
            if self.is_technical.get(eid, False)
        ]
        dense_tech.sort(key=lambda x: x[1], reverse=True)

        rrf_k = 40.0
        rrf: Dict[str, float] = defaultdict(float)
        for rank, (eid, _) in enumerate(bm25_tech[:30], start=1):
            rrf[eid] += 1.15 / (rrf_k + rank)
        for rank, (eid, _) in enumerate(dense_tech[:30], start=1):
            rrf[eid] += 1.25 / (rrf_k + rank)

        if enable_graph:
            graph_bonus: Dict[str, float] = defaultdict(float)
            for seed_id, _ in bm25_tech[:3]:
                for nb in self.neighbors.get(seed_id, []):
                    if self.is_technical.get(nb, False):
                        graph_bonus[nb] += 1.0
            for seed_id, _ in dense_tech[:3]:
                for nb in self.neighbors.get(seed_id, []):
                    if self.is_technical.get(nb, False):
                        graph_bonus[nb] += 0.8
            graph_ranked = sorted(graph_bonus.items(), key=lambda x: x[1], reverse=True)
            for rank, (eid, _) in enumerate(graph_ranked[:20], start=1):
                rrf[eid] += 0.35 / (rrf_k + rank)

        # Prioritize exact alias/primary-name matches over substring-only hits
        for rank, eid in enumerate(exact_alias_ids, start=1):
            rrf[eid] += 0.15 / rank

        q_tokens = set(self.tokenize_fn(q_core))
        q_latin = {t for t in q_tokens if re.match(r"^[a-z0-9_+#.-]+$", t) and len(t) >= 2}
        max_bm25 = bm25_tech[0][1] if bm25_tech else 0.0
        max_sparse = max((dense_map[e][1] for e, _ in dense_tech[:5]), default=0.0)
        max_dense = max((dense_map[e][0] for e, _ in dense_tech[:5]), default=0.0)

        if enable_rerank:
            reranked: List[Tuple[str, float]] = []
            for eid, base_rrf in sorted(rrf.items(), key=lambda x: x[1], reverse=True)[:20]:
                t_toks = self.doc_title_tokens.get(eid, set())
                b_toks = self.doc_body_tokens.get(eid, set())
                title_cov = len(q_tokens & t_toks) / max(1, len(q_tokens))
                body_cov = len(q_tokens & b_toks) / max(1, len(q_tokens))
                latin_exact = (
                    len(q_latin & (t_toks | b_toks)) / len(q_latin) if q_latin else 0.0
                )
                d_cos, s_cos = dense_map.get(eid, (0.0, 0.0))
                alias_bonus = 1.5 if eid in exact_alias_ids else 0.0
                final_score = (
                    base_rrf * 10.0
                    + 0.45 * title_cov
                    + 0.25 * body_cov
                    + 0.30 * latin_exact
                    + 0.40 * s_cos
                    + 0.20 * d_cos
                    + alias_bonus
                )
                reranked.append((eid, final_score))
            reranked.sort(key=lambda x: x[1], reverse=True)
            top = reranked[:top_k]
        else:
            top = [
                (eid, s * 10.0 + (1.5 if eid in exact_alias_ids else 0.0))
                for eid, s in sorted(rrf.items(), key=lambda x: x[1], reverse=True)[:top_k]
            ]
            top.sort(key=lambda x: x[1], reverse=True)

        top1_eid = top[0][0] if top else ""
        top1_sparse = dense_map.get(top1_eid, (0.0, 0.0))[1]
        top1_bm25 = bm25_map.get(top1_eid, 0.0)

        # Abstention decision:
        #   1) Short homonym/version mismatch -> abstain (prevents "React 19" -> "ReAct")
        #   2) Exact entity name/alias match (with no version conflict) -> pass gate
        #   3) Otherwise check L2-normalized sparse TF-IDF cosine against threshold
        if enable_abstention:
            if not top:
                abstained = True
                reason = "no_candidate"
            elif version_conflict:
                abstained = True
                reason = "version_mismatch"
            elif exact_alias_ids and top1_eid in exact_alias_ids:
                abstained = False
                reason = None
            elif top1_sparse < threshold:
                abstained = True
                reason = "below_sparse_cosine_threshold"
            else:
                abstained = False
                reason = None
        else:
            abstained = False
            reason = None

        return RetrievalResult(
            items=[] if abstained else top,
            abstained=abstained,
            abstention_reason=reason,
            strategy=strategy,
            gate_threshold=threshold if enable_abstention else None,
            gate_score=round(top1_sparse, 4),
            diagnostics={
                "top1_sparse": round(top1_sparse, 4),
                "top1_dense": round(dense_map.get(top1_eid, (0.0, 0.0))[0], 4),
                "top1_bm25": round(top1_bm25, 4),
                "max_bm25": round(max_bm25, 4),
                "max_sparse": round(max_sparse, 4),
                "max_dense": round(max_dense, 4),
                "exact_alias_hit": bool(exact_alias_ids and top1_eid in exact_alias_ids),
                "version_conflict": bool(version_conflict),
                "q_core": q_core,
            },
        )
