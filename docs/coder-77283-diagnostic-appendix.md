# Coder 77283 — Diagnostic Appendix (V-Dem India, `country_id=39`)

> **Reproducibility & Scope:** Supporting methodological appendix (not a standalone headline claim or proof of intentional bias). Values reflect IRT discrimination parameters (`*_beta`, constant per coder-variable-release) and effective-weight concentration diagnostics.

## 1. Identification & Coverage
- **Coder ID:** `77283` (`country_id = 39`, `country_text_id = IND`)
- **Presence & Back-Coding (Verified via `scripts/verify_coder_77283.py`):** In `Coder-Level-Dataset-v15.csv`, Coder `77283` had `55` raw India rows spanning `25` unique years (`2000–2024`). In `Coder-Level-Dataset-v16.csv`, that expanded to `259` raw India rows spanning `126` unique years (`1900–2025`), confirming `100` years of historical back-coding between `v15` and `v16`.
- **Year coverage:** `1900–2025` (`126` unique years in the `v16` extract).

## 2. Rating History on Key Variables
- **High Court Independence (`v2juhcind`) & Executive Respects Constitution (`v2exrescon`):** `3.0` (`2005–2014`), then `0.0` (`2015–2025`).
- **Free and Fair Elections (`v2elfrfair`):** `3.0` (`2009`), `1.0` (`2014`, `2019`), `0.0` (`2024`). *(Verify election-year coding vs. non-election years before citing `2025`.)*
- **Other notes:** Multiparty elections at `4.0`; media censorship `1.0` (`2015–2022`) then `3.0`; judicial compliance near `3.0` until `2022` then `1.0`; no modern ratings on civil-society repression or freedom of discussion.

## 3. Peer Deviations & Confidence (Directly Verified via `outputs/coder_77283_local_verification.json`)
- **Peer offsets (`2015–2025`, `v16` exact CSV):** Mean offset vs. India peer mean is **`-2.5205`** on `v2juhcind` (range `-2.8333` to `-2.2500`), **`-2.4145`** on `v2exrescon` (`-2.6154` to `-2.0000`), **`-2.3710`** on `v2juncind` (`-2.6000` to `-2.0000`), and **`-2.3132`** on `v2elfrfair` (`-2.7692` to `-1.8571`), while `v2mecenefm` averages `-0.0367`.
- **Self-reported confidence (`2014+`, `v16` exact CSV):** `0.9167` (`v2juhcind`), `0.8958` (`v2mecenefm`), `0.8833` (`v2elfrfair`), `0.8417` (`v2exrescon`), and `0.8375` (`v2juncind`); confidence measures personal conviction, not IRT reliability.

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
