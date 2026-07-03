import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List


KNOWLEDGE_BASE_DIR = Path(__file__).parent / "knowledge_base"
ROOT_VOUCHER_FAQ = Path(__file__).parent.parent / "voucher_faq.md"
TOKEN_PATTERN = re.compile(r"[a-z0-9]+")


@dataclass(frozen=True)
class RagResult:
    answer: str
    source: str | None
    score: int


@dataclass(frozen=True)
class KnowledgeChunk:
    title: str
    body: str
    source: str
    tokens: set[str]


def answer_voucher_question(question: str) -> RagResult:
    """Answer from approved local voucher documents using simple retrieval."""

    query_tokens = _tokenize(question)
    if not query_tokens:
        return RagResult(
            answer="Please ask a voucher support question after /ask.",
            source=None,
            score=0,
        )

    chunks = list(_load_knowledge_chunks())
    ranked_chunks = sorted(
        ((len(query_tokens & chunk.tokens), chunk) for chunk in chunks),
        key=lambda item: item[0],
        reverse=True,
    )

    if not ranked_chunks or ranked_chunks[0][0] == 0:
        return RagResult(
            answer=(
                "I could not find this in the approved voucher support documents. "
                "Please verify manually."
            ),
            source=None,
            score=0,
        )

    score, chunk = ranked_chunks[0]
    return RagResult(
        answer=f"{chunk.title}\n\n{chunk.body}",
        source=chunk.source,
        score=score,
    )


def format_rag_response(result: RagResult) -> str:
    if result.source is None:
        return result.answer

    return f"{result.answer}\n\nSource: {result.source}"


def _load_knowledge_chunks() -> Iterable[KnowledgeChunk]:
    for file_path in sorted(KNOWLEDGE_BASE_DIR.glob("*.md")):
        yield from _parse_markdown_file(file_path)

    if ROOT_VOUCHER_FAQ.exists():
        yield from _parse_markdown_file(ROOT_VOUCHER_FAQ)


def _parse_markdown_file(file_path: Path) -> List[KnowledgeChunk]:
    text = file_path.read_text(encoding="utf-8")
    chunks: List[KnowledgeChunk] = []
    current_title = None
    current_body: list[str] = []

    for line in text.splitlines():
        if line.startswith("## "):
            if current_title and current_body:
                chunks.append(_build_chunk(current_title, current_body, file_path.name))
            current_title = line.removeprefix("## ").strip()
            current_body = []
            continue

        if current_title and line.strip():
            current_body.append(line.strip())

    if current_title and current_body:
        chunks.append(_build_chunk(current_title, current_body, file_path.name))

    return chunks


def _build_chunk(title: str, body: list[str], source: str) -> KnowledgeChunk:
    body_text = " ".join(body)
    return KnowledgeChunk(
        title=title,
        body=body_text,
        source=source,
        tokens=_tokenize(f"{title} {body_text}"),
    )


def _tokenize(text: str) -> set[str]:
    stop_words = {
        "a",
        "an",
        "and",
        "are",
        "for",
        "how",
        "is",
        "it",
        "of",
        "or",
        "the",
        "to",
        "what",
        "which",
    }
    return {
        token
        for token in TOKEN_PATTERN.findall(text.lower())
        if len(token) >= 3 and token not in stop_words
    }
