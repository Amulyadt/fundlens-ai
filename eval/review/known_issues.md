# Known issues to investigate in baseline error analysis (Task 5)

Recorded before the baseline run. **Not fixed**: the Task 5 baseline keeps the deployed index unchanged.

## KI-1: Near-empty heading chunks in the RAG index (potential retrieval weakness)

- Found 2026-12-20 while reviewing synthetic candidate SYN-R12, which DeepEval generated from `CARD-VXUS:004:00`: a chunk that
  contains only the line "Vanguard Total International Stock ETF (VXUS): Breakdowns".
- The index (8 documents, 48 chunks) has **4 heading-only chunks** (13-17 tokens): `CARD-BND:004:00`, `CARD-FXAIX:004:00`,
  `CARD-QQQ:004:00`, `CARD-VXUS:004:00`. These are the four funds whose "Breakdowns" section is long enough to be split, so the
  section-aware splitter emits the heading as its own chunk. A further 5 chunks are short (23-39 tokens) but carry content
  (front-matter overviews and BND's "no holdings collected" note).
- Hypothesis (unconfirmed): heading-only chunks can rank in the top 5 for breakdown questions and push out a content chunk,
  lowering contextual precision and recall. To check in baseline traces: do they appear in retrieved passages, and at what rank?
- Candidate Task 6 fix (not implemented): merge a heading-only piece into the following chunk, or prefix every chunk with its
  section heading.
