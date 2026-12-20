from app.data import SUPPORTED_TICKERS
from app.memory import extract_preferences
from app.rag.chunking import chunk_document, n_tokens, split_section


def test_explicit_preferences_only():
    assert extract_preferences("Remember that my main objective is income.", SUPPORTED_TICKERS) == {"objective": "income"}
    assert extract_preferences("I prefer brief answers", SUPPORTED_TICKERS) == {"detail_level": "brief"}
    assert extract_preferences("Please exclude QQQ and VGT from comparisons", SUPPORTED_TICKERS) == {"excluded_funds": ["QQQ", "VGT"]}
    assert extract_preferences("Is growth or income better for VXUS?", SUPPORTED_TICKERS) == {}


def test_long_section_split_with_limits():
    text = " ".join(f"Sentence {i} about principal risks of index investing." for i in range(400))
    parts = split_section(text, 500, 75)
    assert len(parts) > 1 and all(n_tokens(p) <= 500 for p in parts)


def test_card_chunks_have_metadata():
    doc = {"doc_id": "CARD-X", "ticker": "VXUS", "provider": "Vanguard", "doc_type": "fund_profile_card",
           "effective_date": "2026-09-30", "source_url": "data/knowledge/VXUS.md", "title": "t",
           "text": "---\nticker: VXUS\n---\n\n# Fund X\n\n## Fund facts\n\n- Expense ratio 0.05% as of 2026-09-30.\n\n## Holdings\n\n- 8,922 rows as of 2026-11-30.\n"}
    chunks = chunk_document(doc)
    assert [c.metadata["section"] for c in chunks] == ["Fund facts", "Holdings"]
    assert {"chunk_id", "ticker", "provider", "doc_type", "section", "effective_date", "page", "source_url"} <= set(chunks[0].metadata)
