# Patch Errata — V-Dem Forensic Audit Trilogy (`v1.4.1` → Next Edition)

**Date:** January 2, 2027
**Scope:** Independent cross-model audit notes (Grok review of `v1.4.0` / `CITATION.cff v1.4.1`) and reproducibility caveats.

## Framing & Scope Refinements (For Next Editorial Rebuild)

* **Flaw #6 (`*_beta` weighting):** Lead with Kish effective sample size ($N_{\text{eff}} = 2.83$ on thin 5-coder panels) rather than "rigged microphones," since IRT reliability down-weighting also raised India's `v2juhcind` score from raw `1.80` to `2.34`.
* **Flaw #11 (Population & placebos):** Report the global `v2elvotbuy` slope ($r = -0.160, p = 0.034$) alongside the competitive-regime null ($p = 0.068$), framing rubric wording as an amplifying factor rather than the sole cause.
* **Flaw #12 (Aggregation math):** Scope the critique primarily to the `0.50` binary RoW threshold (and exponent/weight mechanics), noting that relative ranks remain near `#106–#107` under additive/equal-weighted formulas.
* **Cross-model benchmarking:** Replace leading flaw-hunting language in `PromptGuide.md` Prompt 1 with a neutral evaluation prompt.

## WP1 PDF Text-Layer & Portability Notes

* **Logged text-layer slips:** Country ID `38` (should be `39`), `#106/178` (should be `#106/179`), `PNG (#103)` (should be `#94`), and font/ligature extraction artifacts (e.g., `773283` for `77283`).
* **Reproducibility caveats:** `v5–v9` Country-Year CSVs and raw `v9–v16` coder-level archives were not re-run in the external sandbox due to V-Dem download gating; pin `pypdf` and add secondary sort keys to tie-broken CSVs for deterministic diffs.
