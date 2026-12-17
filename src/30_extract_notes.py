"""Stage `extract_notes`: turn the `notes` text into the columns `exit_status` and `web_searches`."""
import sys
from pathlib import Path

import pandas as pd

IN = Path("data/interim/20_deduplicated.csv")
OUT = Path("data/interim/30_notes_extracted.csv")


def main():
    df = pd.read_csv(IN)

    # notes looks like "exit_status=Submitted; web_searches=3"
    df["exit_status"] = df["notes"].str.extract(r"exit_status=([^;]+)")[0]
    df["web_searches"] = pd.to_numeric(df["notes"].str.extract(r"web_searches=(\d+)")[0])

    # web_searches is missing only for offline runs (no web access) -> 0, keeping a flag
    df["web_searches_recorded"] = df["web_searches"].notna()
    assert (~df["web_searches_recorded"] == (df["mode"] == "offline")).all()
    df["web_searches"] = df["web_searches"].fillna(0).astype(int)

    assert df["exit_status"].notna().all()

    df.to_csv(OUT, index=False)
    print(f"extract_notes: {len(df)} rows, exit_status values: {df['exit_status'].nunique()} -> {OUT}", file=sys.stderr)


if __name__ == "__main__":
    main()
