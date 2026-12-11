"""Lightweight shared utilities for HydroPlot Skill scripts.

Designed for zero mandatory third-party dependencies: uses PyYAML when
installed and falls back to a minimal pure-stdlib YAML subset parser that
handles all frontmatter, taxonomy, and synonym files in this repository.
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any

try:
    import yaml as _pyyaml  # type: ignore
except ImportError:
    _pyyaml = None

REPO_ROOT = Path(__file__).resolve().parent.parent
REFERENCES_DIR = REPO_ROOT / "references"
CATALOG_DIR = REFERENCES_DIR / "catalog"
RECIPES_DIR = REFERENCES_DIR / "recipes"
IMAGES_DIR = REFERENCES_DIR / "images"
GUIDES_DIR = REFERENCES_DIR / "guides"
TAXONOMY_PATH = REFERENCES_DIR / "taxonomy.yaml"
SYNONYMS_PATH = REFERENCES_DIR / "synonyms.yaml"
JOURNAL_WEIGHTS_PATH = REFERENCES_DIR / "journal_weights.yaml"
CACHE_DIR = REPO_ROOT / ".hydroplot_cache"


def _parse_scalar(raw: str) -> Any:
    val = raw.strip()
    if val == "" or val in ("null", "Null", "NULL", "~"):
        return None
    if val in ("true", "True", "TRUE"):
        return True
    if val in ("false", "False", "FALSE"):
        return False
    if (val.startswith('"') and val.endswith('"')) or (
        val.startswith("'") and val.endswith("'")
    ):
        return val[1:-1]
    if val.startswith("[") and val.endswith("]"):
        inner = val[1:-1].strip()
        if not inner:
            return []
        return [_parse_scalar(item) for item in inner.split(",")]
    try:
        if "." in val:
            return float(val)
        return int(val)
    except ValueError:
        return val


def _strip_inline_comment(line: str) -> str:
    in_single = False
    in_double = False
    for idx, ch in enumerate(line):
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double:
            if idx == 0 or line[idx - 1].isspace():
                return line[:idx].rstrip()
    return line.rstrip()


def _fallback_yaml_load(text: str) -> Any:
    """Minimal indentation-based YAML parser for dicts and lists."""
    raw_lines = [
        _strip_inline_comment(ln)
        for ln in text.splitlines()
    ]
    lines = [ln for ln in raw_lines if ln.strip() != ""]
    if not lines:
        return {}

    def parse_block(idx: int, indent: int) -> tuple[Any, int]:
        first = lines[idx]
        first_indent = len(first) - len(first.lstrip(" "))
        if first_indent < indent:
            return None, idx
        stripped = first.lstrip(" ")
        if stripped.startswith("- "):
            return parse_list(idx, first_indent)
        return parse_dict(idx, first_indent)

    def parse_list(idx: int, indent: int) -> tuple[list[Any], int]:
        items: list[Any] = []
        n = len(lines)
        while idx < n:
            line = lines[idx]
            cur_indent = len(line) - len(line.lstrip(" "))
            if cur_indent < indent:
                break
            stripped = line.lstrip(" ")
            if not stripped.startswith("- ") and stripped != "-":
                break
            rest = stripped[2:].strip() if stripped.startswith("- ") else ""
            idx += 1
            if not rest:
                if idx < n and (len(lines[idx]) - len(lines[idx].lstrip(" "))) > cur_indent:
                    val, idx = parse_block(idx, cur_indent + 1)
                    items.append(val)
                else:
                    items.append(None)
            elif ":" in rest and not (rest.startswith('"') or rest.startswith("'")):
                key, _, val_part = rest.partition(":")
                item_dict: dict[str, Any] = {}
                key = key.strip()
                val_part = val_part.strip()
                if val_part:
                    item_dict[key] = _parse_scalar(val_part)
                elif idx < n and (len(lines[idx]) - len(lines[idx].lstrip(" "))) > cur_indent + 1:
                    sub_val, idx = parse_block(idx, cur_indent + 2)
                    item_dict[key] = sub_val
                else:
                    item_dict[key] = None
                while idx < n:
                    nxt = lines[idx]
                    nxt_indent = len(nxt) - len(nxt.lstrip(" "))
                    if nxt_indent <= cur_indent:
                        break
                    nxt_stripped = nxt.lstrip(" ")
                    if nxt_stripped.startswith("- "):
                        break
                    k2, _, v2 = nxt_stripped.partition(":")
                    k2 = k2.strip()
                    v2 = v2.strip()
                    idx += 1
                    if v2:
                        item_dict[k2] = _parse_scalar(v2)
                    elif idx < n and (len(lines[idx]) - len(lines[idx].lstrip(" "))) > nxt_indent:
                        sub_val, idx = parse_block(idx, nxt_indent + 1)
                        item_dict[k2] = sub_val
                    else:
                        item_dict[k2] = None
                items.append(item_dict)
            else:
                items.append(_parse_scalar(rest))
        return items, idx

    def parse_dict(idx: int, indent: int) -> tuple[dict[str, Any], int]:
        result: dict[str, Any] = {}
        n = len(lines)
        while idx < n:
            line = lines[idx]
            cur_indent = len(line) - len(line.lstrip(" "))
            if cur_indent < indent:
                break
            stripped = line.lstrip(" ")
            if stripped.startswith("- "):
                break
            key, sep, val_part = stripped.partition(":")
            if not sep:
                idx += 1
                continue
            key = key.strip()
            val_part = val_part.strip()
            idx += 1
            if val_part in (">", "|", ">-", "|-"):
                block_lines: list[str] = []
                while idx < n:
                    nxt = lines[idx]
                    nxt_indent = len(nxt) - len(nxt.lstrip(" "))
                    if nxt_indent <= cur_indent:
                        break
                    block_lines.append(nxt.strip())
                    idx += 1
                joiner = " " if val_part.startswith(">") else "\n"
                result[key] = joiner.join(block_lines).strip()
            elif val_part:
                result[key] = _parse_scalar(val_part)
            elif idx < n and (len(lines[idx]) - len(lines[idx].lstrip(" "))) > cur_indent:
                sub_val, idx = parse_block(idx, cur_indent + 1)
                result[key] = sub_val
            else:
                result[key] = None
        return result, idx

    parsed, _ = parse_block(0, 0)
    return parsed


def load_yaml_text(text: str) -> Any:
    if _pyyaml is not None:
        return _pyyaml.safe_load(text) or {}
    return _fallback_yaml_load(text)


def load_yaml_file(path: Path) -> Any:
    return load_yaml_text(path.read_text(encoding="utf-8"))


def parse_frontmatter_markdown(path: Path) -> tuple[dict[str, Any], str]:
    """Parse a catalog markdown file into (frontmatter_dict, body_markdown)."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        raise ValueError(f"Missing YAML frontmatter in {path}")
    parts = text.split("---", 2)
    if len(parts) < 3:
        raise ValueError(f"Unclosed YAML frontmatter in {path}")
    meta = load_yaml_text(parts[1])
    if not isinstance(meta, dict):
        raise ValueError(f"Frontmatter must be a mapping in {path}")
    body = parts[2].strip()
    return meta, body


