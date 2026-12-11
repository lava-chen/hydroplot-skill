#!/usr/bin/env python3
"""Capability-aware deterministic search engine for HydroPlot Skill.

Supports:
- Structured field matching (type, purpose, domain, data, capability, layout, status)
- SQLite FTS5 + BM25 full-text search with automatic pure-Python BM25 fallback
- Bilingual (EN/ZH) synonym expansion from references/synonyms.yaml
- Capability-aware reranking with configurable weights and incompatibility detection
- Automatic index staleness detection and rebuild

Zero mandatory third-party dependencies (runs on Python stdlib alone).
"""

from __future__ import annotations

import argparse
import json
import math
import sqlite3
import sys
from collections import Counter
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from _common import (
    CACHE_DIR,
    CATALOG_DIR,
    JOURNAL_WEIGHTS_PATH,
    REPO_ROOT,
    SYNONYMS_PATH,
    TAXONOMY_PATH,
    compute_catalog_fingerprint,
    ensure_list,
    load_all_catalog_entries,
    load_journal_weights,
    load_synonyms,
    tokenize,
)

DEFAULT_WEIGHTS: dict[str, float] = {
    "text_bm25": 0.28,
    "purpose_match": 0.22,
    "data_compatibility": 0.18,
    "capability_coverage": 0.17,
    "type_layout_match": 0.08,
    "journal_authority": 0.04,
    "recipe_reusability": 0.03,
    "incompatibility_penalty": 0.35,
}

# Mapping from data_structure tags to known incompatible limitations
DATA_LIMITATION_CONFLICTS: dict[str, set[str]] = {
    "unpaired": {"unsuitable-for-unpaired-data"},
    "irregular-swath": {"unsuitable-for-irregular-swath-without-regridding"},
    "small-sample": {"unsuitable-for-small-sample-kde"},
    "negative-correlation": {"unsuitable-for-negative-correlation-without-semicircle"},
}


def has_fts5_support() -> bool:
    try:
        conn = sqlite3.connect(":memory:")
        conn.execute("CREATE VIRTUAL TABLE _fts_test USING fts5(content)")
        conn.close()
        return True
    except sqlite3.OperationalError:
        return False


def _entry_text_fields(entry: dict[str, Any]) -> dict[str, str]:
    return {
        "title": f"{entry.get('title', '')} {entry.get('title_zh', '')}",
        "keywords": " ".join(ensure_list(entry.get("keywords"))),
        "structured": " ".join(
            ensure_list(entry.get("types"))
            + ensure_list(entry.get("purposes"))
            + ensure_list(entry.get("domains"))
            + ensure_list(entry.get("data_structure"))
            + ensure_list(entry.get("layout"))
            + ensure_list(entry.get("elements"))
            + ensure_list(entry.get("capabilities"))
            + ensure_list(entry.get("requirements"))
        ),
        "body": str(entry.get("_body", "")),
    }


def _tokenized_string(text: str) -> str:
    return " ".join(tokenize(text))


def build_sqlite_index(
    entries: list[dict[str, Any]],
    fingerprint: str,
    db_path: Path,
    use_fts5: bool = True,
) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(str(db_path))
    try:
        conn.execute("CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT)")
        conn.execute("INSERT INTO meta (key, value) VALUES ('fingerprint', ?)", (fingerprint,))
        conn.execute(
            "INSERT INTO meta (key, value) VALUES ('fts5', ?)",
            ("1" if use_fts5 else "0",),
        )
        conn.execute(
            """
            CREATE TABLE entries (
                id TEXT PRIMARY KEY,
                payload_json TEXT NOT NULL,
                title_tokens TEXT NOT NULL,
                keywords_tokens TEXT NOT NULL,
                structured_tokens TEXT NOT NULL,
                body_tokens TEXT NOT NULL
            )
            """
        )
        if use_fts5:
            conn.execute(
                """
                CREATE VIRTUAL TABLE entries_fts USING fts5(
                    id UNINDEXED,
                    title_tokens,
                    keywords_tokens,
                    structured_tokens,
                    body_tokens,
                    tokenize='unicode61'
                )
                """
            )
        for entry in entries:
            fields = _entry_text_fields(entry)
            t_tok = _tokenized_string(fields["title"])
            k_tok = _tokenized_string(fields["keywords"])
            s_tok = _tokenized_string(fields["structured"])
            b_tok = _tokenized_string(fields["body"])
            eid = str(entry["id"])
            conn.execute(
                "INSERT INTO entries VALUES (?, ?, ?, ?, ?, ?)",
                (eid, json.dumps(entry, ensure_ascii=False), t_tok, k_tok, s_tok, b_tok),
            )
            if use_fts5:
                conn.execute(
                    "INSERT INTO entries_fts VALUES (?, ?, ?, ?, ?)",
                    (eid, t_tok, k_tok, s_tok, b_tok),
                )
        conn.commit()
    finally:
        conn.close()


