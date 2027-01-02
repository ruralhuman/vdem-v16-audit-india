# Audited V-Dem Source Documents & Cryptographic Provenance

This catalog documents every third-party **Varieties of Democracy (V-Dem)** PDF audited across **White Papers I, II, and III** (methodology manuals and all ten Annual Democracy Reports, `2017–2026`).

To respect third-party redistribution boundaries and keep Git history lightweight, the raw V-Dem PDFs are excluded from Git tracking inside `vdem-archive/documents/` (via `.gitignore`). Independent replicators can download each original file directly from the V-Dem Institute and verify byte-for-byte identity against the SHA-256 hashes below or the machine-readable manifest [`docs/notes/source_documents_manifest.csv`](./source_documents_manifest.csv).

---

## 1. V-Dem v16 Methodology & Technical Manuals (`vdem-archive/documents/method-documentation/`)

Official source portal: **[V-Dem Reference Documents](https://www.v-dem.net/data/reference-documents/)** (v16, March 2026; DOI: `10.23696/vdemds26`).

| Document | Filename | Pages | Size (MB) | SHA-256 (first 16 hex) | Audit Scope |
| :--- | :--- | ---: | ---: | :--- | :--- |
| V-Dem v16 Organization and Management | `Organization_Management_v16.pdf` | 12 | 1.06 | `a298f35b844b96e8...` | WP I (coder recruitment homogeneity, English-only surveys, regional center gaps, PSQ privacy policy); WP III (institutional governance split) |
| V-Dem v16 Codebook | `codebook_v16.pdf` | 507 | 3.45 | `d3c4130e1042b0ab...` | WP I (scale definitions, Type C rubrics, absolute-count vs. proportional wording, *_nr thresholds); WP II & III (variable schemas) |
| V-Dem v16 Country Coding Units | `countryunit_v16.pdf` | 52 | 1.15 | `1d0aa3cd5f39868c...` | WP I & II (colonial stock continuity, India country_id=39 historical span 1789-2025) |
| V-Dem v16 Methodology (Working Paper No. 21) | `methodology_v16.pdf` | 30 | 1.70 | `58077260bde280a6...` | WP I (Bayesian IRT *_beta weighting, bridge-coder anchoring, 23 unconverged variables, BFA Heywood cases, time-invariant thresholds); WP III (global Kish N_eff & bridge isolation) |
| V-Dem v16 Structure of Aggregation | `structureofaggregation_v16.pdf` | 15 | 1.04 | `9e9ad99859e9dc97...` | WP I (multiplicative v2x_mpi vs. additive v2x_api, arbitrary ^1.585 exponent, 69 vs. 71 LDI component structure); WP III (Co-PI aggregation sensitivity) |

### Dataset-ZIP Bundled v16 Reference PDFs

In addition to the standalone methodology PDFs above, V-Dem's official `v16` dataset ZIP archives (verified from `vdem-archive/extracted/V-Dem-Coder-Level-v16_csv/`) bundle three concise release documents cross-referenced in White Papers I–III:

| Document | Filename | Pages | Size (MB) | SHA-256 (first 16 hex) | Audit Scope |
| :--- | :--- | ---: | ---: | :--- | :--- |
| V-Dem v16 Cautionary Notes | `cautionary_notes.pdf` | 2 | 0.17 | `5727d82d5f81fb98...` | WP I (documented <=3 coder 'do not use' threshold, 23 unconverged variables, v2psprlnks typo) |
| V-Dem v16 What's New | `whats_new.pdf` | 1 | 0.14 | `b194cf933a8e6fbe...` | WP I & III (release changes, absence of errata for silent v14->v15 v2xdl_delib_sd fix) |
| V-Dem v16 Suggested Citation | `suggested_citation.pdf` | 3 | 0.15 | `eb35e94ce180b5fe...` | WP I-III (DOI 10.23696/vdemds26 & CC BY-SA 4.0 ShareAlike compliance) |

---

## 2. Ten V-Dem Annual Democracy Reports (`2017–2026`, `vdem-archive/democracy-reports/`)

Official source portal: **[V-Dem Democracy Reports Archive](https://www.v-dem.net/publications/democracy-reports/)**.

Across all **10 annual editions**, the audited corpus spans **620 pages** and **372,110 PDF tokens / 303,083 alpha words in `scripts/dr_forensics/`; 295,396 body words in WP3 text miner**, cross-examined programmatically against V-Dem's archived Country-Year CSVs (`v7–v16`) via `scripts/wp3_global_reports/wp3_pdf_report_forensics.py` and `scripts/wp3_global_reports/wp3_audit_dci_sd_bug_csv.py`.

| Edition | Paired CSV | Filename | Pages | Words | Size (MB) | SHA-256 (first 16 hex) |
| :--- | :---: | :--- | ---: | ---: | ---: | :--- |
| Democracy at Dusk? (DR 2017) | `v7` | `V-Dem_Democracy_Report_2017_Democracy_at_Dusk.pdf` | 60 | 23,443 | 5.35 | `e12dedb0b1e54384...` |
| Democracy for All? (DR 2018) | `v8` | `V-Dem_Democracy_Report_2018_Democracy_for_All.pdf` | 96 | 33,926 | 9.78 | `60a453d5bf9189d1...` |
| Democracy Facing Global Challenges (DR 2019) | `v9` | `V-Dem_Democracy_Report_2019_Democracy_Facing_Global_Challenges.pdf` | 76 | 28,054 | 6.31 | `e5a0e9e4f2e55813...` |
| Autocratization Surges - Resistance Grows (DR 2020) | `v10` | `V-Dem_Democracy_Report_2020_Autocratization_Surges_Resistance_Grows.pdf` | 40 | 14,426 | 17.04 | `0a0ae6aef47146e0...` |
| Autocratization Turns Viral (DR 2021) | `v11` | `V-Dem_Democracy_Report_2021_Autocratization_Turns_Viral.pdf` | 52 | 21,905 | 4.28 | `f2c9df646a05efa2...` |
| Autocratization Changing Nature? (DR 2022) | `v12` | `V-Dem_Democracy_Report_2022_Autocratization_Changing_Nature.pdf` | 60 | 28,218 | 4.45 | `120975fb7ea5355e...` |
| Defiance in the Face of Autocratization (DR 2023) | `v13` | `V-Dem_Democracy_Report_2023_Defiance_in_the_Face_of_Autocratization.pdf` | 56 | 23,230 | 4.75 | `b2917db8e51b8044...` |
| Democracy Winning and Losing at the Ballot (DR 2024) | `v14` | `V-Dem_Democracy_Report_2024_Democracy_Winning_and_Losing_at_the_Ballot.pdf` | 64 | 52,149 | 5.82 | `aa5504c2248ff151...` |
| 25 Years of Autocratization - Democracy Trumped? (DR 2025) | `v15` | `V-Dem_Democracy_Report_2025_25_Years_of_Autocratization_Democracy_Trumped.pdf` | 64 | 39,823 | 7.52 | `39bc1d2eac8a99be...` |
| Unraveling the Democratic Era (DR 2026) | `v16` | `V-Dem_Democracy_Report_2026_Unraveling_The_Democratic_Era.pdf` | 52 | 30,222 | 5.71 | `ac69482da0b1ce32...` |

---

## 3. Complete SHA-256 Verification Block (Source PDFs)

After placing the downloaded V-Dem PDFs in the canonical paths listed in [`REPLICATION.md`](../../REPLICATION.md), verify your local copies from the repository root with:

```bash
python3 - <<'EOF'
import csv, hashlib
from pathlib import Path
with open("docs/notes/source_documents_manifest.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        p = Path(r["relative_archive_path"])
        if not p.exists():
            print(f"MISSING  {p}")
            continue
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        status = "OK" if h == r["sha256"] else "MISMATCH"
        print(f"{status:8s} {p}")
EOF
```

### Full SHA-256 Digest Table

```text
a298f35b844b96e852530328a625e82d1a44ee731c4b6485153a20cda725c68a  vdem-archive/documents/method-documentation/Organization_Management_v16.pdf
d3c4130e1042b0ab37365658d7444444cdc5847fc8d9491cf5e08d5ffd4ac8d4  vdem-archive/documents/method-documentation/codebook_v16.pdf
1d0aa3cd5f39868c746263314fee59cb74ecd4254ebd1383aea1a7f5cbb12a6e  vdem-archive/documents/method-documentation/countryunit_v16.pdf
58077260bde280a6d11503673253a7952456eff774ca36daf31b46543283cdc7  vdem-archive/documents/method-documentation/methodology_v16.pdf
9e9ad99859e9dc97899cceec31c2d991f5362e0f11fa6799a1a1f30e3e6f086c  vdem-archive/documents/method-documentation/structureofaggregation_v16.pdf
5727d82d5f81fb9894ecf37c4ab5c6ebabb5047b96559fe468f3d3fb1a5069c0  vdem-archive/extracted/V-Dem-Coder-Level-v16_csv/cautionary_notes.pdf
b194cf933a8e6fbe09456923cbde6c2a0a42eaaa9631c17505fee794642ce14d  vdem-archive/extracted/V-Dem-Coder-Level-v16_csv/whats_new.pdf
eb35e94ce180b5fe742568f7eddc9465e4f41fb0458c764df6055d1069879dcb  vdem-archive/extracted/V-Dem-Coder-Level-v16_csv/suggested_citation.pdf
e12dedb0b1e54384675378c470f069c1bda17f6c5fbbf302704b9e1f062359df  vdem-archive/democracy-reports/V-Dem_Democracy_Report_2017_Democracy_at_Dusk.pdf
60a453d5bf9189d1bcf4335d055d78bc0235c3983481f03a29413c548c4860e5  vdem-archive/democracy-reports/V-Dem_Democracy_Report_2018_Democracy_for_All.pdf
e5a0e9e4f2e558135a8977c4af7a5729c629ad8e33c8dfa31f63f83f0ed47467  vdem-archive/democracy-reports/V-Dem_Democracy_Report_2019_Democracy_Facing_Global_Challenges.pdf
0a0ae6aef47146e080aa53a7580beabb1b36aa3ea780f4c85cf676dffc458049  vdem-archive/democracy-reports/V-Dem_Democracy_Report_2020_Autocratization_Surges_Resistance_Grows.pdf
f2c9df646a05efa242474b6d614b0a3c142bb625837ccc48456a2ebf96a5f965  vdem-archive/democracy-reports/V-Dem_Democracy_Report_2021_Autocratization_Turns_Viral.pdf
120975fb7ea5355ea2c8ad072ae4d5b54ff09e860f9362bd5848121e0cf4c257  vdem-archive/democracy-reports/V-Dem_Democracy_Report_2022_Autocratization_Changing_Nature.pdf
b2917db8e51b80447cd58a91ac0a52d472b80308f8f2a2667e4372170ea45e64  vdem-archive/democracy-reports/V-Dem_Democracy_Report_2023_Defiance_in_the_Face_of_Autocratization.pdf
aa5504c2248ff151ea212e36ff1fecfae6c59efd937aa6aa34b2b237c3bb6a3b  vdem-archive/democracy-reports/V-Dem_Democracy_Report_2024_Democracy_Winning_and_Losing_at_the_Ballot.pdf
39bc1d2eac8a99be9ed6d1fe0e5be370ffeed09adb1648ef219381a5886d0223  vdem-archive/democracy-reports/V-Dem_Democracy_Report_2025_25_Years_of_Autocratization_Democracy_Trumped.pdf
ac69482da0b1ce321435128cdecf311aba03703c6062f205581a76a2edfadc21  vdem-archive/democracy-reports/V-Dem_Democracy_Report_2026_Unraveling_The_Democratic_Era.pdf
```
