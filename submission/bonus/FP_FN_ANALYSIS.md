# Bonus Checkers — Synthetic Benchmark & Real-Data FP/FN Analysis (Nhóm 73 · g01)

## 1. Synthetic Evaluation Summary (`pytest`)
| Checker | Rules (`X_*`) | Test Cases (Valid / Edge / Error) | Precision | Recall |
|---|---|---|---|---|
| **Option A — Geometry** (`geom_checker.py`) | `X_GEOM_CROSSING`, `X_GEOM_SWAP`, `X_GEOM_LIP_OUTSIDE` | 6 (2 valid, 1 closed-eye edge, 3 seeded errors) | **1.00** | **1.00** |
| **Option B — Temporal** (`temporal_checker.py`) | `X_TEMP_FLICKER`, `X_TEMP_BOUNDARY_ANOMALY`, `X_TEMP_UNKNOWN_GAP`, `X_TEMP_BROKEN_EVENT` | 5 (2 valid boundary edges 16f/30f, 3 seeded errors) | **1.00** | **1.00** |

## 2. Design Safeguards Against False Positives (FP)
- **Closed eyes / closed lips**: `_proper_intersect` uses strict interior crossing with scale-normalized area epsilon (`1e-6 * face_scale^2`); collinear/touching endpoints return `False`.
- **Lip boundary tolerance**: `X_GEOM_LIP_OUTSIDE` allows `0.015 * face_scale` tolerance so touching lips are never flagged.
- **Scale invariance**: All geometry tolerances are normalized by `face_scale` (face bbox max side or landmark bbox span), avoiding brittle pixel thresholds.

## 3. Experimental Run on `submission/normalized/` (`work/after`, 1,440 frames / 600 points)

| Rule ID | Flags on `work/after` | Confirmed TP / Useful Review | False Positive (FP) | Root Cause / Analysis |
|---|---:|---:|---:|---|
| `X_GEOM_CROSSING` | 0 | 0 | 0 | No polygon edge crossings; closed eyes/lips ignored cleanly. |
| `X_GEOM_SWAP` | 0 | 0 | 0 | No swapped landmark corners or lids across 12 images. |
| `X_GEOM_LIP_OUTSIDE` | 0 | 0 | 0 | All `moitrong` points stay inside/on `moingoai`. |
| `X_TEMP_FLICKER` | 0 | 0 | 0 | Clean state continuity without 1–2f state flicker. |
| `X_TEMP_BROKEN_EVENT` | 0 | 0 | 0 | No split events across short 1–3f interruptions. |
| `X_TEMP_BOUNDARY_ANOMALY` | 4 | 4 | 0 | 1 `error` (`g01-c1` `468..479`: 12f < 16f with `eyes_closed_event=true` on boundary clip-cut) + 3 `review` boundary alerts (`g01-c1` `331..359` 29f yawn, `g01-c2` `267..295` 29f phone, `g01-c3` `15..29` 15f eyes_closed). |
| `X_TEMP_UNKNOWN_GAP` | 16 | 1 | 15 | Flags `unknown >= 3f` intervals (`g01-c1` 8f asymmetric eye; `g01-c2` 8f `outside` across 6 fields; `g01-c3` occluded/dark intervals). 15/16 already have valid `outside` or `review_reason != none` (design trade-off: filtering out documented `review_reason`/`outside` would suppress those 15 FPs). |
