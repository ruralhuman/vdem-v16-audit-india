# Cross-Audit Errata & Update Patch Note (v1.3.4)
**Repository:** `ruralhuman/vdem-v16-audit-india`  
**Series:** V-Dem Forensic Methodological Audit Trilogy (White Papers I–III, Visual Guide & Figure Explainers)  
**Publisher:** *mutursprache* (`mutursprache.de`, ISSN 3056-6541) — CC BY-SA 4.0  
**Date:** December 29, 2026

This patch note harmonizes the V-Dem Audit Trilogy with verified findings from two subsequent companion audits—the **WGI 2026 Sovereign Audit (v2.1)** (`ruralhuman/wgi-sovereign-audit`) and the **Grier & Grier (2026) Forensic Re-Audit (v1.2)** (`ruralhuman/grier-2026-india-audit`)—and records exact cross-study econometric checkpoints (`outputs/meta_cross_audit/`).

---

## 1. Substantive Cross-Audit Upgrades

### A. WGI Vintage & Echo-Chamber Precision (WP I Sec. 8.1 & Visual Guide p. 10)
* **Explicit Vintage Tag on Embedded WGI Columns:** White Paper I (Table 8.1, Figure 6A) and the Visual Guide (p. 10) analyze India's 2013–2024 `e_wbgi_*` columns pre-merged inside `V-Dem-CY-Full+Others-v16.csv` (`e_wbgi_rle +0.077`, `e_wbgi_gee +0.464`, `e_wbgi_cce +0.176`, `e_wbgi_rqe +0.276`). Those pre-merged columns reflect the **legacy pre-overhaul WGI vintage**—prior to the World Bank's September 2026 DECIG overhaul (WGI 2026), which retroactively revised India's 2023 Rule of Law downward by `-0.255` WGI units and erased `85%` of India's 2014–2023 composite gain (`+6.19 pp -> +0.95 pp`) via a 2020 vintage sign flip.
* **Quantifying the WGI Voice & Accountability Echo Chamber:** Where WP I notes qualitatively that WGI Voice & Accountability ingests V-Dem, our WGI 2026 UCM decomposition (`v2.1`) proves exact weights for India (2025): NGO panels (`73.9%`, including V-Dem at `13.59%`, WJP `18.03%`, BTI `17.66%`, FRH `12.89%`) plus commercial risk desks (`25.5%`) hold **99.4%** of total VA weight, muting Gallup World Poll (`+2.60`) and IMD (`+2.45`) to **0.59% combined**.
* **Multi-Index Triangulation:** Divergent validity in WP I is reinforced by **Transparency International CPI** (`36 -> 39` in 2023; `36 -> 38` in 2024) and **WJP Rule of Law Index 2026** (`18/18` emerging-market peer split screen: India outperforms peers on Audit/Review `+0.0739`, Executive Corruption `+0.0676`, Absence of Corruption `+0.0335`, and Civil Justice `+0.0296`, while trailing on Criminal Justice `-0.0558` and Judicial Checks `-0.0596`).

### B. Downstream Blast Radius Verified Across 171 Sovereigns & Causal SCMs (WP III Extension)
Three new cross-study tests (`scripts/meta_audit_tests_1_to_3.py`, December 29, 2026) quantify how V-Dem's upstream flaws propagate into sovereign bond markets and peer-reviewed causal inference:
1. **V-Dem Coder Fragility Predicts Sovereign Credit Noise (`n = 171`):** Across 171 matched sovereigns in Fitch Ratings' active April 2026 SRM, V-Dem posterior uncertainty (`v2x_polyarchy_sd`, Spearman `rho = +0.4608`, `p < 0.0001`), raw inter-coder polarization (`raw_sd`, `rho = +0.2617`, `p = 0.0005`, HC3 OLS `p = 0.000001`), IRT weight inequality (`max_min_beta_ratio`, `rho = +0.2552`, `p = 0.0008`, HC3 OLS `p = 0.000005`), and Kish effective-sample collapse (`neff_ratio`, `rho = -0.1823`, `p = 0.0170`, HC3 OLS `p = 0.0020`) all significantly predict wider direct empirical 90% Fitch credit-rating blur (`ci90_emp_full_pos`).
2. **Cross-Institution Vintage Drift Comovement (`n = 168`):** Countries revised downward more steeply by V-Dem (`v16 - v10`, 2000–2019) were also revised downward more steeply by WGI 2026 on identical 2023 data (`rho = +0.1697`, `p = 0.0273`; Pearson `r = +0.1664`, `p = 0.0311`).
3. **Vintage Drift Flips Causal Inference Inside Synthetic Controls (`v10 -> v16`, fixed `1984–2019` window):** Re-estimating an 18-donor emerging-market governance SCM across V-Dem `v10–v16` while holding calendar years strictly fixed deepens India's `v2x_polyarchy` gap by `-27.9%` (`-0.1055` in `v10` -> `-0.1350` in `v16`), flipping exact permutation significance from **Rank #3/19 (`p = 0.1579`, null)** in `v10` to **Rank #1/19 (`p = 0.0526`)** in `v11–v16` (and from Rank #4 to Rank #1 under Demeaned SCM). `v2x_rule` deepens `-51.3%` (`-0.0431 -> -0.0652`, flipping sign to `+0.0037` in `v11`), while `v2x_libdem` (`-0.1271 -> -0.1275`) and `v2x_freexp_altinf` (`-0.2110 -> -0.2258`) remain vintage-stable.

---

## 2. Publication-Layer & Errata Fixes Checklist

| File | Location | Defect to Fix | Patched Replacement |
| :--- | :--- | :--- | :--- |
| `VDem_WP1-WP2_Figure_Explainers` | Pages 1–8 | `WP1 Fig 1`–`Fig 6` are numbered in exact reverse of White Paper I (`Fig 1` = WGI vs. `Fig 6` = Multiplicative Drag). | Re-order WP1 explainers to match White Paper I: Fig 1 (Multiplicative Drag/Attrition), Fig 2 (Attrition/Polarization), Fig 3 (Bridge Schism), Fig 4 (28-Rank Tie Band), Fig 5 (Population OLS), Fig 6 (WGI Divergence). |
| `VDem_v5-v16_Longitudinal_Audit` (WP II) | p. 1, p. 6, p. 14, p. 17 | Leaks local path `/Volumes/v-dem-workspace/vdem-github-repo`; prints `shasuma 256 c` typo; pins stale commit `d797f50` / `v1.0-clean`. | Replace local mount path with relative repo root `./`; fix command to `shasum -a 256 -c vdem-archive/SHA256SUMS.txt`; update tag to `v1.3.4`; upgrade Figs 1–3 to 300-DPI house style. |
| `VDem_v16_Methodological_Audit` (WP I) | p. 1, p. 5, p. 16, p. 57 | Missing GitHub URL on p. 1; Slide 14 says "Full 32-page paper" inside 57-page PDF; `valgfunds` OCR/typo in Heywood callout (`v2lgfunds`); inconsistent AI label (`Google Gemini 4 Neon`). | Add `github.com/ruralhuman/vdem-v16-audit-india` on p. 1; update Slide 14 to "Full White Paper & open Python scripts"; verify `v2lgfunds` spelling; standardize AI collaboration wording across Trilogy. |
| `VDem_Democracy_Reports_2017-2026` (WP III) | p. 2 (Abstract) | `N_pff` / `N_{eff}^{<5}` math-tag glitch in abstract PDF rendering. | Replace with clean Unicode/HTML `Kish N_eff < 5` (`<em>N</em><sub>eff</sub> &lt; 5`). |