def ensure_index_fresh(
    catalog_dir: Path = CATALOG_DIR,
    taxonomy_path: Path = TAXONOMY_PATH,
    synonyms_path: Path = SYNONYMS_PATH,
    db_path: Path | None = None,
    use_fts5: bool = True,
) -> tuple[Path, list[dict[str, Any]], bool]:
    """Ensure SQLite index matches current catalog files; rebuild if stale."""
    actual_fts5 = use_fts5 and has_fts5_support()
    if db_path is None:
        db_path = CACHE_DIR / "index.sqlite"
    fingerprint = compute_catalog_fingerprint(catalog_dir, taxonomy_path, synonyms_path)

    needs_rebuild = True
    entries: list[dict[str, Any]] = []
    if db_path.exists():
        try:
            conn = sqlite3.connect(str(db_path))
            row_fp = conn.execute(
                "SELECT value FROM meta WHERE key = 'fingerprint'"
            ).fetchone()
            row_fts = conn.execute(
                "SELECT value FROM meta WHERE key = 'fts5'"
            ).fetchone()
            if (
                row_fp
                and row_fp[0] == fingerprint
                and row_fts
                and row_fts[0] == ("1" if actual_fts5 else "0")
            ):
                rows = conn.execute("SELECT payload_json FROM entries ORDER BY id").fetchall()
                entries = [json.loads(r[0]) for r in rows]
                needs_rebuild = False
            conn.close()
        except sqlite3.Error:
            needs_rebuild = True

    if needs_rebuild:
        entries = load_all_catalog_entries(catalog_dir)
        build_sqlite_index(entries, fingerprint, db_path, use_fts5=actual_fts5)

    return db_path, entries, actual_fts5


def expand_query_with_synonyms(
    query: str,
    synonym_groups: list[dict[str, Any]],
) -> tuple[list[str], list[str], list[str]]:
    """Return (base_tokens, expanded_tokens, matched_phrases)."""
    q_lower = query.lower().strip()
    base_tokens = tokenize(q_lower)
    expanded: list[str] = list(base_tokens)
    matched_phrases: list[str] = []

    if not q_lower:
        return base_tokens, expanded, matched_phrases

    base_set = set(base_tokens)
    for group in synonym_groups:
        terms = [str(t).lower() for t in group.get("terms", [])]
        hit = False
        for term in terms:
            if term in q_lower:
                hit = True
                matched_phrases.append(term)
                break
            term_tokens = tokenize(term)
            if term_tokens and all(tt in base_set for tt in term_tokens):
                hit = True
                matched_phrases.append(term)
                break
        if hit:
            for term in terms:
                expanded.extend(tokenize(term))

    # Deduplicate while preserving order
    seen: set[str] = set()
    unique_expanded: list[str] = []
    for tok in expanded:
        if tok not in seen:
            seen.add(tok)
            unique_expanded.append(tok)

    return base_tokens, unique_expanded, matched_phrases


def _bm25_fts5_scores(
    db_path: Path,
    query_tokens: list[str],
) -> dict[str, float]:
    if not query_tokens:
        return {}
    safe_terms = [t.replace('"', "") for t in query_tokens if t.strip()]
    if not safe_terms:
        return {}
    fts_query = " OR ".join(f'"{t}"' for t in safe_terms[:40])
    conn = sqlite3.connect(str(db_path))
    try:
        # Column weights: title=4.0, keywords=3.0, structured=2.5, body=1.0
        rows = conn.execute(
            """
            SELECT id, bm25(entries_fts, 4.0, 3.0, 2.5, 1.0) AS score
            FROM entries_fts
            WHERE entries_fts MATCH ?
            """,
            (fts_query,),
        ).fetchall()
    except sqlite3.OperationalError:
        rows = []
    finally:
        conn.close()

    if not rows:
        return {}
    # SQLite bm25 returns negative values (more negative = more relevant)
    raw = {str(r[0]): max(0.0, -float(r[1])) for r in rows}
    max_val = max(raw.values()) if raw else 1.0
    if max_val <= 0:
        return {k: 0.0 for k in raw}
    return {k: v / max_val for k, v in raw.items()}


