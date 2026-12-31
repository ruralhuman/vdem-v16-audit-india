#!/usr/bin/env python3
"""Reconcile V-Dem audit nuances:
1. Print scoped HPD breach summaries (overall + recent v2x_polyarchy) for Post 17 copy.
2. Tag slice_tier, baseline_eligible, and duplicate_of in inventory_manifest_clean.csv.
3. Append/update a Baseline & Slice Policy block in README.md.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import pandas as pd


def infer_slice_tier(member: str, archive: str) -> str:
    text = f"{archive} {member}".lower()
    if "coder" in text:
        return "coder_level"
    if "full+others" in text or "full_others" in text or "fullothers" in text:
        return "cy_full_others"
    if "core" in text:
        return "cy_core"
    if "other" in text:
        return "cy_other"
    return "cy_other"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--outputs-dir", type=Path, default=Path("outputs"))
    parser.add_argument("--readme", type=Path, default=Path("README.md"))
    args = parser.parse_args()

    out = args.outputs_dir
    inv = pd.read_csv(out / "inventory_manifest.csv")
    hpd = pd.read_csv(out / "cy_hpd_breaches.csv")
    summary = json.loads((out / "audit_summary.json").read_text(encoding="utf-8"))

    # 1. Exact SHA-256 duplicate tagging (keyed by archive_basename::member to avoid filename collisions)
    dup_map: dict[str, str] = {}
    for item in summary.get("exact_sha256_duplicates", []):
        dup_map[item["duplicate"]] = item["first"]

    inv["slice_tier"] = [
        infer_slice_tier(m, a) for m, a in zip(inv["member"].astype(str), inv["archive"].astype(str))
    ]
    inv["_label_key"] = [f"{Path(a).name}::{m}" for a, m in zip(inv["archive"].astype(str), inv["member"].astype(str))]
    inv["duplicate_of"] = inv["_label_key"].map(dup_map).fillna("")
    inv = inv.drop(columns=["_label_key"])
    inv["is_duplicate"] = inv["duplicate_of"] != ""
    inv["baseline_eligible"] = ~inv["is_duplicate"]
    inv.to_csv(out / "inventory_manifest_clean.csv", index=False)

    dedup_summary = {
        "total_members_scanned": int(len(inv)),
        "deduplicated_members": int(inv["baseline_eligible"].sum()),
        "duplicates_flagged": int(inv["is_duplicate"].sum()),
        "versions_present": sorted(inv["version_tag"].dropna().unique().tolist()),
        "v5_included_as_earliest_baseline": bool((inv["version_num"] == 5.0).any()),
    }
    (out / "audit_summary_clean.json").write_text(json.dumps(dedup_summary, indent=2), encoding="utf-8")

    # 2. Scoped HPD report
    total_checks = int(hpd["n_checks"].sum())
    total_breaches = int(hpd["n_breaches"].sum())
    poly = hpd[hpd["indicator"] == "v2x_polyarchy"].copy()
    recent_poly = poly[poly["from_version"] >= 11.0]

    print(f"Overall HPD breaches: {total_breaches} / {total_checks} ({total_breaches / max(total_checks, 1):.4%})")
    print(
        f"Recent v2x_polyarchy (from >= v11.0): "
        f"{int(recent_poly['n_breaches'].sum())} / {int(recent_poly['n_checks'].sum())}"
    )
    print("Top 5 breach transitions:")
    print(
        hpd.sort_values("n_breaches", ascending=False)
        .head(5)[["from_version", "to_version", "indicator", "n_checks", "n_breaches"]]
        .to_string(index=False)
    )

    # 3. README policy block (idempotent)
    marker_start = "<!-- VDEM_BASELINE_POLICY_START -->"
    marker_end = "<!-- VDEM_BASELINE_POLICY_END -->"
    policy_block = (
        f"{marker_start}\n"
        "## Baseline & Slice Policy\n\n"
        "- **Earliest baseline:** `v5` (`V-Dem-DS-CY+Others-v5.csv`) is included alongside `v6–v16` for retroactive drift checks.\n"
        "- **Slice tiers:** `inventory_manifest_clean.csv` classifies each file into `cy_full_others`, `cy_core`, `cy_other`, or `coder_level`.\n"
        "- **Deduplication:** Exact SHA-256 duplicates (such as `Coder-Level-Dataset-v11.1.csv` matching `v11.csv`) are flagged with `is_duplicate=True` and excluded from `baseline_eligible` summaries.\n"
        f"{marker_end}\n"
    )

    if args.readme.exists():
        text = args.readme.read_text(encoding="utf-8")
        if marker_start in text and marker_end in text:
            pre = text.split(marker_start)[0]
            post = text.split(marker_end)[1]
            new_text = pre + policy_block + post.lstrip("\n")
        else:
            new_text = text.rstrip() + "\n\n" + policy_block
        args.readme.write_text(new_text, encoding="utf-8")


if __name__ == "__main__":
    main()