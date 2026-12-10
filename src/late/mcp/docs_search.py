from __future__ import annotations

import re
from datetime import datetime, timedelta

import httpx

from late.mcp.user_agent import mcp_user_agent

DOCS_URL = "https://docs.zernio.com/llms-full.txt"
_CACHE_KEY = "docs"
_CACHE_TTL = timedelta(hours=24)
_MAX_SECTION_CHARS = 1500

docs_cache: dict[str, tuple[str, datetime]] = {}


def get_docs_content() -> str:
    if _CACHE_KEY in docs_cache:
        content, cached_at = docs_cache[_CACHE_KEY]
        if datetime.now() - cached_at < _CACHE_TTL:
            return content
    try:
        response = httpx.get(
            DOCS_URL, headers={"User-Agent": mcp_user_agent()}, timeout=30.0
        )
        response.raise_for_status()
        content = response.text
        docs_cache[_CACHE_KEY] = (content, datetime.now())
        return content
    except Exception as e:
        if _CACHE_KEY in docs_cache:
            return docs_cache[_CACHE_KEY][0]
        raise RuntimeError(f"Failed to fetch documentation: {e}") from e


def _section_score(section: str, *, query: str, terms: list[str]) -> int:
    section_lower = section.lower()
    first_line = section.split("\n")[0].lower()
    score = 100 if query in section_lower else 0
    for term in terms:
        if term in section_lower:
            score += 30 if term in first_line else 10
    return score


def search_docs(content: str, query: str, max_results: int = 5) -> list[dict[str, str]]:
    query_lower = query.lower()
    terms = query_lower.split()
    scored: list[tuple[int, str, str]] = []
    for section in re.split(r"\n(?=#{1,3} )", content):
        if not section.strip():
            continue
        score = _section_score(section, query=query_lower, terms=terms)
        if score > 0:
            lines = section.strip().split("\n")
            title = lines[0].lstrip("#").strip() if lines else "Untitled"
            scored.append((score, title, section.strip()))
    scored.sort(key=lambda x: x[0], reverse=True)
    results = []
    for score, title, text in scored[:max_results]:
        if len(text) > _MAX_SECTION_CHARS:
            text = text[:_MAX_SECTION_CHARS] + "\n...(truncated)"
        results.append({"title": title, "content": text, "relevance": str(score)})
    return results


def docs_search_answer(query: str) -> str:
    try:
        results = search_docs(get_docs_content(), query)
    except Exception as e:
        return f"❌ Failed to search documentation: {e}"
    if not results:
        return f"No documentation found for '{query}'. Try different search terms."
    lines = [f"Found {len(results)} relevant section(s) for '{query}':\n"]
    for i, result in enumerate(results, 1):
        lines.append(f"--- Result {i}: {result['title']} ---")
        lines.append(result["content"])
        lines.append("")
    return "\n".join(lines)