def _bm25_python_scores(
    entries: list[dict[str, Any]],
    query_tokens: list[str],
    k1: float = 1.5,
    b: float = 0.75,
) -> dict[str, float]:
    """Pure-Python BM25 fallback when SQLite FTS5 is unavailable or disabled."""
    if not query_tokens or not entries:
        return {}
    docs: dict[str, list[str]] = {}
    df: Counter[str] = Counter()
    for entry in entries:
        fields = _entry_text_fields(entry)
        # Replicate field weighting by repeating high-value fields
        toks = (
            tokenize(fields["title"]) * 3
            + tokenize(fields["keywords"]) * 2
            + tokenize(fields["structured"]) * 2
            + tokenize(fields["body"])
        )
        eid = str(entry["id"])
        docs[eid] = toks
        for unique_t in set(toks):
            df[unique_t] += 1

    n_docs = len(docs)
    avgdl = sum(len(t) for t in docs.values()) / max(1, n_docs)
    q_unique = list(dict.fromkeys(query_tokens))

    raw: dict[str, float] = {}
    for eid, toks in docs.items():
        tf = Counter(toks)
        dl = len(toks)
        score = 0.0
        for qt in q_unique:
            freq = tf.get(qt, 0)
            if freq == 0:
                continue
            doc_freq = df.get(qt, 0)
            idf = math.log(1.0 + (n_docs - doc_freq + 0.5) / (doc_freq + 0.5))
            denom = freq + k1 * (1.0 - b + b * dl / max(1.0, avgdl))
            score += idf * (freq * (k1 + 1.0)) / max(1e-9, denom)
        if score > 0:
            raw[eid] = score

    if not raw:
        return {}
    max_val = max(raw.values())
    return {k: v / max_val for k, v in raw.items()}


def _keyword_overlap_scores(
    entries: list[dict[str, Any]],
    query_tokens: list[str],
) -> dict[str, float]:
    """Simple keyword overlap baseline for retrieval ablation experiments."""
    if not query_tokens:
        return {}
    q_set = set(query_tokens)
    scores: dict[str, float] = {}
    for entry in entries:
        fields = _entry_text_fields(entry)
        doc_tokens = set(
            tokenize(fields["title"])
            + tokenize(fields["keywords"])
            + tokenize(fields["structured"])
            + tokenize(fields["body"])
        )
        overlap = len(q_set & doc_tokens)
        if overlap > 0:
            scores[str(entry["id"])] = overlap / max(1, len(q_set))
    return scores


def _phrase_bonus(entry: dict[str, Any], query: str, matched_phrases: list[str]) -> float:
    if not query.strip():
        return 0.0
    haystack = (
        f"{entry.get('title', '')} {entry.get('title_zh', '')} "
        f"{' '.join(ensure_list(entry.get('keywords')))}"
    ).lower()
    q_lower = query.lower().strip()
    if q_lower in haystack:
        return 0.15
    hits = sum(1 for p in matched_phrases if p in haystack)
    return min(0.12, hits * 0.04)


