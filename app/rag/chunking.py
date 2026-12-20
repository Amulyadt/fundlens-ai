"""Section-aware recursive chunking (README Task 3, section 3.7).

1. Split each document into sections on its headings (Markdown '## ' headings for profile cards; known
   prospectus / fact-sheet headings for provider PDF pages).
2. Keep a section whole when it fits in `chunk_tokens`; otherwise split it recursively (paragraph, line,
   sentence, word) into `chunk_tokens` pieces with `overlap_tokens` overlap.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

import tiktoken
from langchain_text_splitters import RecursiveCharacterTextSplitter

ENC = tiktoken.get_encoding("cl100k_base")  # tokenizer used by text-embedding-3-small

# Headings that start a new section in provider fact sheets and (summary) prospectuses.
PDF_HEADINGS = [
    r"Investment (?:Objective|approach)s?", r"Fees and Expenses(?: of the Fund)?", r"Fee Table", r"Annual (?:Fund )?Operating Expenses",
    r"Portfolio Turnover", r"Principal (?:Investment )?Strateg(?:y|ies)", r"Principal (?:Investment )?Risks?", r"Principal Risks",
    r"Performance(?: history)?", r"Annual Total Returns", r"Average Annual Total Returns", r"Investment Advisers?", r"Management",
    r"Portfolio Managers?", r"Purchase and Sale of (?:Fund )?Shares", r"Tax Information", r"Payments to Financial Intermediaries",
    r"About the benchmark", r"Fund facts", r"Fund description", r"Characteristics", r"Sector Diversification",
    r"Ten largest holdings.*", r"Top ETF holdings.*", r"Geographic allocation.*", r"Sector allocation.*",
    r"Distribution by .*", r"Underlying index data", r"ETF information", r"Investment risks", r"Important information",
    r"Glossary", r"Summary of the Fund", r"Who should invest", r"Financial Highlights",
]
HEADING_RE = re.compile(r"^\s*(?:" + "|".join(PDF_HEADINGS) + r")\s*:?\s*$", re.I)


def n_tokens(text: str) -> int:
    return len(ENC.encode(text))


@dataclass
class Chunk:
    text: str
    metadata: dict = field(default_factory=dict)


def markdown_sections(text: str) -> list[tuple[str, str]]:
    """Profile cards: front matter is dropped; sections start at '## '."""
    body = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
    title = next((l[2:].strip() for l in body.splitlines() if l.startswith("# ")), "")
    out, name, buf = [], "Overview", []
    for line in body.splitlines():
        if line.startswith("## "):
            if "".join(buf).strip():
                out.append((name, "\n".join(buf).strip()))
            name, buf = line[3:].strip(), [f"{title}: {line[3:].strip()}"]
        else:
            buf.append(line)
    if "".join(buf).strip():
        out.append((name, "\n".join(buf).strip()))
    return out


def page_sections(pages: list[str]) -> list[tuple[str, int, str]]:
    """Provider PDF pages -> (section, page number, text). Sections continue across pages."""
    out, name = [], "Front matter"
    for pno, page in enumerate(pages, 1):
        buf = []
        for line in page.splitlines():
            if HEADING_RE.match(line) and len(line.strip()) < 70:
                if "".join(buf).strip():
                    out.append((name, pno, "\n".join(buf).strip()))
                name, buf = line.strip().rstrip(":"), [line.strip()]
            else:
                buf.append(line)
        if "".join(buf).strip():
            out.append((name, pno, "\n".join(buf).strip()))
    return out


def split_section(text: str, chunk_tokens: int, overlap_tokens: int) -> list[str]:
    if n_tokens(text) <= chunk_tokens:
        return [text]
    splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
        encoding_name="cl100k_base", chunk_size=chunk_tokens, chunk_overlap=overlap_tokens,
        separators=["\n\n", "\n", ". ", " ", ""])
    return splitter.split_text(text)


def chunk_document(doc: dict, chunk_tokens: int = 500, overlap_tokens: int = 75) -> list[Chunk]:
    """doc: {doc_id, ticker, provider, doc_type, effective_date, source_url, title, text | pages}."""
    base = {k: doc.get(k, "") for k in ("doc_id", "ticker", "provider", "doc_type", "effective_date", "source_url", "title")}
    if "pages" in doc:
        sections = page_sections(doc["pages"])
    else:
        sections = [(name, None, body) for name, body in markdown_sections(doc["text"])]
    chunks = []
    for si, (name, page, body) in enumerate(sections):
        for pi, piece in enumerate(split_section(body, chunk_tokens, overlap_tokens)):
            if len(piece.strip()) < 20:
                continue
            chunks.append(Chunk(text=piece, metadata={**base, "section": name, "page": page,
                                                      "chunk_id": f"{doc['doc_id']}:{si:03d}:{pi:02d}"}))
    return chunks
