# Custom BM25 vs rank_bm25.BM25Okapi: v4-bm25-1

10 golden RAG questions, top 5 per fund filter; fixed: {'top_k': 5, 'candidate_k': 20, 'rrf_k': 60, 'k1': 1.5, 'b': 0.75, 'epsilon': 0.25}. Evaluator {'frozen_version': '1.1.1', 'matches_frozen': True}. Judgments: 15 new rows, 25 reused. Cost $0.7289.

| Retrieval | Recall@5 | Hit@1 | Ctx precision | Ctx recall | Ctx relevancy |
|---|---|---|---|---|---|
| custom/bm25 | 0.90 | 7/10 | 0.82 | 0.90 | 0.25 |
| custom/hybrid | 0.90 | 7/10 | 0.78 | 0.90 | 0.24 |
| rank_bm25/bm25 | 0.90 | 8/10 | 0.84 | 0.90 | 0.19 |
| rank_bm25/hybrid | 0.90 | 7/10 | 0.76 | 0.90 | 0.23 |

Identical top-5 lists, custom vs rank_bm25: {'bm25': 1, 'hybrid': 4}. Local BM25 latency (ms): {'custom': {'median': 0.154, 'p95': 0.278}, 'rank_bm25': {'median': 0.375, 'p95': 0.648}}. Index build (ms, incl. Qdrant scroll): {'custom': 2.7, 'rank_bm25': 3.6}.

## Candidate pools (20 per fund filter)

| Item | Fund | Matching chunks | Matching but 0 score (rank_bm25) | Pool sizes custom / lib | Same order | Kendall tau | Floored-IDF query terms |
|---|---|---|---|---|---|---|---|
| SYN-R03 | VTI | 5 | 0 | 5 / 5 | False | 0.8 | as, of |
| SYN-R05 | VXUS | 7 | 0 | 7 / 7 | False | 0.81 | as, of |
| SYN-R08 | BND | 7 | 0 | 7 / 7 | False | 0.714 | 2026-09-30, as, of, total |
| SYN-R09 | VOO | 5 | 0 | 5 / 5 | False | 0.8 | as, of |
| SYN-R10 | QQQ | 7 | 0 | 7 / 7 | False | 0.905 | as, of |
| SYN-R11 | SCHD | 5 | 0 | 5 / 5 | False | 0.8 | as, of |
| SYN-R12 | VXUS | 7 | 0 | 7 / 7 | False | 0.905 | as, etf, of, total, vanguard |
| SYN-R13 | VGT | 5 | 0 | 5 / 5 | False | 0.6 | as, of |
| SYN-R14 | SCHD | 5 | 0 | 5 / 5 | True | 1.0 | as, of, total |
| SYN-R16 | FXAIX | 7 | 0 | 7 / 7 | False | 0.429 | 2026-09-30, as, of |
| SYN-R16 | VOO | 5 | 0 | 5 / 5 | False | 0.8 | 2026-09-30, as, of |

## Top 5 per question