def search_catalog(
    *,
    query: str = "",
    types: list[str] | None = None,
    purposes: list[str] | None = None,
    domains: list[str] | None = None,
    data_structures: list[str] | None = None,
    capabilities: list[str] | None = None,
    layouts: list[str] | None = None,
    status: str | None = None,
    strict: bool = False,
    top_k: int = 5,
    min_score: float = 0.05,
    mode: str = "capability_aware",
    weights: dict[str, float] | None = None,
    use_fts5: bool = True,
    catalog_dir: Path = CATALOG_DIR,
    taxonomy_path: Path = TAXONOMY_PATH,
    synonyms_path: Path = SYNONYMS_PATH,
    db_path: Path | None = None,
) -> dict[str, Any]:
    """Execute deterministic search and return structured results."""
    w = dict(DEFAULT_WEIGHTS)
    if weights:
        w.update(weights)

    types = [t.lower() for t in (types or [])]
    purposes = [p.lower() for p in (purposes or [])]
    domains = [d.lower() for d in (domains or [])]
    data_structures = [d.lower() for d in (data_structures or [])]
    capabilities = [c.lower() for c in (capabilities or [])]
    layouts = [l.lower() for l in (layouts or [])]

    db_path, entries, fts5_active = ensure_index_fresh(
        catalog_dir=catalog_dir,
        taxonomy_path=taxonomy_path,
        synonyms_path=synonyms_path,
        db_path=db_path,
        use_fts5=use_fts5,
    )
    synonym_groups = load_synonyms(synonyms_path)
    default_journal_w, journal_w_map = load_journal_weights(JOURNAL_WEIGHTS_PATH)
    base_tokens, expanded_tokens, matched_phrases = expand_query_with_synonyms(
        query, synonym_groups
    )

    # Choose lexical scoring tokens based on retrieval mode
    use_synonyms = mode in ("bm25_struct_syn", "capability_aware")
    active_tokens = expanded_tokens if use_synonyms else base_tokens

    if mode == "keyword":
        lexical_scores = _keyword_overlap_scores(entries, active_tokens)
    else:
        if fts5_active:
            lexical_scores = _bm25_fts5_scores(db_path, active_tokens)
        else:
            lexical_scores = _bm25_python_scores(entries, active_tokens)

    has_structured_query = any(
        [types, purposes, domains, data_structures, capabilities, layouts, status]
    )

    results: list[dict[str, Any]] = []
    for entry in entries:
        eid = str(entry["id"])
        e_types = {t.lower() for t in ensure_list(entry.get("types"))}
        e_purposes = {p.lower() for p in ensure_list(entry.get("purposes"))}
        e_domains = {d.lower() for d in ensure_list(entry.get("domains"))}
        e_data = {d.lower() for d in ensure_list(entry.get("data_structure"))}
        e_caps = {c.lower() for c in ensure_list(entry.get("capabilities"))}
        e_layouts = {l.lower() for l in ensure_list(entry.get("layout"))}
        e_reqs = ensure_list(entry.get("requirements"))
        e_lims = {l.lower() for l in ensure_list(entry.get("limitations"))}
        e_status = str(entry.get("recipe_status", "pending")).lower()

        if status and e_status != status.lower():
            continue

        # Detect incompatibilities
        incompatibilities: list[str] = []
        for ds in data_structures:
            conflicts = DATA_LIMITATION_CONFLICTS.get(ds, set())
            for lim in conflicts & e_lims:
                incompatibilities.append(f"data '{ds}' conflicts with limitation '{lim}'")
        if data_structures and not (set(data_structures) & e_data):
            # Check whether paired observations are required but not supplied
            if "paired-numeric-observations" in e_reqs and "paired-observations" not in data_structures:
                incompatibilities.append(
                    "requires 'paired-numeric-observations' not indicated by requested data structure"
                )

        if strict:
            if types and not (set(types) & e_types):
                continue
            if purposes and not (set(purposes) & e_purposes):
                continue
            if domains and not (set(domains) & e_domains):
                continue
            if data_structures and not (set(data_structures) & e_data):
                continue
            if capabilities and not set(capabilities).issubset(e_caps):
                continue
            if layouts and not (set(layouts) & e_layouts):
                continue
            if incompatibilities:
                continue

        lex = lexical_scores.get(eid, 0.0)
        # Penalize incidental single-word hits on long out-of-domain queries
        if lex > 0.0 and base_tokens:
            fields = _entry_text_fields(entry)
            doc_tok_set = set(
                tokenize(fields["title"])
                + tokenize(fields["keywords"])
                + tokenize(fields["structured"])
                + tokenize(fields["body"])
            )
            base_unique = set(base_tokens)
            base_cov = len(base_unique & doc_tok_set) / max(1, len(base_unique))
            exp_unique = set(active_tokens)
            exp_cov = len(exp_unique & doc_tok_set) / max(1, len(exp_unique))
            cov = max(base_cov, exp_cov)
            if len(base_unique) >= 4 and len(base_unique & doc_tok_set) <= 1 and not matched_phrases:
                lex = 0.0
            else:
                lex = lex * (0.45 + 0.55 * min(1.0, cov * 1.5))
        p_bonus = _phrase_bonus(entry, query, matched_phrases) if use_synonyms else 0.0
        text_score = min(1.0, lex + p_bonus)

        # Structured match sub-scores
        purpose_score = (
            len(set(purposes) & e_purposes) / len(purposes) if purposes else 0.0
        )
        data_score = (
            len(set(data_structures) & e_data) / len(data_structures)
            if data_structures
            else 0.0
        )
        cap_matched = sorted(set(capabilities) & e_caps)
        cap_missing = sorted(set(capabilities) - e_caps)
        cap_score = len(cap_matched) / len(capabilities) if capabilities else 0.0

        type_layout_hits = 0.0
        type_layout_denom = 0.0
        if types:
            type_layout_hits += len(set(types) & e_types) / len(types)
            type_layout_denom += 1.0
        if layouts:
            type_layout_hits += len(set(layouts) & e_layouts) / len(layouts)
            type_layout_denom += 1.0
        if domains:
            type_layout_hits += len(set(domains) & e_domains) / len(domains)
            type_layout_denom += 1.0
        type_layout_score = (
            type_layout_hits / type_layout_denom if type_layout_denom > 0 else 0.0
        )

        # Reusability & journal authority quality factors (bounded and relevance-gated)
        reusability_raw = {"verified": 1.0, "implemented": 0.6, "pending": 0.2}.get(
            e_status, 0.2
        )
        source_dict = entry.get("source") if isinstance(entry.get("source"), dict) else {}
        journal_name = str(source_dict.get("journal") or "").strip()
        journal_w = journal_w_map.get(journal_name.lower(), default_journal_w)

        # Compute final score according to mode
        if mode in ("keyword", "bm25"):
            final_score = text_score
        elif mode in ("bm25_struct", "bm25_struct_syn"):
            struct_parts = []
            if purposes:
                struct_parts.append(purpose_score)
            if data_structures:
                struct_parts.append(data_score)
            if types or layouts or domains:
                struct_parts.append(type_layout_score)
            if capabilities:
                struct_parts.append(cap_score)
            struct_avg = sum(struct_parts) / len(struct_parts) if struct_parts else 0.0
            if query.strip() and struct_parts:
                final_score = 0.55 * text_score + 0.45 * struct_avg
            elif struct_parts:
                final_score = struct_avg
            else:
                final_score = text_score
        else:
            # capability_aware: dynamic weight normalization across active signals
            weighted_sum = 0.0
            active_weight = 0.0

            if query.strip():
                weighted_sum += w["text_bm25"] * text_score
                active_weight += w["text_bm25"]
            if purposes:
                weighted_sum += w["purpose_match"] * purpose_score
                active_weight += w["purpose_match"]
            if data_structures:
                weighted_sum += w["data_compatibility"] * data_score
                active_weight += w["data_compatibility"]
            if capabilities:
                weighted_sum += w["capability_coverage"] * cap_score
                active_weight += w["capability_coverage"]
            if types or layouts or domains:
                weighted_sum += w["type_layout_match"] * type_layout_score
                active_weight += w["type_layout_match"]

            base_relevance = (weighted_sum / active_weight) if active_weight > 0 else 0.0

            # Never let a flagship journal or verified recipe outrank a more relevant/compatible chart:
            # quality priors (journal authority + recipe reusability) only modulate base_relevance.
            quality_share = w["recipe_reusability"] + w["journal_authority"]
            if base_relevance > 0.0:
                final_score = (
                    base_relevance * (1.0 - quality_share)
                    + base_relevance * reusability_raw * w["recipe_reusability"]
                    + base_relevance * journal_w * w["journal_authority"]
                )
            else:
                final_score = 0.0

            if incompatibilities and final_score > 0.0:
                final_score = max(
                    0.0, final_score * (1.0 - w["incompatibility_penalty"])
                )

        if not query.strip() and not has_structured_query:
            final_score = 1.0

        if final_score < min_score:
            continue

        match_reasons: list[str] = []
        if text_score > 0:
            match_reasons.append(f"text_relevance={text_score:.2f}")
        if purposes and purpose_score > 0:
            match_reasons.append(
                f"purposes={sorted(set(purposes) & e_purposes)}"
            )
        if data_structures and data_score > 0:
            match_reasons.append(
                f"data_structure={sorted(set(data_structures) & e_data)}"
            )
        if types and (set(types) & e_types):
            match_reasons.append(f"types={sorted(set(types) & e_types)}")
        if domains and (set(domains) & e_domains):
            match_reasons.append(f"domains={sorted(set(domains) & e_domains)}")
        if layouts and (set(layouts) & e_layouts):
            match_reasons.append(f"layout={sorted(set(layouts) & e_layouts)}")
        if cap_matched:
            match_reasons.append(f"capabilities={cap_matched}")
        if journal_name:
            match_reasons.append(f"journal={journal_name} (w={journal_w:.2f})")

        results.append(
            {
                "id": eid,
                "title": entry.get("title", ""),
                "title_zh": entry.get("title_zh", ""),
                "score": round(final_score, 4),
                "journal": journal_name,
                "journal_weight": round(journal_w, 3),
                "match_reasons": match_reasons,
                "capability_coverage": {
                    "requested": capabilities,
                    "matched": cap_matched,
                    "missing": cap_missing,
                    "ratio": round(cap_score, 4) if capabilities else None,
                    "available": sorted(e_caps),
                },
                "requirements": e_reqs,
                "limitations": sorted(e_lims),
                "incompatibilities": incompatibilities,
                "image": entry.get("image"),
                "source_url": (entry.get("source") or {}).get("url"),
                "catalog_path": entry.get("_catalog_path"),
                "recipe_path": entry.get("recipe"),
                "recipe_status": entry.get("recipe_status", "pending"),
            }
        )

    results.sort(key=lambda r: (-r["score"], r["id"]))
    results = results[:top_k]

    return {
        "query": query,
        "mode": mode,
        "engine": "sqlite-fts5" if fts5_active else "python-bm25",
        "filters": {
            "types": types,
            "purposes": purposes,
            "domains": domains,
            "data_structures": data_structures,
            "capabilities": capabilities,
            "layouts": layouts,
            "status": status,
            "strict": strict,
        },
        "expanded_tokens_count": len(expanded_tokens),
        "total_returned": len(results),
        "results": results,
    }


