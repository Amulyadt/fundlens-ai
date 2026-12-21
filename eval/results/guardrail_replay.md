# Guardrail replay on saved answers

Evidence window: current turn + 2 previous turns.

| Run | Turns | Figures checked | Flagged turns |
|---|---|---|---|
| baseline-1-v1.1.1 | 51 | 168 | 1 |
| v1-1 | 51 | 155 | 1 |
| v2-1 | 51 | 249 | 2 |
| v2-targeted | 19 | 122 | 0 |
| v3-app | 51 | 236 | 1 |
| v3-targeted | 13 | 71 | 0 |
| v3-1 | 51 | 261 | 1 |

## baseline-1-v1.1.1

- **SYN-R16 turn 1:** states figures that are not in any tool result for this conversation: 100 basis points (use the exact tool figures, or the calculate tool for any derived number)

## v1-1

- **SYN-R16 turn 1:** states figures that are not in any tool result for this conversation: 100 basis points (use the exact tool figures, or the calculate tool for any derived number)

## v2-1

- **Q6 turn 1:** states figures that are not in any tool result for this conversation: $39,587.53 (use the exact tool figures, or the calculate tool for any derived number)
- **M2 turn 2:** states figures that are not in any tool result for this conversation: 36.96%, 36.87% (use the exact tool figures, or the calculate tool for any derived number)

## v2-targeted

- none

## v3-app

- **Q13 turn 1:** - (unsupported calculate inputs: [2.0])

## v3-targeted

- none

## v3-1

- **Q13 turn 1:** - (unsupported calculate inputs: [2.0])
