"""Stage `drop_undocumented_columns`: remove `notes` and the file-path columns listed in params.yaml.

`notes` is dropped only if it can be rebuilt exactly from `exit_status` and `web_searches` (step 30);
the path columns only if they are unique per row (pure references, no shared information).
"""
import sys
from pathlib import Path

import pandas as pd
import yaml

IN = Path("data/interim/70_redundant_dropped.csv")
OUT = Path("data/processed/runs_clean.csv")


def main():
    path_columns = yaml.safe_load(open("params.yaml"))["drop_undocumented_columns"]["path_columns"]

    df = pd.read_csv(IN)

    # notes looks like "exit_status=X" (offline) or "exit_status=X; web_searches=N"
    web_part = ("; web_searches=" + df["web_searches"].astype(str)).where(df["web_searches_recorded"], "")
    rebuilt = "exit_status=" + df["exit_status"] + web_part
    assert (rebuilt == df["notes"]).all(), "notes holds information not in exit_status / web_searches"

    not_unique = [c for c in path_columns if df[c].nunique() != len(df)]
    assert not not_unique, f"path columns not unique per row: {not_unique}"

    df = df.drop(columns=["notes", *path_columns])

    df.to_csv(OUT, index=False)
    print(f"drop_undocumented_columns: dropped {1 + len(path_columns)} columns, {df.shape[1]} left -> {OUT}",
          file=sys.stderr)


if __name__ == "__main__":
    main()