def _format_text(payload: dict[str, Any]) -> str:
    lines = [
        f"HydroPlot Search | mode={payload['mode']} | engine={payload['engine']} | returned={payload['total_returned']}"
    ]
    if not payload["results"]:
        lines.append("No matching catalog entries found. Consider plotting with general skills or broadening filters.")
        return "\n".join(lines)
    for idx, item in enumerate(payload["results"], start=1):
        lines.append(
            f"\n[{idx}] {item['id']} (score={item['score']:.3f}, status={item['recipe_status']})"
        )
        lines.append(f"    Title: {item['title']} / {item['title_zh']}")
        lines.append(f"    Catalog: {item['catalog_path']}")
        lines.append(f"    Recipe:  {item['recipe_path'] or 'N/A'}")
        lines.append(f"    Image:   {item['image'] or item['source_url'] or 'N/A'}")
        if item["match_reasons"]:
            lines.append(f"    Matched: {', '.join(item['match_reasons'])}")
        if item["incompatibilities"]:
            lines.append(f"    WARNING: {'; '.join(item['incompatibilities'])}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Capability-aware search for HydroPlot Skill reference figures & recipes."
    )
    parser.add_argument("--query", "-q", default="", help="Free-text query (EN or ZH)")
    parser.add_argument("--type", dest="types", action="append", help="Chart type filter (repeatable)")
    parser.add_argument("--purpose", dest="purposes", action="append", help="Scientific purpose filter (repeatable)")
    parser.add_argument("--domain", dest="domains", action="append", help="Domain filter (repeatable)")
    parser.add_argument("--data", dest="data_structures", action="append", help="Data structure filter (repeatable)")
    parser.add_argument("--capability", dest="capabilities", action="append", help="Required capability (repeatable)")
    parser.add_argument("--layout", dest="layouts", action="append", help="Layout filter (repeatable)")
    parser.add_argument("--status", choices=["pending", "implemented", "verified"], help="Recipe status filter")
    parser.add_argument("--strict", action="store_true", help="Require exact match on all provided structured filters")
    parser.add_argument("--top-k", type=int, default=5, help="Maximum number of candidates to return")
    parser.add_argument("--min-score", type=float, default=0.05, help="Minimum relevance score threshold")
    parser.add_argument(
        "--mode",
        choices=["keyword", "bm25", "bm25_struct", "bm25_struct_syn", "capability_aware"],
        default="capability_aware",
        help="Retrieval scoring mode",
    )
    parser.add_argument("--weights-file", type=Path, help="Optional JSON file overriding ranking weights")
    parser.add_argument("--no-fts5", action="store_true", help="Force pure-Python BM25 fallback")
    parser.add_argument("--format", choices=["json", "text"], default="text", help="Output format")

    args = parser.parse_args(argv)
    weights = None
    if args.weights_file:
        weights = json.loads(args.weights_file.read_text(encoding="utf-8"))

    payload = search_catalog(
        query=args.query,
        types=args.types,
        purposes=args.purposes,
        domains=args.domains,
        data_structures=args.data_structures,
        capabilities=args.capabilities,
        layouts=args.layouts,
        status=args.status,
        strict=args.strict,
        top_k=args.top_k,
        min_score=args.min_score,
        mode=args.mode,
        weights=weights,
        use_fts5=not args.no_fts5,
    )

    if args.format == "json":
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(_format_text(payload))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
