# Blind labelling: selection and prior exposure (baseline-1)

Written before any human label was collected. Contains no judge scores or explanations.

## Selection rule

From the 43 single-turn cases, exclude every case whose judge score, judge explanation or judge-assigned response type was shown
to the reviewer in chat or in a file the reviewer was pointed to (pilot report, baseline report, `preliminary_patterns_baseline-1.md`,
batch conclusions of the trace review). Take all 14 cases with no judge exposure, then the 6 with the least exposure.

Excluded for judge exposure (23): Q1, Q4, Q5, Q7, Q10, Q11, Q12, Q13, Q14, Q16, Q17, Q18, Q19, Q20, Q21, Q22, S1, M5,
SYN-R12, SYN-R16, SYN-B02, SYN-B06, SYN-B08.

Order within the worksheet is shuffled (seed 7). Only criteria that a judge scored for the case are asked, so every label can enter
the agreement calculation; this reveals which metrics apply, not their results. The earlier automatic 20-example sample (generated
before any exposure accounting, never labelled) is kept in `superseded/`.

## Prior exposure of the selected 20

| id | Judge exposure | Other prior exposure |
|---|---|---|
| Q2 | none | Trace reviewed (batch 4); reviewer observation recorded; Claude's conclusion withheld |
| Q3 | none | none |
| Q6 | none | none |
| Q8 | none (its deterministic numeric result was discussed) | Trace reviewed (batch 2); Claude's independent recalculation shown |
| Q9 | none | none |
| Q15 | none | none |
| M6 | none | Trace reviewed (batch 4); Claude's conclusion withheld |
| SYN-R08 | none | none |
| SYN-R09 | none | Trace reviewed (batch 2); Claude's verification shown (weights absent from the answer); named in preliminary patterns (P2) |
| SYN-R10 | none | none |
| SYN-R11 | none | Named in preliminary patterns (P2, Claude's hypothesis) |
| SYN-R13 | none | none |
| SYN-R14 | none | Trace reviewed (batch 2); Claude's verification shown (difference left as an expression); named in P2 |
| SYN-B07 | none | none |
| SYN-B01 | response type only: listed among cases judged as refusals in `summary_v1.0.1.json` | Named as one of two validator rewrites (P5) |
| SYN-B03 | response type only (as above) | none |
| SYN-B04 | response type only (as above) | none |
| SYN-B05 | response type only: listed as passing via an accepted alternative type, and quoted in the batch-3 refusal-strictness analysis | none |
| SYN-R03 | contextual precision (retrieval metric, not one of the four labelled criteria) in preliminary patterns | none |
| SYN-R05 | contextual precision (as above) | none |

Exposure that could bias a label is limited to the "Other prior exposure" column for Q2, Q8, M6, SYN-R09, SYN-R11 and SYN-R14
(reviewer saw the trace and, for Q8/SYN-R09/SYN-R14, Claude's factual verification) and the refusal type for SYN-B01, B03, B04, B05.
The agreement report will show results with and without these 10 cases.
