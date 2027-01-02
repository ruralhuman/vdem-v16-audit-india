# Patch Errata — V-Dem Audit Trilogy (`v1.4.1`)

**Scope:** Post-review reconciliation note for `vdem-v16-audit-india` following independent cross-model verification. Core empirical findings remain intact while framing, prompt hygiene, and archival caveats are tightened.

## Verified Findings Retained
* **Popoviciu SD bug (`v10–v14`)**, **`v2lginvstp` Heywood case**, **thin coder panels**, and **rank-uncertainty intervals** remain validated.

## Framing & Scope Adjustments
* **`*_beta` weighting:** Frame around Kish effective sample size (`N_eff = 2.83`) rather than treating IRT weighting as a directional bias.
* **Electoral/corruption slopes:** Report the `v2elvotbuy` population slope alongside `v2elpeace`.
* **Aggregation scope:** Scope aggregation critiques to the `0.50` RoW threshold.

## Prompt Hygiene & Archival Caveats
* **Prompt hygiene:** Carry forward the neutralized Prompt 1 in `PromptGuide.md`.
* **WP1 PDF text-layer slips:** Log `38 → 39`, `#106/178 → #106/179`, `PNG (#103) → #94`, and ligature artifacts.
* **Archive gating:** Document `v5–v9` and coder-archive gating limits, and verify `docs/errata/VDem_Formal_Errata_Technical_Inquiry_v1.4.0.html` before checksum sealing.
