# Patch Errata — V-Dem Forensic Audit Trilogy (`v1.4.1`)

**Date:** January 2, 2027
**Scope:** Post-review reconciliation note for `vdem-v16-audit-india` following independent cross-model verification (`v1.4.0` / `CITATION.cff v1.4.1`). Core empirical findings remain intact while framing, prompt hygiene, and archival caveats are tightened.

## Verified Findings Retained
* **Popoviciu SD bug (`v9–v14`, 6 editions, `113,523` all-year cells)**, **`v2lginvstp` Heywood case**, **thin coder panels**, and **rank-uncertainty intervals** remain fully validated.

## Framing & Scope Adjustments
* **Flaw #6 (`*_beta` weighting):** Lead with Kish effective sample size ($N_{\text{eff}} = 2.83$ linear / $2.10$ under $\beta^2$ on thin 5-coder panels) rather than "rigged microphones," since IRT reliability down-weighting also raised India's `v2juhcind` score from raw `1.80` to `2.34`.
* **Flaw #11 (Population & placebos):** Report the global `v2elvotbuy` slope ($r = -0.160, p = 0.034$, $n = 157$ with 6-region FE) alongside the competitive-regime null ($p = 0.152$ GDP-only; $p = 0.068$ with 6-region FE, $n = 107$), framing rubric wording as an amplifying factor rather than the sole cause.
* **Flaw #12 (Aggregation math):** Scope the critique primarily to the `0.50` binary RoW threshold (and exponent/weight mechanics), noting that relative ranks remain near `#106–#107` under additive/equal-weighted formulas.
* **Cross-model benchmarking:** Neutralized Prompt 1 in `PromptGuide.md` (already live) to evaluate both strengths and limitations without leading flaw-hunting language.

## WP1 PDF Text-Layer & Reproducibility Notes
* **Logged WP1 text-layer slips:** Country ID `38` (should be `39`), `#106/178` (should be `#106/179`), `PNG (#103)` (should be `#94`), and font/ligature extraction artifacts (e.g., `773283` for `77283`).
* **Archive gating & portability:** `v5–v9` Country-Year CSVs and raw `v9–v16` coder-level archives require manual V-Dem portal download; `docs/papers/*.html` image paths normalized to relative `../../images/` with zero `/Volumes/` leaks; `VDem_Formal_Errata_Technical_Inquiry_v1.4.0.html` updated to `34-Page Forensic Companion` and verified prior to `SHA256SUMS.txt` sealing.