def load_taxonomy(path: Path = TAXONOMY_PATH) -> dict[str, Any]:
    data = load_yaml_file(path)
    if not isinstance(data, dict):
        raise ValueError(f"Invalid taxonomy file: {path}")
    return data


def load_synonyms(path: Path = SYNONYMS_PATH) -> list[dict[str, Any]]:
    data = load_yaml_file(path)
    if not isinstance(data, dict):
        return []
    groups = data.get("groups", [])
    return groups if isinstance(groups, list) else []


def load_journal_weights(path: Path = JOURNAL_WEIGHTS_PATH) -> tuple[float, dict[str, float]]:
    """Return (default_weight, {journal_lower: weight}) from references/journal_weights.yaml."""
    if not path.exists():
        return 0.60, {}
    data = load_yaml_file(path)
    if not isinstance(data, dict):
        return 0.60, {}
    default_w = float(data.get("default_weight", 0.60))
    mapping: dict[str, float] = {}
    tiers = data.get("tiers") or {}
    if isinstance(tiers, dict):
        for tier_spec in tiers.values():
            if not isinstance(tier_spec, dict):
                continue
            w = float(tier_spec.get("weight", default_w))
            for j in ensure_list(tier_spec.get("journals")):
                mapping[j.strip().lower()] = w
    return default_w, mapping


def load_all_catalog_entries(catalog_dir: Path = CATALOG_DIR) -> list[dict[str, Any]]:
    """Load all catalog markdown files sorted by filename."""
    entries: list[dict[str, Any]] = []
    if not catalog_dir.exists():
        return entries
    for md_path in sorted(catalog_dir.glob("*.md")):
        meta, body = parse_frontmatter_markdown(md_path)
        entry = dict(meta)
        entry["_body"] = body
        entry["_catalog_path"] = str(md_path.relative_to(REPO_ROOT)).replace("\\", "/")
        entry["_abs_path"] = str(md_path)
        entries.append(entry)
    return entries


_EN_TOKEN_RE = re.compile(r"[a-z0-9]+(?:[-_][a-z0-9]+)*")
_ZH_RUN_RE = re.compile(r"[\u4e00-\u9fff]+")


def tokenize(text: str) -> list[str]:
    """Bilingual tokenizer supporting English words, hyphenated terms, and CJK bigrams."""
    if not text:
        return []
    lowered = text.lower()
    tokens: list[str] = []

    for match in _EN_TOKEN_RE.findall(lowered):
        tokens.append(match)
        if "-" in match or "_" in match:
            for part in re.split(r"[-_]+", match):
                if part and part != match:
                    tokens.append(part)

    for run in _ZH_RUN_RE.findall(lowered):
        if len(run) <= 4:
            tokens.append(run)
        if len(run) >= 2:
            for i in range(len(run) - 1):
                tokens.append(run[i : i + 2])
            if len(run) >= 3:
                for i in range(len(run) - 2):
                    tokens.append(run[i : i + 3])
        else:
            tokens.append(run)

    return tokens


def compute_catalog_fingerprint(
    catalog_dir: Path = CATALOG_DIR,
    taxonomy_path: Path = TAXONOMY_PATH,
    synonyms_path: Path = SYNONYMS_PATH,
) -> str:
    """Compute a fast fingerprint for index staleness detection."""
    h = hashlib.sha256()
    paths: list[Path] = []
    if catalog_dir.exists():
        paths.extend(sorted(catalog_dir.glob("*.md")))
    if taxonomy_path.exists():
        paths.append(taxonomy_path)
    if synonyms_path.exists():
        paths.append(synonyms_path)
    for p in paths:
        stat = p.stat()
        h.update(f"{p.name}:{stat.st_mtime_ns}:{stat.st_size};".encode("utf-8"))
    return h.hexdigest()


def ensure_list(val: Any) -> list[str]:
    if val is None:
        return []
    if isinstance(val, list):
        return [str(v) for v in val if v is not None]
    return [str(val)]