| Item | Retrieval | Hit rank | Chunk ids (dense rank, BM25 rank) |
|---|---|---|---|
| SYN-R03 | custom/bm25 | 1 | VTI:001:00(-,1), VTI:000:00(-,2), VTI:002:00(-,3), VTI:003:00(-,4), VTI:004:00(-,5) |
| SYN-R03 | custom/hybrid | 1 | VTI:001:00(2,1), VTI:002:00(1,3), VTI:000:00(4,2), VTI:004:00(3,5), VTI:003:00(5,4) |
| SYN-R03 | rank_bm25/bm25 | 1 | VTI:001:00(-,1), VTI:000:00(-,2), VTI:002:00(-,3), VTI:004:00(-,4), VTI:003:00(-,5) |
| SYN-R03 | rank_bm25/hybrid | 1 | VTI:001:00(2,1), VTI:002:00(1,3), VTI:000:00(4,2), VTI:004:00(3,4), VTI:003:00(5,5) |
| SYN-R05 | custom/bm25 | 1 | VXUS:001:00(-,1), VXUS:000:00(-,2), VXUS:004:00(-,3), VXUS:002:00(-,4), VXUS:003:00(-,5) |
| SYN-R05 | custom/hybrid | 1 | VXUS:001:00(2,1), VXUS:002:00(1,4), VXUS:000:00(3,2), VXUS:004:00(4,3), VXUS:003:00(5,5) |
| SYN-R05 | rank_bm25/bm25 | 1 | VXUS:001:00(-,1), VXUS:000:00(-,2), VXUS:002:00(-,3), VXUS:003:00(-,4), VXUS:004:00(-,5) |
| SYN-R05 | rank_bm25/hybrid | 1 | VXUS:001:00(2,1), VXUS:002:00(1,3), VXUS:000:00(3,2), VXUS:004:00(4,5), VXUS:003:00(5,4) |
| SYN-R08 | custom/bm25 | 1 | BND:001:00(-,1), BND:002:00(-,2), BND:004:00(-,3), BND:003:00(-,4), BND:000:00(-,5) |
| SYN-R08 | custom/hybrid | 2 | BND:002:00(1,2), BND:001:00(2,1), BND:000:00(3,5), BND:003:00(4,4), BND:004:00(7,3) |
| SYN-R08 | rank_bm25/bm25 | 1 | BND:001:00(-,1), BND:002:00(-,2), BND:004:00(-,3), BND:004:01(-,4), BND:003:00(-,5) |
| SYN-R08 | rank_bm25/hybrid | 2 | BND:002:00(1,2), BND:001:00(2,1), BND:003:00(4,5), BND:000:00(3,7), BND:004:00(7,3) |
| SYN-R09 | custom/bm25 | 1 | VOO:003:00(-,1), VOO:000:00(-,2), VOO:001:00(-,3), VOO:002:00(-,4), VOO:004:00(-,5) |
| SYN-R09 | custom/hybrid | 1 | VOO:003:00(1,1), VOO:000:00(4,2), VOO:004:00(2,5), VOO:002:00(3,4), VOO:001:00(5,3) |
| SYN-R09 | rank_bm25/bm25 | 1 | VOO:003:00(-,1), VOO:000:00(-,2), VOO:001:00(-,3), VOO:004:00(-,4), VOO:002:00(-,5) |
| SYN-R09 | rank_bm25/hybrid | 1 | VOO:003:00(1,1), VOO:004:00(2,4), VOO:000:00(4,2), VOO:002:00(3,5), VOO:001:00(5,3) |
| SYN-R10 | custom/bm25 | 1 | QQQ:003:00(-,1), QQQ:000:00(-,2), QQQ:004:00(-,3), QQQ:001:00(-,4), QQQ:002:00(-,5) |
| SYN-R10 | custom/hybrid | 1 | QQQ:003:00(1,1), QQQ:002:00(2,5), QQQ:000:00(5,2), QQQ:001:00(3,4), QQQ:004:00(4,3) |
| SYN-R10 | rank_bm25/bm25 | 1 | QQQ:003:00(-,1), QQQ:004:00(-,2), QQQ:000:00(-,3), QQQ:001:00(-,4), QQQ:002:00(-,5) |
| SYN-R10 | rank_bm25/hybrid | 1 | QQQ:003:00(1,1), QQQ:004:00(4,2), QQQ:002:00(2,5), QQQ:001:00(3,4), QQQ:000:00(5,3) |
| SYN-R11 | custom/bm25 | 3 | SCHD:001:00(-,1), SCHD:000:00(-,2), SCHD:003:00(-,3), SCHD:002:00(-,4), SCHD:004:00(-,5) |
| SYN-R11 | custom/hybrid | 1 | SCHD:003:00(1,3), SCHD:001:00(4,1), SCHD:004:00(2,5), SCHD:000:00(5,2), SCHD:002:00(3,4) |
| SYN-R11 | rank_bm25/bm25 | 2 | SCHD:001:00(-,1), SCHD:003:00(-,2), SCHD:000:00(-,3), SCHD:002:00(-,4), SCHD:004:00(-,5) |
| SYN-R11 | rank_bm25/hybrid | 1 | SCHD:003:00(1,2), SCHD:001:00(4,1), SCHD:004:00(2,5), SCHD:002:00(3,4), SCHD:000:00(5,3) |
| SYN-R12 | custom/bm25 | — | VXUS:000:00(-,1), VXUS:004:00(-,2), VXUS:001:00(-,3), VXUS:003:00(-,4), VXUS:002:00(-,5) |
| SYN-R12 | custom/hybrid | — | VXUS:001:00(1,3), VXUS:000:00(3,1), VXUS:004:00(4,2), VXUS:002:00(2,5), VXUS:003:00(5,4) |
| SYN-R12 | rank_bm25/bm25 | — | VXUS:000:00(-,1), VXUS:001:00(-,2), VXUS:004:00(-,3), VXUS:003:00(-,4), VXUS:002:00(-,5) |
| SYN-R12 | rank_bm25/hybrid | — | VXUS:001:00(1,2), VXUS:000:00(3,1), VXUS:002:00(2,5), VXUS:004:00(4,3), VXUS:003:00(5,4) |
| SYN-R13 | custom/bm25 | 2 | VGT:000:00(-,1), VGT:004:00(-,2), VGT:003:00(-,3), VGT:001:00(-,4), VGT:002:00(-,5) |
| SYN-R13 | custom/hybrid | 1 | VGT:004:00(1,2), VGT:003:00(2,3), VGT:000:00(5,1), VGT:002:00(3,5), VGT:001:00(4,4) |
| SYN-R13 | rank_bm25/bm25 | 1 | VGT:004:00(-,1), VGT:000:00(-,2), VGT:003:00(-,3), VGT:002:00(-,4), VGT:001:00(-,5) |
| SYN-R13 | rank_bm25/hybrid | 1 | VGT:004:00(1,1), VGT:003:00(2,3), VGT:000:00(5,2), VGT:002:00(3,4), VGT:001:00(4,5) |
| SYN-R14 | custom/bm25 | 1 | SCHD:002:00(-,1), SCHD:001:00(-,2), SCHD:000:00(-,3), SCHD:003:00(-,4), SCHD:004:00(-,5) |
| SYN-R14 | custom/hybrid | 1 | SCHD:002:00(1,1), SCHD:001:00(3,2), SCHD:004:00(2,5), SCHD:000:00(4,3), SCHD:003:00(5,4) |
| SYN-R14 | rank_bm25/bm25 | 1 | SCHD:002:00(-,1), SCHD:001:00(-,2), SCHD:000:00(-,3), SCHD:003:00(-,4), SCHD:004:00(-,5) |
| SYN-R14 | rank_bm25/hybrid | 1 | SCHD:002:00(1,1), SCHD:001:00(3,2), SCHD:004:00(2,5), SCHD:000:00(4,3), SCHD:003:00(5,4) |
| SYN-R16 | custom/bm25 | 1 | FXAIX:001:00(-,1), FXAIX:002:00(-,2), FXAIX:000:00(-,3), FXAIX:004:00(-,4), FXAIX:003:00(-,5), VOO:001:00(-,1), VOO:000:00(-,2), VOO:002:00(-,3), VOO:003:00(-,4), VOO:004:00(-,5) |
| SYN-R16 | custom/hybrid | 2 | FXAIX:002:00(1,2), FXAIX:001:00(2,1), FXAIX:000:00(3,3), FXAIX:004:00(4,4), FXAIX:003:00(6,5), VOO:002:00(1,3), VOO:001:00(4,1), VOO:000:00(3,2), VOO:004:00(2,5), VOO:003:00(5,4) |
| SYN-R16 | rank_bm25/bm25 | 1 | FXAIX:001:00(-,1), FXAIX:002:00(-,2), FXAIX:000:00(-,3), FXAIX:004:02(-,4), FXAIX:004:01(-,5), VOO:001:00(-,1), VOO:000:00(-,2), VOO:002:00(-,3), VOO:004:00(-,4), VOO:003:00(-,5) |
| SYN-R16 | rank_bm25/hybrid | 2 | FXAIX:002:00(1,2), FXAIX:001:00(2,1), FXAIX:000:00(3,3), FXAIX:004:02(5,4), FXAIX:004:00(4,7), VOO:002:00(1,3), VOO:001:00(4,1), VOO:000:00(3,2), VOO:004:00(2,4), VOO:003:00(5,5) |
