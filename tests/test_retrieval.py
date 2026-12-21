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


# V4 experiment: rank_bm25.BM25Okapi behind the same interface (IDF without +1, negative IDF floored to epsilon x mean IDF)
def test_library_bm25_uses_okapi_idf_without_plus_one_and_floors_negative_idf():
    from app.rag.index import LibraryBM25

    docs = [["vxus", "fees"], ["vti", "fees"], ["voo", "fees"], ["bnd"]]
    lib = LibraryBM25(docs)
    n = 4
    assert lib.bm.idf["vxus"] == pytest.approx(math.log((n - 1 + 0.5) / (1 + 0.5)))  # log(7/3), custom adds +1 inside the log
    raw_fees = math.log((n - 3 + 0.5) / (3 + 0.5))  # in 3 of 4 docs: negative
    assert raw_fees < 0 and lib.bm.idf["fees"] == pytest.approx(0.25 * lib.bm.average_idf) and lib.bm.idf["fees"] > 0
    s = lib.scores(["vxus"])
    assert s[0] > 0 and s[1:] == [0.0, 0.0, 0.0]  # non-matching chunks score exactly 0 and are dropped by _bm25 (> 0)


def test_library_bm25_term_in_exactly_half_the_chunks_scores_zero_unlike_custom():
    from app.rag.index import LibraryBM25

    docs = [["fees", "vxus"], ["fees", "vti"], ["voo"], ["bnd"]]
    assert LibraryBM25(docs).scores(["fees"])[0] == 0.0  # idf = log(2.5 / 2.5) = 0
    assert BM25(docs).scores(["fees"])[0] > 0  # custom: log(1 + 1) > 0


def test_library_bm25_ranks_like_custom_on_a_rare_term():
    from app.rag.index import LibraryBM25

    docs = [tokenize(t) for t in ("VXUS expense ratio 0.05%", "VTI expense ratio 0.03%", "BND duration and credit quality")]
    q = tokenize("VXUS expense ratio")
    lib, cus = LibraryBM25(docs).scores(q), BM25(docs).scores(q)
    assert max(range(3), key=lib.__getitem__) == max(range(3), key=cus.__getitem__) == 0


def test_unknown_bm25_implementation_is_rejected():
    from app.rag.index import _keyword_index

    with pytest.raises(ValueError):
        _keyword_index.__wrapped__("bm42")
