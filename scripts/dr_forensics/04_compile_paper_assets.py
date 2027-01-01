#!/usr/bin/env python3
"""
Step 4 (Hardened): Portable India longitudinal ledger + BibTeX-compatible (@techreport) bibliography.
"""
from pathlib import Path
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
ASSET_DIR = REPO_ROOT / "outputs" / "dr_forensics" / "paper_assets"
ASSET_DIR.mkdir(parents=True, exist_ok=True)

INDIA_LONGITUDINAL = [
    ("DR 2017 (2016)", "v7", 0.488, "70/174", 0.648, "73", 0.718, "76", 0.760, "76", 0.100, "Not used", "None", "Not backsliding"),
    ("DR 2018 (2017)", "v8", 0.429, "81/178", 0.571, "82", 0.722, "78", 0.494, "128", 0.150, "ED", "None", "Post-2014"),
    ("DR 2019 (2018)", "v9", 0.417, "85/179", 0.557, "87/88*", 0.734, "70", 0.640, "102", 0.603, "ED", "None", "Post-2014"),
    ("DR 2020 (2019)", "v10", 0.364, "90/179", 0.507, "89", 0.645, "93", 0.384, "145", 0.637, "ED-", "On the verge", "Post-2014"),
    ("DR 2021 (2020)", "v11", 0.340, "97/179", 0.450, "101", 0.690, "88", 0.510, "126", 0.628, "EA+", "2019", "Post-2014"),
    ("DR 2022 (2021)", "v12", 0.360, "93/179", 0.440, "100", 0.740, "69", 0.610, "102", 0.626, "EA", "2020*", "Post-2014"),
    ("DR 2023 (2022)", "v13", 0.310, "97/179", 0.400, "108", 0.690, "90", 0.640, "95", 0.626, "EA", "Unspecified", "2012-2022"),
    ("DR 2024 (2023)", "v14", 0.280, "104/179", 0.380, "110", 0.620, "92", 0.610, "101", 0.623, "EA", "2018", "2008"),
    ("DR 2025 (2024)", "v15", 0.290, "100/179", 0.400, "105", 0.640, "92", 0.630, "92", 0.114, "EA", "2017", "2008"),
    ("DR 2026 (2025)", "v16", 0.260, "105/179", 0.380, "106", 0.580, "99", 0.570, "100", 0.119, "EA", "2017", "2008 vs. 2009"),
]

