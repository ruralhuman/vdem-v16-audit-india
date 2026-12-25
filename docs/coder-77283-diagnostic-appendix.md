# Coder 77283 — Diagnostic Appendix (V-Dem India, `country_id=39`)

> **Reproducibility & Scope:** Supporting methodological appendix (not a standalone headline claim or proof of intentional bias). Values reflect IRT discrimination parameters (`*_beta`, constant per coder-variable-release) and effective-weight concentration diagnostics.

## 1. Identification & Coverage
- **Coder ID:** `77283` (`country_id = 39`, `country_text_id = IND`)
- **Presence:** Coder-level releases `v15` and `v16` (and earlier where columns exist; `coder_beta_summary.csv` reflects `v12–v16` slices where present, with `v15` showing `55` rows in that summary slice vs. `259` rows in the full `v16` India extract).
- **Year coverage:** `1900–2025` (`126` unique years in the `v16` extract).

## 2. Rating History on Key Variables
- **High Court Independence (`v2juhcind`) & Executive Respects Constitution (`v2exrescon`):** `3.0` (`2005–2014`), then `0.0` (`2015–2025`).
- **Free and Fair Elections (`v2elfrfair`):** `3.0` (`2009`), `1.0` (`2014`, `2019`), `0.0` (`2024`). *(Verify election-year coding vs. non-election years before citing `2025`.)*
- **Other notes:** Multiparty elections at `4.0`; media censorship `1.0` (`2015–2022`) then `3.0`; judicial compliance near `3.0` until `2022` then `1.0`; no modern ratings on civil-society repression or freedom of discussion.

## 3. Peer Deviations & Confidence (Extract-Derived Caveat)
- **Peer offsets (`2015–2025`):** Reported in the Grok extract as roughly `-2.0` to `-2.6` on courts/executive (`-1.7` to `-2.4` on executive vs. peer mean). Treat as extract-derived pending an independent local reprint from the exact CSV if byte-level replication is required.
- **Self-reported confidence:** Reported around `0.884` on key institutional items (`2014+`); confidence does not equal IRT reliability.

## 4. Discrimination Parameters (`*_beta`) & Concentration
- **v16 reference values:** `v2juhcind_beta = 0.077`, `v2exrescon_beta = 0.103`, `v2elfrfair_beta = 0.190` (vs. coder `91735` `v2juhcind_beta = 3.185` in `v16`).
- **Framing:** Keep all commentary strictly at IRT discrimination and effective-weight concentration—no manual or intentional down-weighting claim.

<!-- CODER_77283_EXPLAINER_START -->
## 5. Plain-English Explainer (For Non-Experts)

> Think of V-Dem's score for India as a group mixtape made from several experts. Coder `77283` is the rater who stayed locked at the basement (`0`) on courts and executive checks for a decade while most peers sat higher. Rather than a secret manual veto, V-Dem's math applies automatic "volume knobs" (`*_beta`) based on model fit—turning `77283` way down (`0.077`) while giving high-discrimination raters like `91735` much more headroom (`3.185`). And because some numbers come from filtered slices or extract-level notes rather than a fresh byte-for-byte reprint, it's a diagnostic clue about how the model behaves, not a verdict on a person.

- **Smoke alarm vs. panel:** A decade-long `0` alongside higher peer ratings flags a persistent outlier, not automatic proof of bad faith or a clean bill of health.
- **Volume knobs, not a gag order (`*_beta`):** IRT discrimination adjusts effective weight automatically during model fitting rather than acting as a manual editor's mute button.
- **Confidence ≠ accuracy (`*_conf`):** High self-reported certainty (~`0.884`) measures conviction, not agreement with peers or latent truth.
- **Receipt stub vs. full ledger:** Filtered slice counts (such as `v15`'s `55`-row summary slice vs. `v16`'s `259` rows) need explicit scope labels before they are read as full-panel totals.
<!-- CODER_77283_EXPLAINER_END -->
