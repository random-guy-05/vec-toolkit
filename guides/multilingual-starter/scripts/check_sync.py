from pathlib import Path

REQUIRED_LITERALS = [
    "T1:val",
    "T2:embryo:val_interp",
    "T2:heart:val_extrap",
    "T2:heart:val_interp",
    "T3:gata4",
    "32,285",
    "5,118",
    "583",
    "5,000",
    "25,179",
    "17,616",
    "7,449",
    'obsm["spatial_3D"]',
    "vec_community_baselines.make_baseline",
    "vec_submit_check",
    "vec_local_score",
    "vec_agent_evidence",
    "https://virtualembryo.ai/challenge/data",
    "https://virtualembryo.ai/challenge/rules",
]


if __name__ == "__main__":
    text = Path("docs/tutorial_en.md").read_text(encoding="utf-8")
    missing = [value for value in REQUIRED_LITERALS if value not in text]
    if missing:
        raise SystemExit(f"Missing tutorial references: {missing}")