BIBTEX = r"""@techreport{VDemDR2017,
  author = {L{\"u}hrmann, Anna and Lindberg, Staffan I. and Mechkova, Valeriya and Olin, Moa and Piccinelli Casagrande, Francesco and Sanhueza Petrarca, Constanza and Saxer, Laura},
  title = {Democracy at Dusk? V-Dem Annual Report 2017},
  institution = {V-Dem Institute, University of Gothenburg},
  year = {2017}
}
@techreport{VDemDR2018,
  author = {L{\"u}hrmann, Anna and Dahlum, Sirianne and Lindberg, Staffan I. and Maxwell, Laura and Mechkova, Valeriya and Olin, Moa and Pillai, Shreeya and Sanhueza Petrarca, Constanza and Sigman, Rachel and Stepanova, Natalia},
  title = {Democracy for All? V-Dem Annual Democracy Report 2018},
  institution = {V-Dem Institute, University of Gothenburg},
  year = {2018}
}
@techreport{VDemDR2019,
  author = {L{\"u}hrmann, Anna and Gastaldi, Lisa and Grahn, Sandra and Lindberg, Staffan I. and Maxwell, Laura and Mechkova, Valeriya and Morgan, Richard and Stepanova, Natalia and Pillai, Shreeya},
  title = {Democracy Facing Global Challenges: V-Dem Annual Democracy Report 2019},
  institution = {V-Dem Institute, University of Gothenburg},
  year = {2019}
}
@techreport{VDemDR2020,
  author = {L{\"u}hrmann, Anna and Maerz, Seraphine F. and Grahn, Sandra and Alizada, Nazifa and Gastaldi, Lisa and Hellmeier, Sebastian and Hindle, Garry and Lindberg, Staffan I.},
  title = {Autocratization Surges -- Resistance Grows: Democracy Report 2020},
  institution = {V-Dem Institute, University of Gothenburg},
  year = {2020}
}
@techreport{VDemDR2021,
  author = {Alizada, Nazifa and Cole, Rowan and Gastaldi, Lisa and Grahn, Sandra and Hellmeier, Sebastian and Kolvani, Palina and Lachapelle, Jean and L{\"u}hrmann, Anna and Maerz, Seraphine F. and Pillai, Shreeya and Lindberg, Staffan I.},
  title = {Autocratization Turns Viral: Democracy Report 2021},
  institution = {V-Dem Institute, University of Gothenburg},
  year = {2021}
}
@techreport{VDemDR2022,
  author = {Boese, Vanessa A. and Alizada, Nazifa and Lundstedt, Martin and Morrison, Kelly and Natsika, Natalia and Sato, Yuko and Tai, Hugo and Lindberg, Staffan I.},
  title = {Autocratization Changing Nature? Democracy Report 2022},
  institution = {V-Dem Institute, University of Gothenburg},
  year = {2022}
}
@techreport{VDemDR2023,
  author = {Papada, Evie and Altman, David and Angiolillo, Fabio and Gastaldi, Lisa and K{\"o}hler, Tamara and Lundstedt, Martin and Natsika, Natalia and Nord, Marina and Sato, Yuko and Wiebrecht, Felix and Lindberg, Staffan I.},
  title = {Defiance in the Face of Autocratization: Democracy Report 2023},
  institution = {V-Dem Institute, University of Gothenburg},
  year = {2023}
}
@techreport{VDemDR2024,
  author = {Nord, Marina and Lundstedt, Martin and Altman, David and Angiolillo, Fabio and Borella, Cecilia and Fernandes, Tiago and Gastaldi, Lisa and Good God, Ana and Natsika, Natalia and Lindberg, Staffan I.},
  title = {Democracy Report 2024: Democracy Winning and Losing at the Ballot},
  institution = {V-Dem Institute, University of Gothenburg},
  year = {2024}
}
@techreport{VDemDR2025,
  author = {Nord, Marina and Altman, David and Angiolillo, Fabio and Fernandes, Tiago and Good God, Ana and Lindberg, Staffan I.},
  title = {Democracy Report 2025: 25 Years of Autocratization -- Democracy Trumped?},
  institution = {V-Dem Institute, University of Gothenburg},
  year = {2025}
}
@techreport{VDemDR2026,
  author = {Nord, Marina and Altman, David and Fernandes, Tiago and Good God, Ana and Lindberg, Staffan I.},
  title = {Democracy Report 2026: Unraveling The Democratic Era?},
  institution = {V-Dem Institute, University of Gothenburg},
  year = {2026}
}
@incollection{CoppedgeEtAl2026Dissent,
  author = {Coppedge, Michael and Gerring, John and Knutsen, Carl Henrik and Teorell, Jan},
  title = {V-Dem Co-Principal Investigators: Commentary on the Democracy Report},
  booktitle = {Democracy Report 2026: Unraveling The Democratic Era?},
  pages = {42--43},
  publisher = {V-Dem Institute, University of Gothenburg},
  year = {2026}
}
@article{LittleMeng2024,
  author = {Little, Andrew T. and Meng, Anne},
  title = {Measuring Democratic Backsliding},
  journal = {PS: Political Science \& Politics},
  volume = {57},
  number = {2},
  pages = {149--161},
  year = {2024},
  doi = {10.1017/S104909652300063X}
}
@techreport{MarquardtEtAl2025WP154,
  author = {Marquardt, Kyle L. and Pemstein, Daniel and Seim, Brigitte and Gerring, John and Knutsen, Carl Henrik and Orhan, Yunus},
  title = {Global Trends and Expert Perceptions: Pessimism and the Assessment of Democratic Backsliding},
  institution = {V-Dem Institute, University of Gothenburg},
  type = {V-Dem Working Paper},
  number = {154},
  year = {2025}
}
@article{Popoviciu1935,
  author = {Popoviciu, Tiberiu},
  title = {Sur les {\'e}quations alg{\'e}briques ayant toutes leurs racines r{\'e}elles},
  journal = {Mathematica (Cluj)},
  volume = {9},
  pages = {129--145},
  year = {1935}
}
@techreport{Kumar2026VDemAuditTrilogy,
  author = {Kumar, Ajay},
  title = {V-Dem Open-Science Audit Trilogy (White Papers I--III): Measurement Fragilities, Longitudinal Drift, and Ten-Year Democracy Report Audit},
  institution = {mutursprache},
  year = {2026},
  note = {ISSN 3056-6541; Release v1.3.6; https://github.com/ruralhuman/vdem-v16-audit-india}
}
"""


def main() -> None:
    cols = [
        "Report", "Dataset", "LDI", "LDI_Rank", "EDI", "EDI_Rank",
        "LCI", "LCI_Rank", "DCI", "DCI_Rank", "DCI_SD", "RoW",
        "Breakdown_Year", "Onset_Year",
    ]
    df = pd.DataFrame(INDIA_LONGITUDINAL, columns=cols)
    df["Popoviciu_Violation"] = df["DCI_SD"] > 0.50
    df.to_csv(ASSET_DIR / "table_india_dr_2017_2026.csv", index=False)

    compact = pd.DataFrame({
        "Edition": df["Report"],
        "Ver": df["Dataset"],
        "LDI (Rank)": [f"{v:.3f} (#{r})" for v, r in zip(df["LDI"], df["LDI_Rank"])],
        "EDI (Rank)": [f"{v:.3f} (#{r})" for v, r in zip(df["EDI"], df["EDI_Rank"])],
        "LCI (Rank)": [f"{v:.3f} (#{r})" for v, r in zip(df["LCI"], df["LCI_Rank"])],
        "DCI (Rank)": [f"{v:.3f} (#{r})" for v, r in zip(df["DCI"], df["DCI_Rank"])],
        "DCI SD": [f"{v:.3f}" for v in df["DCI_SD"]],
        "RoW": df["RoW"],
        "Breakdown": df["Breakdown_Year"],
        "Onset": df["Onset_Year"],
    })
    (ASSET_DIR / "table_india_dr_2017_2026.tex").write_text(
        compact.to_latex(index=False, escape=True), encoding="utf-8"
    )
    (ASSET_DIR / "references_vdem_study.bib").write_text(BIBTEX, encoding="utf-8")
    print(f"[OK] Exported compact India table + @techreport BibTeX -> {ASSET_DIR}")


if __name__ == "__main__":
    main()
