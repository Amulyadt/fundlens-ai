"""Task 6 V1 retrieval primitives: tokenizer, BM25 and reciprocal rank fusion (offline, no index or API keys)."""

from __future__ import annotations

import math

import pytest

from app.rag.index import BM25, MODES, rank, rrf, tokenize


def test_tokenize_keeps_numbers_dates_and_tickers_whole():
    assert tokenize("VXUS: GB 8.79% as of 2026-11-30 (S&P 500)") == ["vxus", "gb", "8.79", "as", "of", "2026-11-30", "s", "p", "500"]


def test_bm25_ranks_the_document_with_the_rare_query_term_first():
    docs = [tokenize(t) for t in ("fund facts expense ratio benchmark", "country GB 8.79 country TW 8.22", "sector financials technology")]
    sc = BM25(docs).scores(tokenize("largest country allocations"))
    assert sc[1] > 0 and sc[0] == 0 and sc[2] == 0


def test_bm25_idf_matches_okapi_formula():
    bm = BM25([["a", "b"], ["a"], ["c"]])
    assert bm.idf["a"] == pytest.approx(math.log((3 - 2 + 0.5) / (2 + 0.5) + 1))
    assert bm.idf["c"] > bm.idf["a"]


def test_rrf_sums_reciprocal_ranks_and_breaks_ties_by_first_ranking():
    fused = rrf([["x", "y", "z"], ["y", "x", "w"]], k=60)
    assert [c for c, _ in fused] == ["x", "y", "z", "w"]  # x and y tie (1/61 + 1/62); x is first in the dense ranking
    assert fused[0][1] == pytest.approx(1 / 61 + 1 / 62)
    assert fused[2][1] == pytest.approx(1 / 63) and fused[3][1] == pytest.approx(1 / 63)


def test_rrf_promotes_a_chunk_both_retrievers_agree_on():
    fused = rrf([["a", "b", "c"], ["c", "d", "b"]], k=60)
    assert [c for c, _ in fused] == ["c", "b", "a", "d"]  # c: 1/63 + 1/61, b: 1/62 + 1/63, a: 1/61, d: 1/62


def test_unknown_mode_is_rejected():
    assert MODES == ("dense", "bm25", "hybrid")
    with pytest.raises(ValueError):
        rank("q", None, 5, "sparse")
